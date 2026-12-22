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
import http.cookiejar
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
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
}

SENSITIVE_IPP_KEYS = {
    "printer-uuid",
    "printer-device-id",
    "printer-uri-supported",
    "printer-icons",
    "printer-more-info",
    "printer-supply-info-uri",
}

REDACTED = "<redacted>"
IPPTOOL = "/usr/bin/ipptool"
IPPTOOL_TEST = "/usr/share/cups/ipptool/get-printer-attributes.test"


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


class RemoteUIClient:
    """Minimal stdlib client for the known read-only Remote UI getters."""

    def __init__(self, host: str, timeout: float = 8.0):
        self.base = f"https://{host}/rui/"
        self.timeout = timeout
        self.sbid = None
        cookie_jar = http.cookiejar.CookieJar()
        context = ssl._create_unverified_context()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(cookie_jar),
            urllib.request.HTTPSHandler(context=context),
        )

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
            with self.opener.open(request, timeout=self.timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return response.read().decode(charset, errors="replace")
        except Exception as exc:  # urllib raises several exception types
            raise PrinterReadError(f"Błąd połączenia z Remote UI ({path}): {exc}") from exc

    def login(self):
        """Start a standard Remote UI session without supplying any password."""
        page = self._request("logon_manager.html")
        pre_sbid = extract_sbid(page)
        logged_in = self._request("index.html", {"SBID": pre_sbid})
        self.sbid = extract_sbid(logged_in)

    def getter(self, endpoint: str, extra=None):
        if endpoint not in {ep for _, ep in READONLY_GETTERS} and endpoint != "job_log_data.cgi":
            raise PrinterReadError(f"Endpoint niedozwolony: {endpoint}")
        data = {"GETINFO": "0"}
        if extra:
            data.update(extra)
        data["SBID"] = self.sbid or ""
        return parse_xml_response(self._request(endpoint, data))

    def logout(self):
        if not self.sbid:
            return
        try:
            self._request("logout.cgi", {"GETINFO": "0", "SBID": self.sbid})
        except PrinterReadError:
            pass


def strip_job_private(job: dict) -> dict:
    """Remove document/user identifiers from one job-history row."""
    cleaned = {}
    for field in JOB_FIELDS:
        if field in job:
            cleaned[field] = job[field]
    # Keep any unexpected non-private fields for schema-change detection.
    for key, value in job.items():
        if key in ("DOC", "USER", "OWNER"):
            continue
        if key not in cleaned:
            cleaned[key] = value
    return cleaned


def _as_float(value) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return 0.0


def gross_pln_per_ml(
    price_per_tank: float = DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK,
    tank_ml: float = DEFAULT_INK_TANK_VOLUME_ML,
) -> float:
    """Return gross PLN per ml from a gross price per ink tank."""
    if price_per_tank <= 0 or tank_ml <= 0:
        raise ValueError("Cena i pojemność muszą być większe od zera")
    return price_per_tank / tank_ml


def add_job_cost(job: dict, gross_pln_per_ml_value: float) -> dict:
    """Add gross ink cost in PLN to one job (ink only, uniform price per ml)."""
    out = dict(job)
    out["COST_PLN_GROSS"] = round(_as_float(out.get("TOTAL_INK")) * gross_pln_per_ml_value, 4)
    return out


def _job_cost(job: dict, gross_pln_per_ml_value: float) -> float:
    if job.get("COST_PLN_GROSS") not in (None, ""):
        return round(_as_float(job.get("COST_PLN_GROSS")), 4)
    return round(_as_float(job.get("TOTAL_INK")) * gross_pln_per_ml_value, 4)


def summarize_jobs(jobs, gross_pln_per_ml_value: float = DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK / DEFAULT_INK_TANK_VOLUME_ML) -> dict:
    """Aggregate job history without exposing private fields."""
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
    ok_ink = [_as_float(j.get("TOTAL_INK")) for j in ok_jobs]
    per_color = {
        field: round(sum(_as_float(j.get(field)) for j in ok_jobs), 3)
        for field in INK_FIELDS
    }
    per_color_cost = {
        field: round(sum(_as_float(j.get(field)) for j in ok_jobs) * gross_pln_per_ml_value, 4)
        for field in INK_FIELDS
    }
    per_month = {}
    for job in jobs:
        when = date_key(job.get("START_TIME"))
        if not when:
            continue
        key = when.strftime("%Y-%m")
        entry = per_month.setdefault(
            key, {"jobs": 0, "ok": 0, "ok_total_ink_ml": 0.0, "ok_cost_pln_gross": 0.0}
        )
        entry["jobs"] += 1
        if job.get("STATUS") == "OK":
            entry["ok"] += 1
            entry["ok_total_ink_ml"] += _as_float(job.get("TOTAL_INK"))
            entry["ok_cost_pln_gross"] += _job_cost(job, gross_pln_per_ml_value)
    for entry in per_month.values():
        entry["ok_total_ink_ml"] = round(entry["ok_total_ink_ml"], 3)
        entry["ok_cost_pln_gross"] = round(entry["ok_cost_pln_gross"], 4)

    all_cost = sum(_job_cost(j, gross_pln_per_ml_value) for j in jobs)
    ok_cost = sum(_job_cost(j, gross_pln_per_ml_value) for j in ok_jobs)
    return {
        "total": len(jobs),
        "statuses": dict(sorted(statuses.items())),
        "first_start": min(starts).strftime("%d/%m/%Y %H:%M:%S") if starts else None,
        "last_end": max(ends).strftime("%d/%m/%Y %H:%M:%S") if ends else None,
        "ok_total_ink_ml": round(sum(ok_ink), 3),
        "ok_min_ink_ml": round(min(ok_ink), 3) if ok_ink else None,
        "ok_max_ink_ml": round(max(ok_ink), 3) if ok_ink else None,
        "ok_mean_ink_ml": round(sum(ok_ink) / len(ok_ink), 3) if ok_ink else None,
        "ok_total_cost_pln_gross": round(ok_cost, 4),
        "all_total_cost_pln_gross": round(all_cost, 4),
        "ok_ink_by_field_ml": per_color,
        "ok_cost_by_field_pln_gross": per_color_cost,
        "by_month": dict(sorted(per_month.items())),
    }


def parse_job_page(response: dict):
    """Return (total, page_start, jobs) from a job_log_data.cgi response."""
    page = response.get("PAGE_JOB") if isinstance(response, dict) else None
    if not isinstance(page, dict):
        raise PrinterReadError("Brak PAGE_JOB w odpowiedzi historii zadań")
    total = int(page.get("JOBLOG_TOAL") or 0)
    start = int(page.get("JOBLOG_START_NUM") or 0)
    jobs = []
    for index in range(200):
        raw = page.get(f"JOB_LOG_{index}")
        if raw is None:
            break
        if not isinstance(raw, dict):
            continue
        jobs.append(strip_job_private(raw))
    return total, start, jobs


def read_job_history(
    client: RemoteUIClient,
    page_size: int = 10,
    max_pages: int = 100,
    gross_pln_per_ml_value: float = DEFAULT_INK_PRICE_GROSS_PLN_PER_TANK / DEFAULT_INK_TANK_VOLUME_ML,
):
    """Read all pages of Remote UI job history (read-only GETINFO)."""
    jobs = []
    seen = set()
    total = None
    start = 0
    pages = 0
    while pages < max_pages:
        response = client.getter("job_log_data.cgi", {"JOB_LOG_NUM": str(start)})
        reported_total, page_start, batch = parse_job_page(response)
        total = reported_total
        pages += 1
        new_jobs = 0
        for job in batch:
            key = (
                job.get("START_TIME"),
                job.get("END_TIME"),
                job.get("STATUS"),
                job.get("TOTAL_INK"),
                job.get("USED_AREA"),
            )
            if key in seen:
                continue
            seen.add(key)
            jobs.append(add_job_cost(job, gross_pln_per_ml_value))
            new_jobs += 1
        if len(jobs) >= total or new_jobs == 0:
            break
        next_start = start + page_size
        if next_start <= start:
            break
        start = next_start
    return {
        "jobs": jobs,
        "pages_read": pages,
        "total_reported": total,
        "summary": summarize_jobs(jobs, gross_pln_per_ml_value=gross_pln_per_ml_value),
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
    for key in list(attributes):
        if key in SENSITIVE_IPP_KEYS:
            attributes[key] = REDACTED
    return {"status_code": status, "attributes": attributes}


def read_ipp(host: str, timeout: float = 8.0) -> dict:
    """Read IPP attributes with a single read-only Get-Printer-Attributes."""
    tool = shutil.which("ipptool") or (IPPTOOL if Path(IPPTOOL).exists() else None)
    if not tool:
        raise PrinterReadError("Brak ipptool w systemie")
    if not Path(IPPTOOL_TEST).exists():
        raise PrinterReadError(f"Brak pliku testowego {IPPTOOL_TEST}")
    uri = f"ipp://{host}/ipp/print"
    try:
        result = subprocess.run(
            [tool, "-tv", "-T", str(int(timeout)), uri, IPPTOOL_TEST],
            capture_output=True,
            text=True,
            timeout=timeout + 5,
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
) -> dict:
    """Open a read-only Remote UI session, collect getters/job history, log out."""
    client = RemoteUIClient(host, timeout=timeout)
    try:
        client.login()
        data = {}
        for name, endpoint in READONLY_GETTERS:
            data[name] = redact_remote_ui(client.getter(endpoint))
        data["job_history"] = read_job_history(client, gross_pln_per_ml_value=gross_pln_per_ml_value)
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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Odczyt tylko-do-odczytu danych Canon PRO-1000 bez użycia LLM/tokenów."
    )
    parser.add_argument("--host", default=os.environ.get("PRINTER_HOST"), help="Adres IPv4 lub nazwa drukarki (lub PRINTER_HOST)")
    parser.add_argument("--out-dir", default="local-data", help="Katalog wyjściowy (domyślnie local-data/)")
    parser.add_argument("--timeout", type=float, default=8.0, help="Limit czasu pojedynczego zapytania w sekundach")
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
    parser.add_argument("--skip-ipp", action="store_true", help="Pomiń odczyt IPP")
    parser.add_argument("--skip-remote-ui", action="store_true", help="Pomiń odczyt Remote UI")
    args = parser.parse_args(argv)

    if not args.host:
        parser.error("Podaj --host lub ustaw zmienną środowiskową PRINTER_HOST")
    if args.skip_ipp and args.skip_remote_ui:
        parser.error("Nie można pominąć obu źródeł")
    try:
        unit_price = gross_pln_per_ml(args.ink_price_gross_pln, args.ink_tank_ml)
    except ValueError as exc:
        parser.error(str(exc))

    report = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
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

    if not args.skip_ipp:
        try:
            report["ipp"] = read_ipp(args.host, timeout=args.timeout)
        except Exception as exc:
            report["errors"].append({"source": "ipp", "error": str(exc)})
            exit_code = 1

    if not args.skip_remote_ui:
        try:
            report["remote_ui"] = collect_remote_ui(
                args.host, timeout=args.timeout, gross_pln_per_ml_value=unit_price
            )
        except Exception as exc:
            report["errors"].append({"source": "remote_ui", "error": str(exc)})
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
        )
    for error in report["errors"]:
        print(f"Błąd {error['source']}: {error['error']}", file=sys.stderr)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
