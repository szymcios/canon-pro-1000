import ast
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import collector as col  # noqa: E402
import read_printer as rp  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "e3_simulated.json"


def load_fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class NormalizationTests(unittest.TestCase):
    def test_fixture_is_normalized_redacted_and_missing_is_null(self):
        normalized = col.normalize_run(load_fixture())
        self.assertEqual(normalized["schema_version"], col.SCHEMA_VERSION)
        self.assertEqual(normalized["run_id"], "sim-2026-12-22T15-30-00Z")
        self.assertEqual(normalized["captured_at_utc"], "2026-12-22T15:30:00Z")

        printer = normalized["printer"]
        attrs = printer["ipp"]["attributes"]
        self.assertEqual(attrs["printer-state"], "idle")
        self.assertEqual(attrs["printer-firmware-string-version"], "3.010")
        self.assertEqual(attrs["printer-uri-supported"], rp.REDACTED)
        self.assertEqual(attrs["printer-device-id"], rp.REDACTED)
        self.assertEqual(printer["ipp"]["status_code"], "successful-ok")

        remote = printer["remote_ui"]
        self.assertEqual(remote["system"]["PAGE_SYSTEMINFO"]["ROM_VER"], "3.010")
        self.assertEqual(remote["system"]["PAGE_SYSTEMINFO"]["SERIAL_NUM"], rp.REDACTED)
        self.assertEqual(remote["system"]["PAGE_SYSTEMINFO"]["PRINTER_NAME"], rp.REDACTED)
        self.assertNotIn("jobs", remote["job_history"])
        self.assertEqual(remote["job_history"]["summary"]["total"], 2)

        jobs = printer["jobs"]
        self.assertEqual(len(jobs), 2)
        self.assertNotIn("DOC", jobs[0])
        self.assertNotIn("USER", jobs[0])
        self.assertAlmostEqual(jobs[0]["TOTAL_INK"], 1.605)
        self.assertAlmostEqual(jobs[0]["USED_AREA"], 1247.0)
        self.assertAlmostEqual(jobs[0]["InkMbk"], 0.5)
        self.assertIsNone(jobs[0]["InkYel"])
        self.assertIsNone(jobs[0]["COST_PLN_GROSS"])
        self.assertEqual(jobs[1]["STATUS"], "CANCEL")
        self.assertEqual(normalized["printer_warnings"], [])

        energy = normalized["energy"]
        self.assertEqual(energy["source"], "simulated")
        self.assertEqual(len(energy["samples"]), 3)
        summary = energy["summary"]
        self.assertEqual(summary["sample_count"], 3)
        self.assertEqual(summary["skipped_count"], 0)
        self.assertEqual(summary["duplicate_timestamp_count"], 0)
        self.assertEqual(summary["gaps"], [])
        self.assertAlmostEqual(summary["energy_wh"], 0.003333333, places=9)
        self.assertEqual(normalized["energy_warnings"], [])

    def test_invalid_schema_timestamp_and_empty_input_raise(self):
        raw = load_fixture()
        raw["schema_version"] = 2
        with self.assertRaises(col.CollectorError):
            col.normalize_run(raw)

        raw = load_fixture()
        raw["captured_at"] = "not-a-timestamp"
        with self.assertRaises(col.CollectorError):
            col.normalize_run(raw)

        raw = load_fixture()
        raw["captured_at"] = "2026-12-22T15:30:00"
        with self.assertRaises(col.CollectorError):
            col.normalize_run(raw)

        with self.assertRaises(col.CollectorError):
            col.normalize_run({"schema_version": 1, "run_id": "x", "captured_at": "2026-12-22T15:30:00Z"})

        with self.assertRaises(col.CollectorError):
            col.normalize_run({"schema_version": 1, "run_id": "x", "captured_at": "2026-12-22T15:30:00Z", "printer": {}})

    def test_energy_validation_sorting_dedup_and_gap(self):
        raw = {
            "schema_version": 1,
            "run_id": "energy-edge-cases",
            "captured_at": "2026-12-22T15:30:00Z",
            "energy": {
                "source": "simulated",
                "samples": [
                    {"timestamp": "2026-12-22T15:30:05Z", "power_w": 20},
                    {"timestamp": "2026-12-22T15:30:00Z", "power_w": 10},
                    {"timestamp": "2026-12-22T15:30:00Z", "power_w": 15},
                    {"timestamp": "2026-12-22T15:30:20Z", "power_w": 30},
                    {"timestamp": "2026-12-22T15:30:30Z", "power_w": -1},
                    {"timestamp": "2026-12-22T15:30:35Z"},
                    "bad-row",
                ],
            },
        }
        normalized = col.normalize_run(raw, max_gap_s=10)
        energy = normalized["energy"]
        self.assertEqual([sample["timestamp_utc"] for sample in energy["samples"]], [
            "2026-12-22T15:30:00Z",
            "2026-12-22T15:30:05Z",
            "2026-12-22T15:30:20Z",
        ])
        summary = energy["summary"]
        self.assertTrue(summary["out_of_order"])
        self.assertEqual(summary["sample_count"], 3)
        self.assertEqual(summary["duplicate_timestamp_count"], 1)
        self.assertEqual(summary["skipped_count"], 3)
        self.assertEqual(len(summary["gaps"]), 1)
        self.assertEqual(summary["gaps"][0]["duration_s"], 15.0)
        # Only the 0->5 s interval is within max_gap_s=10; duplicate at 0 s kept first value 10 W.
        self.assertAlmostEqual(summary["energy_wh"], (10 + 20) / 2.0 * 5 / 3600.0, places=9)
        self.assertEqual(summary["min_power_w"], 10.0)
        self.assertEqual(summary["max_power_w"], 30.0)
        self.assertGreaterEqual(len(normalized["energy_warnings"]), 3)

    def test_malformed_printer_sections_warn_and_missing_values_stay_null(self):
        raw = {
            "schema_version": 1,
            "run_id": "malformed-printer",
            "captured_at": "2026-12-22T15:30:00Z",
            "printer": {
                "ipp": "not-an-object",
                "remote_ui": "not-an-object",
                "jobs": [
                    {"START_TIME": "24/11/2026 22:06:27", "STATUS": "OK", "TOTAL_INK": "not-a-number"},
                    "bad-row",
                ],
            },
        }
        normalized = col.normalize_run(raw)
        printer = normalized["printer"]
        self.assertIsNone(printer["ipp"])
        self.assertIsNone(printer["remote_ui"])
        self.assertEqual(len(printer["jobs"]), 1)
        self.assertIsNone(printer["jobs"][0]["TOTAL_INK"])
        self.assertEqual(normalized["printer_warnings"].count("bad-row"), 0)
        joined = "\n".join(normalized["printer_warnings"])
        self.assertIn("nie jest obiektem", joined)
        self.assertIn("niepoprawna liczba", joined)
        self.assertIn("wiersz nie jest obiektem", joined)


class StorageRecoveryTests(unittest.TestCase):
    def _events(self):
        normalized = col.normalize_run(load_fixture())
        return col.build_events(normalized)

    def test_append_is_idempotent_and_conflict_is_rejected(self):
        events = self._events()
        self.assertEqual(sorted(event["event_type"] for event in events), ["energy_window", "printer_snapshot"])
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / col.EVENT_LOG_NAME
            first = col.append_events(log, events)
            self.assertEqual(first["added"], 2)
            self.assertEqual(first["skipped_duplicates"], 0)
            self.assertEqual(first["total_events"], 2)

            second = col.append_events(log, events)
            self.assertEqual(second["added"], 0)
            self.assertEqual(second["skipped_duplicates"], 2)
            self.assertEqual(second["total_events"], 2)
            self.assertEqual(len(col.load_events(log)), 2)

            changed = load_fixture()
            changed["printer"]["ipp"]["attributes"]["printer-state"] = "processing"
            conflict_events = col.build_events(col.normalize_run(changed))
            before = log.read_bytes()
            with self.assertRaises(col.CollectorError):
                col.append_events(log, conflict_events)
            self.assertEqual(log.read_bytes(), before)

    def test_power_loss_truncated_tail_is_recovered_and_rerun_completes(self):
        events = self._events()
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / col.EVENT_LOG_NAME
            first_line = col.canonical_json(events[0]).encode("utf-8") + b"\n"
            partial_tail = col.canonical_json(events[1]).encode("utf-8")[:25]
            self.assertFalse(partial_tail.endswith(b"\n"))
            log.write_bytes(first_line + partial_tail)

            recovery = col.recover_log(log)
            self.assertTrue(recovery["truncated"])
            self.assertEqual(recovery["recovered_partial_tail_bytes"], len(partial_tail))
            self.assertEqual(log.read_bytes(), first_line)
            self.assertEqual(len(col.load_events(log)), 1)

            stats = col.append_events(log, events)
            self.assertEqual(stats["added"], 1)
            self.assertEqual(stats["skipped_duplicates"], 1)
            self.assertEqual(stats["total_events"], 2)
            self.assertEqual(stats["recovered_partial_tail_bytes"], 0)
            loaded = col.load_events(log)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(col.summarize_events(loaded)["event_count"], 2)

    def test_corrupt_complete_line_fails_closed_without_modifying_file(self):
        events = self._events()
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / col.EVENT_LOG_NAME
            content = col.canonical_json(events[0]).encode("utf-8") + b"\n{not-json}\n"
            log.write_bytes(content)
            with self.assertRaises(col.CollectorError):
                col.recover_log(log)
            self.assertEqual(log.read_bytes(), content)
            with self.assertRaises(col.CollectorError):
                col.append_events(log, events)
            self.assertEqual(log.read_bytes(), content)

    def test_atomic_summary_preserves_old_file_on_failure_and_cleans_temp(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp)
            summary_path = data_dir / col.SUMMARY_NAME
            summary_path.write_text('{"old": true}\n', encoding="utf-8")
            stale = data_dir / (col.SUMMARY_TMP_PREFIX + "stale")
            stale.write_text("partial", encoding="utf-8")

            with mock.patch("collector.os.replace", side_effect=OSError("power cut")):
                with self.assertRaises(OSError):
                    col.write_summary_atomic(summary_path, {"new": True})

            self.assertEqual(summary_path.read_text(encoding="utf-8"), '{"old": true}\n')
            self.assertEqual(list(data_dir.glob(col.SUMMARY_TMP_PREFIX + "*")), [])

            col.write_summary_atomic(summary_path, {"new": True})
            self.assertEqual(json.loads(summary_path.read_text(encoding="utf-8")), {"new": True})
            self.assertEqual(list(data_dir.glob(col.SUMMARY_TMP_PREFIX + "*")), [])

    def test_summary_is_rebuilt_from_log_without_existing_summary(self):
        events = self._events()
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp)
            col.append_events(data_dir / col.EVENT_LOG_NAME, events)
            self.assertFalse((data_dir / col.SUMMARY_NAME).exists())
            summary = col.build_summary(data_dir)
            self.assertEqual(summary["event_count"], 2)
            self.assertEqual(summary["event_types"], {"energy_window": 1, "printer_snapshot": 1})
            self.assertEqual(summary["latest_snapshot"]["printer_state"], "idle")
            self.assertEqual(summary["latest_snapshot"]["firmware"], "3.010")
            self.assertEqual(summary["latest_snapshot"]["job_count"], 2)
            self.assertEqual(summary["latest_energy"]["summary"]["sample_count"], 3)


class CliAndSafetyTests(unittest.TestCase):
    def test_dry_run_validates_without_creating_data_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "collector"
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = col.main(["--input", str(FIXTURE), "--data-dir", str(data_dir), "--dry-run"])
            self.assertEqual(rc, 0)
            self.assertFalse(data_dir.exists())
            text = out.getvalue()
            self.assertIn("Tryb: dry-run", text)
            self.assertIn("przygotowane=2", text)
            self.assertIn("stan=idle", text)

    def test_cli_write_creates_log_and_summary_and_duplicate_run_is_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "collector"
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = col.main(["--input", str(FIXTURE), "--data-dir", str(data_dir)])
            self.assertEqual(rc, 0)
            log = data_dir / col.EVENT_LOG_NAME
            summary_path = data_dir / col.SUMMARY_NAME
            self.assertTrue(log.is_file())
            self.assertTrue(summary_path.is_file())
            self.assertEqual(len(log.read_text(encoding="utf-8").splitlines()), 2)
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            self.assertTrue(summary["read_only"])
            self.assertEqual(summary["event_count"], 2)
            self.assertEqual(summary["latest_snapshot"]["printer_state"], "idle")
            self.assertEqual(summary["latest_energy"]["summary"]["sample_count"], 3)

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = col.main(["--input", str(FIXTURE), "--data-dir", str(data_dir)])
            self.assertEqual(rc, 0)
            self.assertIn("duplikaty=2", out.getvalue())
            self.assertEqual(len(log.read_text(encoding="utf-8").splitlines()), 2)

    def test_cli_invalid_input_fails_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not-json", encoding="utf-8")
            data_dir = Path(tmp) / "collector"
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = col.main(["--input", str(bad), "--data-dir", str(data_dir)])
            self.assertEqual(rc, 1)
            self.assertFalse(data_dir.exists())
            self.assertIn("Błąd kolektora", err.getvalue())

    def test_collector_source_has_no_network_or_process_imports(self):
        tree = ast.parse((ROOT / "scripts" / "collector.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        forbidden = {"socket", "urllib", "http", "subprocess", "ssl", "requests", "ftplib", "telnetlib"}
        self.assertTrue(imported.isdisjoint(forbidden), imported & forbidden)


if __name__ == "__main__":
    unittest.main()
