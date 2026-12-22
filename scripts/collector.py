#!/usr/bin/env python3
"""Offline prototype collector for Canon PRO-1000 data (E3).

This prototype is intentionally offline and read-only:
- It consumes simulated/local JSON input; it has no network client and no
  printer setters, print jobs, cleaning actions or configuration changes.
- Printer snapshots are normalized and redacted before storage.
- Events are appended to an append-only JSONL log with a trailing-newline
  recovery step for power loss, deterministic idempotency by run_id and
  conflict detection.
- A summary is written atomically and can be rebuilt from the event log.

The real read-only network reader remains scripts/read_printer.py; its output
format is compatible with the ``printer`` section of the simulated input.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path

import read_printer as rp

SCHEMA_VERSION = 1
DEFAULT_DATA_DIR = Path("local-data/collector")
EVENT_LOG_NAME = "events.jsonl"
SUMMARY_NAME = "summary.json"
SUMMARY_TMP_PREFIX = SUMMARY_NAME + ".tmp-"
MAX_STORED_WARNINGS = 50
NUMERIC_JOB_FIELDS = set(rp.INK_FIELDS + ["TOTAL_INK", "USED_AREA", "COST_PLN_GROSS"])


class CollectorError(RuntimeError):
    """Read-only collector validation, storage or recovery error."""


def canonical_json(value) -> str:
    """Deterministic JSON used for idempotency and conflict comparisons."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def parse_timestamp(value, field="timestamp") -> dt.datetime:
    """Parse an ISO-8601 timestamp with timezone and normalize to UTC."""
    if not isinstance(value, str) or not value.strip():
        raise CollectorError(f"Brak poprawnego znacznika czasu: {field}")
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError as exc:
        raise CollectorError(f"Niepoprawny znacznik czasu {field}: {value!r}") from exc
    if parsed.tzinfo is None:
        raise CollectorError(f"Znacznik czasu bez strefy: {field}")
    return parsed.astimezone(dt.timezone.utc)


def format_timestamp(parsed: dt.datetime) -> str:
    return parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_number(value):
    """Return (number_or_None, is_valid); missing values are valid None."""
    if value is None:
        return None, True
    if isinstance(value, str) and not value.strip():
        return None, True
    if isinstance(value, bool):
        return None, False
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None, False
    if not math.isfinite(number):
        return None, False
    return number, True


def sanitize_value(value):
    """Recursively redact known sensitive XML/IPP keys in simulated data."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key in rp.SENSITIVE_IPP_KEYS or rp.redact_xml_key(str(key)):
                result[key] = rp.REDACTED
            else:
                result[key] = sanitize_value(item)
        return result
    if isinstance(value, list):
        return [sanitize_value(item) for item in value]
    return value


def normalize_jobs(raw_jobs):
    """Normalize job history rows, dropping private fields and missing -> None."""
    warnings = []
    if raw_jobs is None:
        return [], warnings
    if not isinstance(raw_jobs, list):
        return [], ["sekcja jobs nie jest listą — pominięto"]
    jobs = []
    for index, row in enumerate(raw_jobs):
        if not isinstance(row, dict):
            warnings.append(f"jobs[{index}]: wiersz nie jest obiektem — pominięto")
            continue
        normalized = {}
        for field in rp.JOB_FIELDS:
            if field not in row:
                normalized[field] = None
                continue
            value = row[field]
            if field in NUMERIC_JOB_FIELDS:
                number, valid = _parse_number(value)
                if not valid:
                    warnings.append(f"jobs[{index}].{field}: niepoprawna liczba — zapisano null")
                normalized[field] = number
            else:
                normalized[field] = None if value is None else str(value)
        jobs.append(normalized)
    return jobs, warnings


def normalize_ipp(raw_ipp):
    warnings = []
    if raw_ipp is None:
        return None, warnings
    if not isinstance(raw_ipp, dict):
        return None, ["sekcja printer.ipp nie jest obiektem — pominięto"]
    attributes = raw_ipp.get("attributes")
    if not isinstance(attributes, dict):
        return None, ["printer.ipp.attributes nie jest obiektem — pominięto"]
    status = raw_ipp.get("status_code")
    return {
        "status_code": None if status is None else str(status),
        "attributes": sanitize_value(attributes),
    }, warnings


def normalize_printer(raw_printer):
    if raw_printer is None:
        return None, []
    if not isinstance(raw_printer, dict):
        return None, ["sekcja printer nie jest obiektem — pominięto"]

    warnings = []
    ipp, ipp_warnings = normalize_ipp(raw_printer.get("ipp"))
    warnings.extend(ipp_warnings)

    remote_raw = raw_printer.get("remote_ui")
    remote = None
    if remote_raw is not None:
        if isinstance(remote_raw, dict):
            remote = sanitize_value(remote_raw)
        else:
            warnings.append("sekcja printer.remote_ui nie jest obiektem — pominięto")

    jobs_raw = raw_printer.get("jobs")
    if jobs_raw is None and isinstance(remote_raw, dict):
        job_history = remote_raw.get("job_history")
        if isinstance(job_history, dict):
            jobs_raw = job_history.get("jobs")
    if isinstance(remote, dict):
        job_history = remote.get("job_history")
        if isinstance(job_history, dict) and "jobs" in job_history:
            job_history = dict(job_history)
            job_history.pop("jobs", None)
            remote["job_history"] = job_history

    jobs, job_warnings = normalize_jobs(jobs_raw)
    warnings.extend(job_warnings)
    payload = {"ipp": ipp, "remote_ui": remote, "jobs": jobs}
    return payload, warnings


def normalize_energy(raw_energy, max_gap_s=300.0):
    """Validate simulated power samples and compute energy Wh/kWh."""
    if raw_energy is None:
        return None, []
    if max_gap_s <= 0:
        raise CollectorError("max_gap_s musi być większe od zera")
    if isinstance(raw_energy, list):
        raw_energy = {"source": "simulated", "samples": raw_energy}
    if not isinstance(raw_energy, dict):
        return None, ["sekcja energy nie jest obiektem — pominięto"]
    samples_raw = raw_energy.get("samples")
    if not isinstance(samples_raw, list):
        return None, ["energy.samples nie jest listą — pominięto"]

    source = raw_energy.get("source")
    if not isinstance(source, str) or not source.strip():
        source = "unspecified"
    warnings = []
    skipped = 0
    valid = []
    for index, item in enumerate(samples_raw):
        if not isinstance(item, dict):
            skipped += 1
            warnings.append(f"energy.samples[{index}]: próbka nie jest obiektem — pominięto")
            continue
        timestamp_raw = item.get("timestamp")
        if timestamp_raw is None:
            skipped += 1
            warnings.append(f"energy.samples[{index}]: brak timestamp — pominięto")
            continue
        try:
            timestamp = parse_timestamp(timestamp_raw, f"energy.samples[{index}].timestamp")
        except CollectorError as exc:
            skipped += 1
            warnings.append(str(exc))
            continue
        power, valid_power = _parse_number(item.get("power_w"))
        if not valid_power or power is None:
            skipped += 1
            warnings.append(f"energy.samples[{index}]: brak/niepoprawna power_w — pominięto")
            continue
        if power < 0:
            skipped += 1
            warnings.append(f"energy.samples[{index}]: ujemna power_w — pominięto")
            continue
        valid.append({"timestamp": timestamp, "power_w": power})

    out_of_order = any(b["timestamp"] < a["timestamp"] for a, b in zip(valid, valid[1:]))
    if out_of_order:
        warnings.append("energy.samples: próbki poza kolejnością — posortowano")
    valid.sort(key=lambda item: item["timestamp"])

    deduplicated = []
    seen = set()
    duplicates = 0
    for item in valid:
        key = item["timestamp"]
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        deduplicated.append(item)
    if duplicates:
        warnings.append(f"energy.samples: pominięto {duplicates} duplikatów znacznika czasu")
    valid = deduplicated

    energy_wh = 0.0
    gaps = []
    for previous, current in zip(valid, valid[1:]):
        dt_s = (current["timestamp"] - previous["timestamp"]).total_seconds()
        if dt_s <= 0:
            continue
        if dt_s > max_gap_s:
            gaps.append({
                "from_utc": format_timestamp(previous["timestamp"]),
                "to_utc": format_timestamp(current["timestamp"]),
                "duration_s": round(dt_s, 3),
            })
            continue
        energy_wh += (previous["power_w"] + current["power_w"]) / 2.0 * dt_s / 3600.0

    powers = [item["power_w"] for item in valid]
    duration_s = (
        round((valid[-1]["timestamp"] - valid[0]["timestamp"]).total_seconds(), 3)
        if len(valid) > 1 else 0.0
    )
    summary = {
        "sample_count": len(valid),
        "skipped_count": skipped,
        "duplicate_timestamp_count": duplicates,
        "out_of_order": out_of_order,
        "first_timestamp_utc": format_timestamp(valid[0]["timestamp"]) if valid else None,
        "last_timestamp_utc": format_timestamp(valid[-1]["timestamp"]) if valid else None,
        "duration_s": duration_s,
        "min_power_w": round(min(powers), 6) if powers else None,
        "max_power_w": round(max(powers), 6) if powers else None,
        "mean_power_w": round(sum(powers) / len(powers), 6) if powers else None,
        "energy_wh": round(energy_wh, 9),
        "energy_kwh": round(energy_wh / 1000.0, 12),
        "max_gap_s": max_gap_s,
        "gaps": gaps,
    }
    samples = [
        {"timestamp_utc": format_timestamp(item["timestamp"]), "power_w": item["power_w"]}
        for item in valid
    ]
    return {"source": source, "samples": samples, "summary": summary}, warnings


def normalize_run(raw, max_gap_s=300.0):
    """Validate one simulated run and return a normalized structure."""
    if not isinstance(raw, dict):
        raise CollectorError("Wejście musi być obiektem JSON")
    if raw.get("schema_version") != SCHEMA_VERSION:
        raise CollectorError(
            f"Nieobsługiwana wersja schematu: {raw.get('schema_version')!r} (oczekiwana {SCHEMA_VERSION})"
        )
    run_id = raw.get("run_id")
    if not isinstance(run_id, str) or not run_id.strip():
        raise CollectorError("Brak poprawnego run_id")
    run_id = run_id.strip()
    captured_at = parse_timestamp(raw.get("captured_at"), "captured_at")

    printer, printer_warnings = normalize_printer(raw.get("printer"))
    energy_raw = raw.get("energy")
    if energy_raw is None and "energy_samples" in raw:
        energy_raw = {
            "source": raw.get("energy_source", "simulated"),
            "samples": raw.get("energy_samples"),
        }
    energy, energy_warnings = normalize_energy(energy_raw, max_gap_s=max_gap_s)

    if printer is None and energy is None:
        raise CollectorError("Wejście nie zawiera sekcji printer ani energy")
    if printer is not None and all(printer.get(key) is None for key in ("ipp", "remote_ui")) and not printer.get("jobs"):
        if energy is None:
            raise CollectorError("Sekcja printer nie zawiera użytecznych danych")

    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "captured_at_utc": format_timestamp(captured_at),
        "printer": printer,
        "printer_warnings": printer_warnings,
        "energy": energy,
        "energy_warnings": energy_warnings,
    }


def _make_event(event_type, run_id, timestamp_utc, data, warnings):
    event_id = hashlib.sha256(
        f"{SCHEMA_VERSION}|{run_id}|{event_type}".encode("utf-8")
    ).hexdigest()[:32]
    stored_warnings = list(warnings[:MAX_STORED_WARNINGS])
    return {
        "schema_version": SCHEMA_VERSION,
        "event_id": event_id,
        "event_type": event_type,
        "timestamp_utc": timestamp_utc,
        "run_id": run_id,
        "warnings": stored_warnings,
        "warnings_total": len(warnings),
        "data": data,
    }


def build_events(normalized):
    events = []
    run_id = normalized["run_id"]
    timestamp = normalized["captured_at_utc"]
    if normalized["printer"] is not None:
        events.append(_make_event(
            "printer_snapshot", run_id, timestamp,
            normalized["printer"], normalized["printer_warnings"],
        ))
    if normalized["energy"] is not None:
        events.append(_make_event(
            "energy_window", run_id, timestamp,
            normalized["energy"], normalized["energy_warnings"],
        ))
    return events


def _reject_json_constant(token):
    raise ValueError(f"Niedozwolona stała JSON: {token}")


def _loads_json(text):
    return json.loads(text, parse_constant=_reject_json_constant)


def _validate_event_line(line, lineno):
    try:
        text = line.decode("utf-8")
        event = _loads_json(text)
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        raise CollectorError(f"Uszkodzona linia {lineno} w logu zdarzeń: {exc}") from exc
    if not isinstance(event, dict):
        raise CollectorError(f"Linia {lineno} w logu zdarzeń nie jest obiektem")
    for key in ("schema_version", "event_id", "event_type", "timestamp_utc", "run_id", "data"):
        if key not in event:
            raise CollectorError(f"Linia {lineno} w logu zdarzeń nie ma pola {key}")
    return event


def _fsync_dir(directory):
    try:
        fd = os.open(str(directory), os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def recover_log(log_path):
    """Recover an incomplete trailing line left by a power loss.

    Complete lines are validated first. A malformed complete line is a hard
    error and leaves the file untouched; only a trailing partial line without
    a newline is truncated to the last complete line.
    """
    path = Path(log_path)
    if not path.exists():
        return {"recovered_partial_tail_bytes": 0, "truncated": False}
    data = path.read_bytes()
    if not data:
        return {"recovered_partial_tail_bytes": 0, "truncated": False}

    last_newline = data.rfind(b"\n")
    complete = data[:last_newline + 1] if last_newline != -1 else b""
    partial = data[last_newline + 1:] if last_newline != -1 else data

    for lineno, line in enumerate(complete.splitlines(), start=1):
        if not line:
            raise CollectorError(f"Pusta linia {lineno} w logu zdarzeń")
        _validate_event_line(line, lineno)

    if not partial:
        return {"recovered_partial_tail_bytes": 0, "truncated": False}

    with path.open("r+b") as handle:
        handle.truncate(len(complete))
        handle.flush()
        os.fsync(handle.fileno())
    _fsync_dir(path.parent)
    return {"recovered_partial_tail_bytes": len(partial), "truncated": True}


def load_events(log_path):
    path = Path(log_path)
    if not path.exists():
        return []
    data = path.read_bytes()
    if not data:
        return []
    if not data.endswith(b"\n"):
        raise CollectorError("Log zdarzeń ma niepełną końcową linię — najpierw odzyskaj log")
    events = []
    for lineno, line in enumerate(data.splitlines(), start=1):
        if not line:
            raise CollectorError(f"Pusta linia {lineno} w logu zdarzeń")
        events.append(_validate_event_line(line, lineno))
    return events


def _write_all(fd, payload):
    view = memoryview(payload)
    while view:
        written = os.write(fd, view)
        if written <= 0:
            raise OSError("Nie zapisano danych do logu zdarzeń")
        view = view[written:]


def append_events(log_path, events):
    """Append events idempotently; detect conflicting payloads for same event_id."""
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    recovery = recover_log(path)
    existing = load_events(path)
    existing_by_id = {event["event_id"]: event for event in existing}
    pending = {}
    skipped = 0
    for event in events:
        if not isinstance(event, dict) or "event_id" not in event:
            raise CollectorError("Próba zapisu niepoprawnego zdarzenia")
        event_id = event["event_id"]
        if event_id in existing_by_id:
            if canonical_json(existing_by_id[event_id]) != canonical_json(event):
                raise CollectorError(f"Konflikt zdarzenia {event_id}: istnieje z inną treścią")
            skipped += 1
            continue
        if event_id in pending:
            if canonical_json(pending[event_id]) != canonical_json(event):
                raise CollectorError(f"Konflikt zdarzenia {event_id} w tej samej partii")
            skipped += 1
            continue
        pending[event_id] = event

    new_events = list(pending.values())
    if new_events:
        payload = "".join(canonical_json(event) + "\n" for event in new_events).encode("utf-8")
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            _write_all(fd, payload)
            os.fsync(fd)
        finally:
            os.close(fd)
        _fsync_dir(path.parent)

    return {
        "added": len(new_events),
        "skipped_duplicates": skipped,
        "total_events": len(existing) + len(new_events),
        "recovered_partial_tail_bytes": recovery["recovered_partial_tail_bytes"],
    }


def summarize_events(events, generated_at=None):
    counts = {}
    warnings_total = 0
    run_ids = set()
    latest_snapshot = None
    latest_energy = None
    energy_windows = 0
    energy_total_wh = 0.0

    for event in events:
        event_type = event.get("event_type")
        counts[event_type] = counts.get(event_type, 0) + 1
        warnings_total += int(event.get("warnings_total", len(event.get("warnings", []))) or 0)
        if event.get("run_id") is not None:
            run_ids.add(event.get("run_id"))
        if event_type == "printer_snapshot":
            if latest_snapshot is None or event.get("timestamp_utc", "") >= latest_snapshot.get("timestamp_utc", ""):
                latest_snapshot = event
        elif event_type == "energy_window":
            energy_windows += 1
            summary = (event.get("data") or {}).get("summary") or {}
            energy_total_wh += float(summary.get("energy_wh") or 0.0)
            if latest_energy is None or event.get("timestamp_utc", "") >= latest_energy.get("timestamp_utc", ""):
                latest_energy = event

    latest_snapshot_summary = None
    if latest_snapshot is not None:
        data = latest_snapshot.get("data") or {}
        attributes = ((data.get("ipp") or {}).get("attributes")) or {}
        latest_snapshot_summary = {
            "timestamp_utc": latest_snapshot.get("timestamp_utc"),
            "run_id": latest_snapshot.get("run_id"),
            "printer_state": attributes.get("printer-state"),
            "printer_state_reasons": attributes.get("printer-state-reasons"),
            "firmware": attributes.get("printer-firmware-string-version"),
            "marker_levels": attributes.get("marker-levels"),
            "queued_job_count": attributes.get("queued-job-count"),
            "job_count": len(data.get("jobs") or []),
            "warnings_total": int(latest_snapshot.get("warnings_total", 0) or 0),
        }

    latest_energy_summary = None
    if latest_energy is not None:
        latest_energy_summary = {
            "timestamp_utc": latest_energy.get("timestamp_utc"),
            "run_id": latest_energy.get("run_id"),
            "summary": (latest_energy.get("data") or {}).get("summary") or {},
        }

    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at_utc": generated_at or format_timestamp(dt.datetime.now(dt.timezone.utc)),
        "read_only": True,
        "event_count": len(events),
        "event_types": dict(sorted(counts.items())),
        "run_count": len(run_ids),
        "warnings_total": warnings_total,
        "energy_windows": energy_windows,
        "energy_total_wh": round(energy_total_wh, 9),
        "latest_snapshot": latest_snapshot_summary,
        "latest_energy": latest_energy_summary,
    }


def build_summary(data_dir):
    events = load_events(Path(data_dir) / EVENT_LOG_NAME)
    return summarize_events(events)


def write_summary_atomic(path, summary):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    for stale in path.parent.glob(SUMMARY_TMP_PREFIX + "*"):
        try:
            stale.unlink()
        except OSError:
            pass
    fd, tmp_name = tempfile.mkstemp(prefix=SUMMARY_TMP_PREFIX, dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False))
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
        _fsync_dir(path.parent)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def load_input(input_path):
    if input_path == "-":
        text = sys.stdin.read()
    else:
        path = Path(input_path)
        if not path.is_file():
            raise CollectorError(f"Nie znaleziono pliku wejściowego: {input_path}")
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise CollectorError(f"Nie można odczytać pliku wejściowego: {exc}") from exc
    try:
        return _loads_json(text)
    except (ValueError, json.JSONDecodeError) as exc:
        raise CollectorError(f"Niepoprawny JSON wejściowy: {exc}") from exc


def run_collector(input_path, data_dir=DEFAULT_DATA_DIR, dry_run=False, max_gap_s=300.0):
    raw = load_input(input_path)
    normalized = normalize_run(raw, max_gap_s=max_gap_s)
    events = build_events(normalized)
    if dry_run:
        return {
            "dry_run": True,
            "stats": {"added": 0, "skipped_duplicates": 0, "prepared": len(events)},
            "summary": summarize_events(events),
        }
    data_dir = Path(data_dir)
    stats = append_events(data_dir / EVENT_LOG_NAME, events)
    summary = build_summary(data_dir)
    write_summary_atomic(data_dir / SUMMARY_NAME, summary)
    return {"dry_run": False, "stats": stats, "summary": summary}


def build_parser():
    parser = argparse.ArgumentParser(
        description="Offline prototyp kolektora E3 (tylko symulowane dane, bez sieci i setterów)."
    )
    parser.add_argument("--input", required=True, help="Symulowany plik JSON lub - dla stdin")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Lokalny katalog danych (poza repo)")
    parser.add_argument("--dry-run", action="store_true", help="Waliduj i pokaż podsumowanie bez zapisu")
    parser.add_argument(
        "--max-energy-gap-s", type=float, default=300.0,
        help="Maksymalna przerwa między próbkami energii wliczana do całki (s)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        result = run_collector(
            args.input, data_dir=args.data_dir,
            dry_run=args.dry_run, max_gap_s=args.max_energy_gap_s,
        )
    except (CollectorError, OSError) as exc:
        print(f"Błąd kolektora: {exc}", file=sys.stderr)
        return 1

    stats = result["stats"]
    summary = result["summary"]
    mode = "dry-run" if result["dry_run"] else "zapis"
    print(f"Tryb: {mode}")
    if result["dry_run"]:
        print(f"Zdarzenia: przygotowane={stats.get('prepared', 0)}")
    else:
        print(
            "Zdarzenia:",
            f"dodane={stats.get('added', 0)}",
            f"duplikaty={stats.get('skipped_duplicates', 0)}",
            f"łącznie={summary.get('event_count', 0)}",
        )
        if stats.get("recovered_partial_tail_bytes"):
            print(f"Odzyskano po niepełnym zapisie: {stats['recovered_partial_tail_bytes']} B")
    latest = summary.get("latest_snapshot")
    if latest:
        print(
            "Snapshot:",
            f"stan={latest.get('printer_state')}",
            f"firmware={latest.get('firmware')}",
            f"zadania={latest.get('job_count')}",
        )
    latest_energy = summary.get("latest_energy")
    if latest_energy:
        energy_summary = latest_energy.get("summary") or {}
        print(
            "Energia:",
            f"próbki={energy_summary.get('sample_count')}",
            f"energia_Wh={energy_summary.get('energy_wh')}",
        )
    print(f"Ostrzeżenia: {summary.get('warnings_total', 0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
