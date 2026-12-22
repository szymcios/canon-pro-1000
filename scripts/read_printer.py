#!/usr/bin/env python3
"""Read-only data collector for a Canon PRO-1000 (no LLM, no token use).

Collects:
- IPP Get-Printer-Attributes via ipptool
- Remote UI read-only getters (GETINFO=0) for status, system, LAN, settings,
  error history and paginated job history
- A small summary; results are written to local files (default: local-data/)

Safety:
- A fixed allowlist of read-only endpoints is used.
- No setter, print job, cleaning, firmware or configuration action is called.
- Identifiers (serial, MAC, IPs, SSID, document/user names) are redacted.
- The Remote UI session is logged out in a finally block.

This script is for the local owner/operator. It is not a network scanner and
does not try passwords or credentials.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import hmac
import http.client
import http.cookiejar
import json
import math
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

READONLY_GETTERS = [
    ("system", "sysinfo_data.cgi"),
    ("status", "prninfo_data.cgi"),
    ("device_settings", "ut_data.cgi"),
    ("hardware_info", "machininfo_data.cgi"),
    ("lan", "get_lan_setting_info.cgi"),
    ("error_history", "err_log_data.cgi"),
    ("bonjour", "lan_bonjour_data.cgi"),
    ("use_record", "ut_get_use_record.cgi"),
]

DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK = 235.0
DEFAULT_INK_TANK_VOLUME_ML = 80.0

JOB_FIELDS = [
    "START_TIME",
    "END_TIME",
    "STATUS",
    "MEDIA_TYPE",
    "MEDIA_TYPE_VALID",
    "MEDIA_SIZE",
    "MEDIA_FORM",
    "QUALITY",
    "COMP_IMPRESSION",
    "USED_AREA",
    "TOTAL_INK",
    "COST_PLN_GROSS",
    "InkPmz",
    "InkRed",
    "InkCia",
    "InkPgy",
    "InkMbk",
    "InkPbk",
    "InkBlu",
    "InkCop",
    "InkGry",
    "InkYel",
    "InkMaz",
    "InkPci",
]

INK_FIELDS = [
    "InkPmz",
    "InkRed",
    "InkCia",
    "InkPgy",
    "InkMbk",
    "InkPbk",
    "InkBlu",
    "InkCop",
    "InkGry",
    "InkYel",
    "InkMaz",
    "InkPci",
]

SENSITIVE_XML_KEYS = {
    "SERIAL_NUM",
    "PRINTER_NAME",
    "MAC_ADD",
    "MAC_ADD_WIRELESS",
    "MAC_ADD_WIRED",
    "SSID",
    "IPV4_ADD",
    "IPV4_MASK",
    "IPV4_GATEWAY",
    "ADDRESS",
    "PREFIX",
    "IPV6_LINK_LOCAL",
    "IPV6_MANUAL",
    "IPV6_GATEWAY_0",
    "USER",
    "DOC",
    "OWNER",
    "HOSTNAME",
    "HOST_NAME",
    "DOMAIN_NAME",
    "DNS_SERVER",
    "DNS_SERVER_1",
    "DNS_SERVER_2",
    "PROXY_ADDRESS",
    "LOCATION",
    "PRINTER_LOCATION",
    "LATITUDE",
    "LONGITUDE",
    "ALTITUDE",
    "BONJOUR_NAME",
    "SERVICE_NAME",
    "USER_NAME",
}

SENSITIVE_IPP_KEYS = {
    "printer-uuid",
    "printer-device-id",
    "printer-uri-supported",
    "printer-icons",
    "printer-more-info",
    "printer-supply-info-uri",
    "printer-location",
    "printer-organization",
    "printer-organizational-unit",
}

# A8: export only an explicit allowlist of non-identifying IPP attributes.
ALLOWED_IPP_ATTRIBUTES = {
    "printer-state",
    "printer-state-reasons",
    "printer-is-accepting-jobs",
    "queued-job-count",
    "printer-up-time",
    "printer-firmware-name",
    "printer-firmware-version",
    "printer-firmware-string-version",
    "ipp-versions-supported",
    "ipp-features-supported",
    "mopria-certified",
    "color-supported",
    "printer-resolution-supported",
    "printer-resolution-default",
    "sides-supported",
    "sides-default",
    "pages-per-minute",
    "pages-per-minute-color",
    "document-format-supported",
    "document-format-default",
    "media-default",
    "media-ready",
    "media-type-supported",
    "media-source-supported",
    "marker-levels",
    "marker-high-levels",
    "marker-low-levels",
    "marker-names",
    "marker-colors",
    "marker-types",
    "marker-message",
    "printer-make-and-model",
    "printer-info",
    "multiple-operation-time-out",
}

ALLOWED_GETTER_PARAMS = {
    "job_log_data.cgi": {"JOB_LOG_NUM"},
}

READONLY_GETTER_ENDPOINTS = {ep for _, ep in READONLY_GETTERS} | {"job_log_data.cgi"}
CORE_JOB_FIELDS = {"START_TIME", "END_TIME", "STATUS", "TOTAL_INK"}

REDACTED = "<redacted>"
IPPTOOL = "/usr/bin/ipptool"
IPPTOOL_TEST = "/usr/share/cups/ipptool/get-printer-attributes.test"
IPPTOOL_STATUS_TEST = Path(__file__).resolve().parent / "ipptool-status.test"
TLS_PIN_RE = re.compile(r"^[0-9a-f]{64}$")


class PrinterReadError(RuntimeError):
    """Read-only collector error."""


def _parse_input_tags(html: str):
    """Yield attributes of every <input> tag as a dict."""
    for tag in re.findall(r"<input\b[^>]*>", html or "", flags=re.I | re.S):
        attrs = {}
        for m in re.finditer(r"([A-Za-z0-9_:-]+)\s*=\s*([\"'])(.*?)\2", tag, flags=re.S):
            attrs[m.group(1).lower()] = m.group(3)
        if attrs:
            yield attrs


def extract_sbid(html: str) -> str:
    """Extract hidden SBID token from a Remote UI login page."""
    for attrs in _parse_input_tags(html):
        if attrs.get("name", "").upper() == "SBID" and attrs.get("value"):
            return attrs["value"]
    raise PrinterReadError("Nie znaleziono tokenu SBID w odpowiedzi Remote UI")


def xml_to_obj(elem: ET.Element):
    """Convert an XML element to plain Python objects (repeated tags -> list)."""
    children = list(elem)
    if not children:
        return (elem.text or "").strip()
    result = {}
    for child in children:
        key = child.tag
        value = xml_to_obj(child)
        if key in result:
            if not isinstance(result[key], list):
                result[key] = [result[key]]
            result[key].append(value)
        else:
            result[key] = value
    return result


def redact_xml_key(key: str) -> bool:
    if key in SENSITIVE_XML_KEYS:
        return True
    if key.upper().startswith("MAC_ADD"):
        return True
    return False


def redact_remote_ui(obj):
    """Recursively redact identifiers from a Remote UI getter response."""
    if isinstance(obj, dict):
        out = {}
        for key, value in obj.items():
            if redact_xml_key(key) or isinstance(value, dict) and key in SENSITIVE_XML_KEYS:
                out[key] = REDACTED
            else:
                out[key] = redact_remote_ui(value)
        return out
    if isinstance(obj, list):
        return [redact_remote_ui(item) for item in obj]
    return obj


def parse_xml_response(text: str):
    """Parse a getter XML response, failing cleanly on session errors."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise PrinterReadError(f"Niepoprawny XML z Remote UI: {exc}") from exc

    if root.find("SES_ERR_URL") is not None or root.findtext("RESULT") == "RW_SES_NG":
        raise PrinterReadError("Sesja Remote UI wygasła lub wymaga uwierzytelnienia")
    result = root.findtext("RESULT")
    if result == "RW_NG":
        raise PrinterReadError("Remote UI zwróciło RW_NG")
    return xml_to_obj(root)


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPS connection that checks the leaf certificate SHA-256 pin."""

    def __init__(self, host, *, pin, **kwargs):
        self._pin = pin
        kwargs.pop("check_hostname", None)
        super().__init__(host, **kwargs)

    def connect(self):
        super().connect()
        try:
            certificate = self.sock.getpeercert(binary_form=True)
            digest = hashlib.sha256(certificate or b"").hexdigest()
            if not hmac.compare_digest(digest, self._pin):
                raise ssl.SSLError("TLS certificate pin mismatch")
        except Exception:
            try:
                self.sock.close()
            except Exception:
                pass
            raise


class _PinnedHTTPSHandler(urllib.request.HTTPSHandler):
    def __init__(self, context, pin):
        super().__init__(context=context)
        self._pin = pin

    def https_open(self, req):
        def factory(host, **kwargs):
            return _PinnedHTTPSConnection(host, pin=self._pin, **kwargs)
        return self.do_open(factory, req, context=self._context)


class _SameHostRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Allow redirects only to the same HTTPS printer host."""

    def __init__(self, host: str):
        self.host = host.lower()

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        resolved = urllib.parse.urljoin(req.full_url, newurl)
        parsed = urllib.parse.urlparse(resolved)
        if (
            parsed.scheme != "https"
            or (parsed.hostname or "").lower() != self.host
            or parsed.port not in (None, 443)
        ):
            raise PrinterReadError("Odrzucono przekierowanie poza drukarkę")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _normalize_tls_pin(value):
    if value is None:
        return None
    pin = re.sub(r"[:\s-]", "", str(value)).lower()
    if not TLS_PIN_RE.match(pin):
        raise PrinterReadError("Pin TLS musi być 64-znakowym skrótem SHA-256 certyfikatu")
    return pin


class RemoteUIClient:
    """Minimal stdlib client for the known read-only Remote UI getters.

    TLS is fail-closed: either a certificate pin (SHA-256) or a CA file is
    required. Redirects outside the configured printer HTTPS host are rejected.
    """

    def __init__(
        self,
        host: str,
        timeout: float = 8.0,
        tls_pin_sha256=None,
        tls_ca_file=None,
        deadline=None,
    ):
        self.base = f"https://{host}/rui/"
        self.host = host
        self.timeout = timeout
        self.deadline = deadline
        self.sbid = None
        pin = _normalize_tls_pin(tls_pin_sha256)
        if pin and tls_ca_file:
            raise PrinterReadError("Wybierz jeden tryb TLS: pin SHA-256 albo plik CA")
        if not pin and not tls_ca_file:
            raise PrinterReadError(
                "Brak konfiguracji TLS Remote UI: podaj pin SHA-256 lub plik CA"
            )
        cookie_jar = http.cookiejar.CookieJar()
        if pin:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            tls_handler = _PinnedHTTPSHandler(context, pin)
        else:
            ca_path = Path(tls_ca_file).expanduser()
            if not ca_path.is_file():
                raise PrinterReadError("Nie znaleziono pliku CA dla TLS Remote UI")
            context = ssl.create_default_context(cafile=str(ca_path))
            tls_handler = urllib.request.HTTPSHandler(context=context)
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(cookie_jar),
            _SameHostRedirectHandler(host),
            tls_handler,
        )

    def _remaining_timeout(self):
        timeout = self.timeout
        if self.deadline is not None:
            remaining = self.deadline - time.monotonic()
            if remaining <= 0:
                raise PrinterReadError("Przekroczono łączny limit czasu operacji")
            timeout = min(timeout, remaining)
        return max(0.1, timeout)

    def _request(self, path: str, data=None) -> str:
        url = urllib.parse.urljoin(self.base, path)
        if data is not None:
            body = urllib.parse.urlencode(data).encode("utf-8")
            request = urllib.request.Request(
                url,
                data=body,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        else:
            request = urllib.request.Request(url)
        try:
            with self.opener.open(request, timeout=self._remaining_timeout()) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return response.read().decode(charset, errors="replace")
        except PrinterReadError:
            raise
        except Exception as exc:  # never include host/URL from exception text
            raise PrinterReadError(
                f"Błąd połączenia z Remote UI ({path}): {type(exc).__name__}"
            ) from exc

    def login(self):
        """Start a standard Remote UI session without supplying any password."""
        page = self._request("logon_manager.html")
        pre_sbid = extract_sbid(page)
        logged_in = self._request("index.html", {"SBID": pre_sbid})
        self.sbid = extract_sbid(logged_in)

    def getter(self, endpoint: str, extra=None):
        if endpoint not in READONLY_GETTER_ENDPOINTS:
            raise PrinterReadError(f"Endpoint niedozwolony: {endpoint}")
        data = {"GETINFO": "0"}
        if extra:
            allowed = ALLOWED_GETTER_PARAMS.get(endpoint, set())
            for key, value in extra.items():
                if key in ("GETINFO", "SBID") or key not in allowed:
                    raise PrinterReadError(f"Niedozwolony parametr gettera {endpoint}: {key}")
                data[key] = str(value)
        data["GETINFO"] = "0"
        data["SBID"] = self.sbid or ""
        return parse_xml_response(self._request(endpoint, data))

    def logout(self):
        if not self.sbid:
            return
        saved_deadline = self.deadline
        saved_timeout = self.timeout
        self.deadline = None
        self.timeout = min(saved_timeout, 2.0)
        try:
            self._request("logout.cgi", {"GETINFO": "0", "SBID": self.sbid})
        except PrinterReadError:
            pass
        finally:
            self.deadline = saved_deadline
            self.timeout = saved_timeout


def strip_job_private(job: dict) -> dict:
    """Allowlist only known job fields; drop DOC/USER and any unexpected keys."""
    return {field: job[field] for field in JOB_FIELDS if field in job}


def _parse_decimal(value):
    """Parse a non-negative finite number; missing/unavailable/invalid -> None."""
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text or text.lower() in {"unavailable", "n/a", "na", "none", "null", "-", "--"}:
        return None
    try:
        number = float(text)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number < 0:
        return None
    return number


def gross_pln_per_ml(
    price_per_tank: float = DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK,
    tank_ml: float = DEFAULT_INK_TANK_VOLUME_ML,
) -> float:
    """Return gross PLN per ml from a gross price per ink tank."""
    if price_per_tank <= 0 or tank_ml <= 0:
        raise ValueError("Cena i pojemność muszą być większe od zera")
    return price_per_tank / tank_ml


def add_job_cost(job: dict, gross_pln_per_ml_value: float) -> dict:
    """Add gross ink cost in PLN; unknown TOTAL_INK stays None (not zero)."""
    out = dict(job)
    ink_ml = _parse_decimal(out.get("TOTAL_INK"))
    out["COST_PLN_GROSS"] = None if ink_ml is None else round(ink_ml * gross_pln_per_ml_value, 4)
    return out


def _job_cost(job: dict, gross_pln_per_ml_value: float):
    if job.get("COST_PLN_GROSS") not in (None, ""):
        parsed = _parse_decimal(job.get("COST_PLN_GROSS"))
        if parsed is not None:
            return round(parsed, 4)
    ink_ml = _parse_decimal(job.get("TOTAL_INK"))
    if ink_ml is None:
        return None
    return round(ink_ml * gross_pln_per_ml_value, 4)


def summarize_jobs(jobs, gross_pln_per_ml_value: float = DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK / DEFAULT_INK_TANK_VOLUME_ML) -> dict:
    """Aggregate job history without exposing private fields.

    Missing/invalid numeric values are excluded from sums and counted separately;
    they are never silently converted to zero.
    """
    statuses = {}
    ok_jobs = []
    for job in jobs:
        status = str(job.get("STATUS", "UNKNOWN"))
        statuses[status] = statuses.get(status, 0) + 1
        if status == "OK":
            ok_jobs.append(job)

    def date_key(value):
        try:
            return dt.datetime.strptime(str(value), "%d/%m/%Y %H:%M:%S")
        except ValueError:
            return None

    starts = [date_key(j.get("START_TIME")) for j in jobs]
    ends = [date_key(j.get("END_TIME")) for j in jobs]
    starts = [x for x in starts if x]
    ends = [x for x in ends if x]

    ok_known_ink = []
    ok_unknown_ink_jobs = 0
    for job in ok_jobs:
        value = _parse_decimal(job.get("TOTAL_INK"))
        if value is None:
            ok_unknown_ink_jobs += 1
        else:
            ok_known_ink.append(value)

    per_color = {}
    per_color_missing = {}
    per_color_cost = {}
    for field in INK_FIELDS:
        values = []
        missing = 0
        for job in ok_jobs:
            value = _parse_decimal(job.get(field))
            if value is None:
                missing += 1
            else:
                values.append(value)
        per_color[field] = round(sum(values), 3)
        per_color_cost[field] = round(sum(values) * gross_pln_per_ml_value, 4)
        if missing:
            per_color_missing[field] = missing

    per_month = {}
    for job in jobs:
        when = date_key(job.get("START_TIME"))
        if not when:
            continue
        key = when.strftime("%Y-%m")
        entry = per_month.setdefault(
            key,
            {
                "jobs": 0,
                "ok": 0,
                "ok_total_ink_ml": 0.0,
                "ok_cost_pln_gross": 0.0,
                "ok_unknown_ink_jobs": 0,
            },
        )
        entry["jobs"] += 1
        if job.get("STATUS") == "OK":
            entry["ok"] += 1
            ink_ml = _parse_decimal(job.get("TOTAL_INK"))
            if ink_ml is None:
                entry["ok_unknown_ink_jobs"] += 1
            else:
                entry["ok_total_ink_ml"] += ink_ml
                cost = _job_cost(job, gross_pln_per_ml_value)
                if cost is not None:
                    entry["ok_cost_pln_gross"] += cost
    for entry in per_month.values():
        entry["ok_total_ink_ml"] = round(entry["ok_total_ink_ml"], 3)
        entry["ok_cost_pln_gross"] = round(entry["ok_cost_pln_gross"], 4)

    all_costs = [_job_cost(j, gross_pln_per_ml_value) for j in jobs]
    ok_costs = [_job_cost(j, gross_pln_per_ml_value) for j in ok_jobs]
    all_cost = sum(c for c in all_costs if c is not None)
    ok_cost = sum(c for c in ok_costs if c is not None)
    return {
        "total": len(jobs),
        "statuses": dict(sorted(statuses.items())),
        "first_start": min(starts).strftime("%d/%m/%Y %H:%M:%S") if starts else None,
        "last_end": max(ends).strftime("%d/%m/%Y %H:%M:%S") if ends else None,
        "ok_total_ink_ml": round(sum(ok_known_ink), 3),
        "ok_min_ink_ml": round(min(ok_known_ink), 3) if ok_known_ink else None,
        "ok_max_ink_ml": round(max(ok_known_ink), 3) if ok_known_ink else None,
        "ok_mean_ink_ml": round(sum(ok_known_ink) / len(ok_known_ink), 3) if ok_known_ink else None,
        "ok_total_cost_pln_gross": round(ok_cost, 4),
        "all_total_cost_pln_gross": round(all_cost, 4),
        "ok_unknown_ink_jobs": ok_unknown_ink_jobs,
        "ok_cost_complete": ok_unknown_ink_jobs == 0,
        "all_unknown_cost_jobs": sum(1 for c in all_costs if c is None),
        "ok_ink_by_field_ml": per_color,
        "ok_cost_by_field_pln_gross": per_color_cost,
        "ok_missing_color_fields": per_color_missing,
        "by_month": dict(sorted(per_month.items())),
    }


def parse_job_page(response: dict):
    """Return (total, page_start, jobs) from a job_log_data.cgi response."""
    page = response.get("PAGE_JOB") if isinstance(response, dict) else None
    if not isinstance(page, dict):
        raise PrinterReadError("Brak PAGE_JOB w odpowiedzi historii zadań")
    try:
        total = int(page.get("JOBLOG_TOAL") or 0)
        start = int(page.get("JOBLOG_START_NUM") or 0)
    except (TypeError, ValueError) as exc:
        raise PrinterReadError("Niepoprawne nagłówki strony historii zadań") from exc
    if total < 0 or start < 0:
        raise PrinterReadError("Ujemne nagłówki strony historii zadań")
    jobs = []
    for index in range(200):
        raw = page.get(f"JOB_LOG_{index}")
        if raw is None:
            break
        if not isinstance(raw, dict):
            continue
        if not any(field in raw for field in CORE_JOB_FIELDS):
            raise PrinterReadError("Zmiana schematu historii zadań: brak rozpoznanych pól")
        jobs.append(strip_job_private(raw))
    return total, start, jobs


def read_job_history(
    client: RemoteUIClient,
    page_size: int = 10,
    max_pages: int = 100,
    gross_pln_per_ml_value: float = DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK / DEFAULT_INK_TANK_VOLUME_ML,
    deadline=None,
):
    """Read all pages of Remote UI job history (read-only GETINFO).

    Rows are deduplicated by their logical position (reported page start and
    index), so overlapping/repeated pages do not duplicate data while two
    distinct jobs with identical values are preserved. Incomplete history is
    explicitly flagged with complete=False and stop_reason.
    """
    jobs_by_position = {}
    total = None
    requested_start = 0
    pages = 0
    stop_reason = "complete"
    warnings = []

    while pages < max_pages:
        if deadline is not None and time.monotonic() >= deadline:
            stop_reason = "timeout"
            break
        response = client.getter("job_log_data.cgi", {"JOB_LOG_NUM": str(requested_start)})
        reported_total, page_start, batch = parse_job_page(response)
        pages += 1
        if total is None:
            total = reported_total
        elif reported_total != total:
            warnings.append(
                f"Łączna liczba wpisów historii zmieniła się między stronami: {total} -> {reported_total}"
            )
            stop_reason = "total_changed"
            break
        new_on_page = 0
        for index, job in enumerate(batch):
            key = (page_start, index)
            if key in jobs_by_position:
                continue
            jobs_by_position[key] = add_job_cost(job, gross_pln_per_ml_value)
            new_on_page += 1
        if total == 0:
            stop_reason = "complete"
            break
        if len(jobs_by_position) >= total:
            stop_reason = "complete"
            break
        if not batch:
            stop_reason = "empty_page"
            break
        if new_on_page == 0:
            stop_reason = "no_progress"
            break
        next_start = requested_start + page_size
        if next_start <= requested_start:
            stop_reason = "no_progress"
            break
        requested_start = next_start
    else:
        stop_reason = "max_pages"

    jobs = [jobs_by_position[key] for key in sorted(jobs_by_position)]
    complete = stop_reason == "complete" and total is not None and len(jobs) >= total
    if complete and len(jobs) > total:
        warnings.append(f"Historia zwróciła więcej wpisów niż raportowano: {len(jobs)} > {total}")
        complete = False
        stop_reason = "count_mismatch"
    if not complete:
        missing = max((total or 0) - len(jobs), 0)
        warnings.append(
            f"Niepełna historia zadań: zebrano {len(jobs)} z {total if total is not None else '?'} "
            f"(powód: {stop_reason})"
        )
    summary = summarize_jobs(jobs, gross_pln_per_ml_value=gross_pln_per_ml_value)
    return {
        "jobs": jobs,
        "pages_read": pages,
        "total_reported": total,
        "complete": complete,
        "stop_reason": stop_reason,
        "missing_count": max((total or 0) - len(jobs), 0),
        "warnings": warnings,
        "summary": summary,
    }


def _convert_ipp_value(type_name: str, value: str):
    value = value.strip()
    if type_name == "integer":
        try:
            return int(value)
        except ValueError:
            return value
    if type_name == "boolean":
        return value.lower() == "true"
    if type_name.startswith("1setOf "):
        base = type_name[len("1setOf "):]
        if base in ("collection", "octetString"):
            return value
        parts = [item.strip() for item in value.split(",")]
        return [_convert_ipp_value(base, item) for item in parts]
    return value


def parse_ipptool_output(text: str) -> dict:
    """Parse `ipptool -tv get-printer-attributes.test` output."""
    status_match = re.search(r"status-code\s*=\s*([A-Za-z0-9_-]+)", text)
    if not status_match:
        raise PrinterReadError("Brak status-code w odpowiedzi ipptool")
    status = status_match.group(1)
    if status != "successful-ok":
        raise PrinterReadError(f"IPP zwróciło status {status}")

    attributes = {}
    in_response = False
    line_re = re.compile(r"^\s{8}([A-Za-z0-9-]+)\s+\(([^)]+)\)\s+=\s?(.*)$")
    for line in text.splitlines():
        if "RECEIVED:" in line:
            in_response = True
            continue
        if not in_response:
            continue
        match = line_re.match(line)
        if not match:
            continue
        name, type_name, value = match.groups()
        attributes[name] = _convert_ipp_value(type_name, value)
    if not attributes:
        raise PrinterReadError("Nie sparsowano atrybutów IPP")
    # A8: allowlist only; unknown/sensitive attributes (e.g. printer-location) are dropped.
    allowed = {key: value for key, value in attributes.items() if key in ALLOWED_IPP_ATTRIBUTES}
    if not allowed:
        raise PrinterReadError("Brak dozwolonych atrybutów IPP w odpowiedzi")
    return {"status_code": status, "attributes": allowed}


def _effective_timeout(timeout: float, deadline=None) -> float:
    effective = float(timeout)
    if deadline is not None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise PrinterReadError("Przekroczono łączny limit czasu operacji")
        effective = min(effective, remaining)
    return max(0.1, effective)


def read_ipp(host: str, timeout: float = 8.0, status_only: bool = False, deadline=None) -> dict:
    """Read IPP attributes with a single read-only Get-Printer-Attributes."""
    tool = shutil.which("ipptool") or (IPPTOOL if Path(IPPTOOL).exists() else None)
    if not tool:
        raise PrinterReadError("Brak ipptool w systemie")
    test_path = IPPTOOL_STATUS_TEST if status_only else Path(IPPTOOL_TEST)
    if not test_path.exists():
        raise PrinterReadError(f"Brak pliku testowego {test_path}")
    effective_timeout = _effective_timeout(timeout, deadline)
    uri = f"ipp://{host}/ipp/print"
    try:
        result = subprocess.run(
            [tool, "-tv", "-T", str(max(1, int(math.ceil(effective_timeout)))), uri, str(test_path)],
            capture_output=True,
            text=True,
            timeout=effective_timeout + 5,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PrinterReadError("Timeout ipptool") from exc
    if result.returncode != 0:
        raise PrinterReadError(f"ipptool zakończył się kodem {result.returncode}")
    return parse_ipptool_output(result.stdout)


def collect_remote_ui(
    host: str,
    timeout: float = 8.0,
    gross_pln_per_ml_value: float = DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK / DEFAULT_INK_TANK_VOLUME_ML,
    deadline=None,
    tls_pin_sha256=None,
    tls_ca_file=None,
) -> dict:
    """Open a read-only Remote UI session, collect getters/job history, log out.

    Failures in individual getters/history are returned as partial results with
    safe error records instead of discarding successfully read sections.
    """
    client = RemoteUIClient(
        host,
        timeout=timeout,
        tls_pin_sha256=tls_pin_sha256,
        tls_ca_file=tls_ca_file,
        deadline=deadline,
    )
    partial_errors = []
    try:
        client.login()
        data = {}
        for name, endpoint in READONLY_GETTERS:
            if deadline is not None and time.monotonic() >= deadline:
                data[name] = None
                partial_errors.append({"source": name, "error": "Przekroczono łączny limit czasu operacji"})
                continue
            try:
                data[name] = redact_remote_ui(client.getter(endpoint))
            except PrinterReadError as exc:
                data[name] = None
                partial_errors.append({"source": name, "error": str(exc)})
        try:
            data["job_history"] = read_job_history(
                client, gross_pln_per_ml_value=gross_pln_per_ml_value, deadline=deadline
            )
        except PrinterReadError as exc:
            data["job_history"] = None
            partial_errors.append({"source": "job_history", "error": str(exc)})
        if partial_errors:
            data["partial_errors"] = partial_errors
        return data
    finally:
        client.logout()


def write_outputs(report: dict, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    json_path = out_dir / f"readout-{stamp}.json"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    csv_path = None
    remote = report.get("remote_ui") or {}
    jobs = (remote.get("job_history") or {}).get("jobs") if isinstance(remote, dict) else None
    if jobs:
        csv_path = out_dir / f"jobs-{stamp}.csv"
        fieldnames = list(JOB_FIELDS)
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for job in jobs:
                writer.writerow({key: job.get(key, "") for key in fieldnames})
    return json_path, csv_path


def redact_error_text(exc, host=None) -> str:
    text = str(exc)
    if host:
        text = text.replace(host, "<host>")
    text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "<ip>", text)
    return text


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Odczyt tylko-do-odczytu danych Canon PRO-1000 bez użycia LLM/tokenów."
    )
    parser.add_argument("--host", default=os.environ.get("PRINTER_HOST"), help="Adres IPv4 lub nazwa drukarki (lub PRINTER_HOST)")
    parser.add_argument("--out-dir", default="local-data", help="Katalog wyjściowy (domyślnie local-data/)")
    parser.add_argument("--timeout", type=float, default=8.0, help="Limit czasu pojedynczego zapytania w sekundach")
    parser.add_argument(
        "--total-timeout", type=float, default=60.0,
        help="Łączny limit czasu całej operacji w sekundach (domyślnie 60 s)",
    )
    parser.add_argument(
        "--mode", choices=("full", "status", "history"), default="full",
        help="full: IPP + Remote UI + historia; status: lekki IPP bez logowania; history: Remote UI + historia bez IPP",
    )
    parser.add_argument(
        "--tls-pin-sha256", default=os.environ.get("PRINTER_TLS_PIN_SHA256"),
        help="Pin SHA-256 certyfikatu TLS Remote UI (lub PRINTER_TLS_PIN_SHA256)",
    )
    parser.add_argument(
        "--tls-ca-file", default=os.environ.get("PRINTER_TLS_CA_FILE"),
        help="Plik CA do weryfikacji TLS Remote UI (alternatywa dla pinu)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Pokaż plan odczytu bez sieci i bez zapisu")
    parser.add_argument(
        "--ink-price-gross-pln",
        type=float,
        default=DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK,
        help="Cena brutto PLN za jeden tank tuszu (domyślnie 235 zł)",
    )
    parser.add_argument(
        "--ink-tank-ml",
        type=float,
        default=DEFAULT_INK_TANK_VOLUME_ML,
        help="Pojemność tanku w ml (domyślnie 80 ml)",
    )
    parser.add_argument("--skip-ipp", action="store_true", help="Pomiń odczyt IPP (tryb full)")
    parser.add_argument("--skip-remote-ui", action="store_true", help="Pomiń odczyt Remote UI (tryb full)")
    args = parser.parse_args(argv)

    if args.timeout <= 0 or args.total_timeout <= 0:
        parser.error("Limity czasu muszą być większe od zera")
    if args.mode == "status":
        if args.skip_ipp:
            parser.error("--mode status wymaga odczytu IPP")
        do_ipp, do_remote = True, False
    elif args.mode == "history":
        if args.skip_remote_ui:
            parser.error("--mode history wymaga odczytu Remote UI")
        do_ipp, do_remote = False, True
    else:
        do_ipp, do_remote = not args.skip_ipp, not args.skip_remote_ui
    if not do_ipp and not do_remote:
        parser.error("Nie można pominąć obu źródeł")
    if not args.host and not args.dry_run:
        parser.error("Podaj --host lub ustaw zmienną środowiskową PRINTER_HOST")
    try:
        unit_price = gross_pln_per_ml(args.ink_price_gross_pln, args.ink_tank_ml)
    except ValueError as exc:
        parser.error(str(exc))

    if args.dry_run:
        print("Tryb dry-run: brak połączeń sieciowych i brak zapisu.")
        print(f"Mode: {args.mode}; IPP: {do_ipp}; Remote UI: {do_remote}; out-dir: {args.out_dir}")
        if do_remote and not (args.tls_pin_sha256 or args.tls_ca_file):
            print("TLS Remote UI: brak konfiguracji (wymagany --tls-pin-sha256 lub --tls-ca-file)")
        elif do_remote:
            print("TLS Remote UI: skonfigurowane (rzeczywisty odczyt wymaga połączenia z drukarką)")
        return 0

    deadline = time.monotonic() + args.total_timeout
    report = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "mode": args.mode,
        "read_only": True,
        "source": "Canon PRO-1000 series",
        "pricing": {
            "currency": "PLN",
            "gross": True,
            "ink_price_gross_pln_per_tank": args.ink_price_gross_pln,
            "ink_tank_volume_ml": args.ink_tank_ml,
            "ink_price_gross_pln_per_ml": round(unit_price, 6),
            "scope": "tylko tusz; bez papieru, energii i kasety konserwacyjnej; jednolita cena dla wszystkich kolorów",
        },
        "ipp": None,
        "remote_ui": None,
        "errors": [],
    }
    exit_code = 0

    if do_ipp:
        try:
            report["ipp"] = read_ipp(
                args.host, timeout=args.timeout,
                status_only=(args.mode == "status"), deadline=deadline,
            )
        except Exception as exc:
            report["errors"].append({"source": "ipp", "error": redact_error_text(exc, args.host)})
            exit_code = 1

    if do_remote:
        try:
            report["remote_ui"] = collect_remote_ui(
                args.host,
                timeout=args.timeout,
                gross_pln_per_ml_value=unit_price,
                deadline=deadline,
                tls_pin_sha256=args.tls_pin_sha256,
                tls_ca_file=args.tls_ca_file,
            )
            for partial in report["remote_ui"].pop("partial_errors", []):
                report["errors"].append(partial)
                exit_code = 1
        except Exception as exc:
            report["errors"].append({"source": "remote_ui", "error": redact_error_text(exc, args.host)})
            exit_code = 1

    json_path, csv_path = write_outputs(report, Path(args.out_dir))

    # Concise, non-sensitive console summary.
    print(f"Zapisano: {json_path}")
    if csv_path:
        print(f"Zapisano: {csv_path}")
    ipp = (report.get("ipp") or {}).get("attributes", {})
    if ipp:
        print(
            "IPP:",
            ipp.get("printer-state"),
            ipp.get("printer-state-reasons"),
            "firmware",
            ipp.get("printer-firmware-string-version"),
        )
    remote = report.get("remote_ui") or {}
    if remote:
        job_summary = (remote.get("job_history") or {}).get("summary", {})
        print(
            "Remote UI:",
            "zadania",
            job_summary.get("total"),
            job_summary.get("statuses"),
            "OK ml",
            job_summary.get("ok_total_ink_ml"),
            "koszt OK PLN brutto",
            job_summary.get("ok_total_cost_pln_gross"),
            "kompletna",
            (remote.get("job_history") or {}).get("complete"),
        )
    for error in report["errors"]:
        print(f"Błąd {error['source']}: {redact_error_text(error['error'], args.host)}", file=sys.stderr)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
