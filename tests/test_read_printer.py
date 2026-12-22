import contextlib
import io
import json
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import read_printer as rp  # noqa: E402


class ReadPrinterParsingTests(unittest.TestCase):
    def test_extract_sbid_supports_both_input_forms(self):
        page1 = '<input type="hidden" name="SBID" value="abc123">'
        page2 = '<input type="hidden" name="SBID" id="SBID" value="def456">'
        self.assertEqual(rp.extract_sbid(page1), "abc123")
        self.assertEqual(rp.extract_sbid(page2), "def456")
        with self.assertRaises(rp.PrinterReadError):
            rp.extract_sbid("<html>brak</html>")

    def test_xml_response_redacts_identifiers_and_keeps_data(self):
        xml = """<?xml version="1.0"?>
        <response>
          <PAGE_SYSTEMINFO>
            <ROM_VER>3.010</ROM_VER>
            <PRINTER_NAME>SECRET_NAME</PRINTER_NAME>
            <SERIAL_NUM>SECRET_SERIAL</SERIAL_NUM>
            <MAC_ADD>AA-BB-CC-DD-EE-FF</MAC_ADD>
          </PAGE_SYSTEMINFO>
          <RESULT>RD_PAGE_SYS</RESULT>
        </response>"""
        parsed = rp.parse_xml_response(xml)
        self.assertEqual(parsed["PAGE_SYSTEMINFO"]["ROM_VER"], "3.010")
        redacted = rp.redact_remote_ui(parsed)
        info = redacted["PAGE_SYSTEMINFO"]
        self.assertEqual(info["ROM_VER"], "3.010")
        for key in ("PRINTER_NAME", "SERIAL_NUM", "MAC_ADD"):
            self.assertEqual(info[key], rp.REDACTED)

    def test_xml_session_error_is_reported(self):
        xml = '<response><SES_ERR_URL>ses_err_unmatch.html</SES_ERR_URL><RESULT>RW_SES_NG</RESULT></response>'
        with self.assertRaises(rp.PrinterReadError):
            rp.parse_xml_response(xml)

    def test_parse_ipptool_output_converts_values_and_uses_allowlist(self):
        text = """    Get printer attributes using get-printer-attributes                  [PASS]
        RECEIVED: 123 bytes in response
        status-code = successful-ok (successful-ok)
        queued-job-count (integer) = 0
        color-supported (boolean) = true
        marker-levels (1setOf integer) = 10,20
        printer-state (enum) = idle
        printer-firmware-string-version (textWithoutLanguage) = 3.010
        printer-uuid (uri) = urn:uuid:SECRET
        printer-uri-supported (1setOf uri) = ipp://SECRET/ipp/print
        printer-location (textWithoutLanguage) = SECRET_ROOM
        printer-info (textWithoutLanguage) = Canon PRO-1000 series
"""
        parsed = rp.parse_ipptool_output(text)
        self.assertEqual(parsed["status_code"], "successful-ok")
        attrs = parsed["attributes"]
        self.assertEqual(attrs["queued-job-count"], 0)
        self.assertIs(attrs["color-supported"], True)
        self.assertEqual(attrs["marker-levels"], [10, 20])
        self.assertEqual(attrs["printer-state"], "idle")
        self.assertEqual(attrs["printer-info"], "Canon PRO-1000 series")
        for key in ("printer-uuid", "printer-uri-supported", "printer-location"):
            self.assertNotIn(key, attrs)

    def test_ipptool_non_success_is_error(self):
        with self.assertRaises(rp.PrinterReadError):
            rp.parse_ipptool_output("status-code = server-error-internal-error")


class JobHistoryTests(unittest.TestCase):
    def _xml(self, total, start, rows):
        row_xml = []
        for index, row in enumerate(rows):
            fields = "".join(f"<{k}>{v}</{k}>" for k, v in row.items())
            row_xml.append(f"<JOB_LOG_{index}>{fields}</JOB_LOG_{index}>")
        return f"""<response><PAGE_JOB>
            {''.join(row_xml)}
            <JOBLOG_TOAL>{total}</JOBLOG_TOAL>
            <JOBLOG_START_NUM>{start}</JOBLOG_START_NUM>
            <JOBLOG_GET_NUM>{len(rows)}</JOBLOG_GET_NUM>
            <RESULT>RW_OK</RESULT></PAGE_JOB></response>"""

    def _row(self, start, status, total_ink, area):
        row = {
            "DOC": "SECRET_DOC",
            "USER": "SECRET_USER",
            "START_TIME": start,
            "END_TIME": start,
            "STATUS": status,
            "MEDIA_TYPE": "Matte",
            "MEDIA_TYPE_VALID": "1",
            "MEDIA_SIZE": "MES0883",
            "MEDIA_FORM": "MES0931",
            "QUALITY": "3",
            "COMP_IMPRESSION": "1",
            "USED_AREA": str(area),
            "TOTAL_INK": total_ink,
        }
        for field in rp.INK_FIELDS:
            row[field] = "000.000"
        return row

    def test_parse_job_page_strips_private_fields(self):
        xml = self._xml(2, 0, [
            self._row("24/11/2026 22:06:27", "OK", "00001.605", 1247),
            self._row("24/11/2026 15:02:49", "CANCEL", "00000.000", 0),
        ])
        parsed = rp.parse_xml_response(xml)
        total, start, jobs = rp.parse_job_page(parsed)
        self.assertEqual((total, start, len(jobs)), (2, 0, 2))
        self.assertNotIn("DOC", jobs[0])
        self.assertNotIn("USER", jobs[0])
        self.assertEqual(jobs[0]["STATUS"], "OK")

        summary = rp.summarize_jobs(jobs)
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["statuses"], {"CANCEL": 1, "OK": 1})
        self.assertEqual(summary["ok_total_ink_ml"], 1.605)
        self.assertEqual(summary["ok_total_cost_pln_gross"], 4.7147)

    def test_default_gross_price_per_ml(self):
        self.assertAlmostEqual(rp.gross_pln_per_ml(235.0, 80.0), 2.9375)
        self.assertAlmostEqual(rp.gross_pln_per_ml(), 2.9375)
        with self.assertRaises(ValueError):
            rp.gross_pln_per_ml(235.0, 0)

    def test_read_job_history_paginates_until_total(self):
        test_case = self

        class FakeClient:
            def __init__(self):
                self.calls = []

            def getter(self, endpoint, extra=None):
                if endpoint != "job_log_data.cgi":
                    raise AssertionError(endpoint)
                start = int(extra["JOB_LOG_NUM"])
                self.calls.append(start)
                rows = []
                if start == 0:
                    rows.append(test_case._row("24/11/2026 22:06:27", "OK", "00001.000", 100))
                elif start == 10:
                    rows.append(test_case._row("23/09/2026 16:23:10", "OK", "00000.500", 50))
                elif start == 20:
                    rows.append(test_case._row("01/07/2026 16:06:26", "CANCEL", "00000.000", 0))
                return rp.parse_xml_response(test_case._xml(3, start, rows))

        client = FakeClient()
        result = rp.read_job_history(client, page_size=10)
        self.assertEqual(client.calls, [0, 10, 20])
        self.assertEqual(len(result["jobs"]), 3)
        self.assertEqual(result["summary"]["ok_total_ink_ml"], 1.5)
        self.assertEqual(result["summary"]["ok_total_cost_pln_gross"], 4.4063)
        self.assertEqual(result["summary"]["statuses"], {"CANCEL": 1, "OK": 2})
        self.assertEqual(result["total_reported"], 3)
        self.assertEqual(result["jobs"][0]["COST_PLN_GROSS"], 2.9375)
        self.assertEqual(result["jobs"][1]["COST_PLN_GROSS"], 1.4688)
        self.assertEqual(result["jobs"][2]["COST_PLN_GROSS"], 0.0)


class A7DataQualityTests(unittest.TestCase):
    def _row(self, start, status, total_ink, area, **extra):
        row = {
            "START_TIME": start,
            "END_TIME": start,
            "STATUS": status,
            "MEDIA_TYPE": "Matte",
            "MEDIA_TYPE_VALID": "1",
            "MEDIA_SIZE": "MES0883",
            "MEDIA_FORM": "MES0931",
            "QUALITY": "3",
            "COMP_IMPRESSION": "1",
            "USED_AREA": str(area),
            "TOTAL_INK": total_ink,
        }
        for field in rp.INK_FIELDS:
            row[field] = "0.000"
        row.update(extra)
        return row

    def _page_xml(self, total, start, rows):
        row_xml = []
        for index, row in enumerate(rows):
            fields = "".join(f"<{k}>{v}</{k}>" for k, v in row.items())
            row_xml.append(f"<JOB_LOG_{index}>{fields}</JOB_LOG_{index}>")
        return f"""<response><PAGE_JOB>
            {''.join(row_xml)}
            <JOBLOG_TOAL>{total}</JOBLOG_TOAL>
            <JOBLOG_START_NUM>{start}</JOBLOG_START_NUM>
            <JOBLOG_GET_NUM>{len(rows)}</JOBLOG_GET_NUM>
            <RESULT>RW_OK</RESULT></PAGE_JOB></response>"""

    def test_unavailable_total_ink_stays_none_and_is_not_zero_cost(self):
        self.assertIsNone(rp._parse_decimal("unavailable"))
        self.assertIsNone(rp._parse_decimal(None))
        self.assertIsNone(rp._parse_decimal("not-a-number"))
        self.assertIsNone(rp._parse_decimal("-1"))
        self.assertEqual(rp._parse_decimal("0.000"), 0.0)
        self.assertEqual(rp._parse_decimal("00001.605"), 1.605)

        unknown = self._row("24/11/2026 22:06:27", "OK", "unavailable", 100, InkMbk=None)
        known = self._row("24/11/2026 22:07:27", "OK", "00001.000", 100, InkMbk="0.500")
        unknown_cost = rp.add_job_cost(unknown, 2.9375)
        known_cost = rp.add_job_cost(known, 2.9375)
        self.assertIsNone(unknown_cost["COST_PLN_GROSS"])
        self.assertEqual(known_cost["COST_PLN_GROSS"], 2.9375)

        summary = rp.summarize_jobs([unknown_cost, known_cost], 2.9375)
        self.assertEqual(summary["ok_total_ink_ml"], 1.0)
        self.assertEqual(summary["ok_total_cost_pln_gross"], 2.9375)
        self.assertEqual(summary["ok_unknown_ink_jobs"], 1)
        self.assertFalse(summary["ok_cost_complete"])
        self.assertEqual(summary["ok_ink_by_field_ml"]["InkMbk"], 0.5)
        self.assertEqual(summary["ok_missing_color_fields"]["InkMbk"], 1)
        month = summary["by_month"]["2026-11"]
        self.assertEqual(month["ok_unknown_ink_jobs"], 1)
        self.assertEqual(month["ok_total_ink_ml"], 1.0)

    def test_incomplete_history_empty_page_is_flagged(self):
        case = self

        class FakeClient:
            def __init__(self):
                self.calls = []

            def getter(self, endpoint, extra=None):
                start = int(extra["JOB_LOG_NUM"])
                self.calls.append(start)
                if start == 0:
                    rows = [case._row("24/11/2026 22:06:27", "OK", "00001.000", 100)]
                else:
                    rows = []
                return rp.parse_xml_response(case._page_xml(3, start, rows))

        client = FakeClient()
        result = rp.read_job_history(client, page_size=10)
        self.assertEqual(client.calls, [0, 10])
        self.assertFalse(result["complete"])
        self.assertEqual(result["stop_reason"], "empty_page")
        self.assertEqual(result["total_reported"], 3)
        self.assertEqual(len(result["jobs"]), 1)
        self.assertEqual(result["missing_count"], 2)
        self.assertTrue(any("Niepełna historia" in warning for warning in result["warnings"]))

    def test_incomplete_history_max_pages_is_flagged(self):
        case = self

        class FakeClient:
            def getter(self, endpoint, extra=None):
                start = int(extra["JOB_LOG_NUM"])
                return rp.parse_xml_response(case._page_xml(3, start, [
                    case._row("24/11/2026 22:06:27", "OK", "00001.000", 100)
                ]))

        result = rp.read_job_history(FakeClient(), page_size=10, max_pages=1)
        self.assertFalse(result["complete"])
        self.assertEqual(result["stop_reason"], "max_pages")
        self.assertEqual(result["missing_count"], 2)

    def test_history_total_change_stops_and_flags(self):
        case = self

        class FakeClient:
            def getter(self, endpoint, extra=None):
                start = int(extra["JOB_LOG_NUM"])
                total = 3 if start == 0 else 4
                return rp.parse_xml_response(case._page_xml(total, start, [
                    case._row("24/11/2026 22:06:27", "OK", "00001.000", 100)
                ]))

        result = rp.read_job_history(FakeClient(), page_size=10)
        self.assertFalse(result["complete"])
        self.assertEqual(result["stop_reason"], "total_changed")
        self.assertEqual(len(result["jobs"]), 1)
        self.assertTrue(any("zmieniła się" in warning for warning in result["warnings"]))

    def test_identical_jobs_are_preserved_and_repeated_page_position_is_deduped(self):
        case = self

        class TwoIdentical:
            def getter(self, endpoint, extra=None):
                row = case._row("24/11/2026 22:06:27", "OK", "00001.000", 100)
                return rp.parse_xml_response(case._page_xml(2, 0, [dict(row), dict(row)]))

        result = rp.read_job_history(TwoIdentical(), page_size=10)
        self.assertTrue(result["complete"])
        self.assertEqual(len(result["jobs"]), 2)

        class RepeatingClient:
            def __init__(self):
                self.calls = []

            def getter(self, endpoint, extra=None):
                self.calls.append(int(extra["JOB_LOG_NUM"]))
                row = case._row("24/11/2026 22:06:27", "OK", "00001.000", 100)
                return rp.parse_xml_response(case._page_xml(3, 0, [row]))

        client = RepeatingClient()
        result = rp.read_job_history(client, page_size=10)
        self.assertEqual(client.calls, [0, 10])
        self.assertFalse(result["complete"])
        self.assertEqual(result["stop_reason"], "no_progress")
        self.assertEqual(len(result["jobs"]), 1)

    def test_job_schema_change_and_allowlist_drop_unexpected_fields(self):
        malformed = {
            "PAGE_JOB": {
                "JOBLOG_TOAL": "1",
                "JOBLOG_START_NUM": "0",
                "JOB_LOG_0": {"SERIAL_NUM": "SECRET_SERIAL"},
            }
        }
        with self.assertRaises(rp.PrinterReadError):
            rp.parse_job_page(malformed)

        good = {
            "PAGE_JOB": {
                "JOBLOG_TOAL": "1",
                "JOBLOG_START_NUM": "0",
                "JOB_LOG_0": self._row(
                    "24/11/2026 22:06:27", "OK", "00001.000", 100,
                    DOC="SECRET_DOC", USER="SECRET_USER", SERIAL_NUM="SECRET_SERIAL", EXTRA="x",
                ),
            }
        }
        total, start, jobs = rp.parse_job_page(good)
        self.assertEqual((total, start, len(jobs)), (1, 0, 1))
        for key in ("DOC", "USER", "SERIAL_NUM", "EXTRA"):
            self.assertNotIn(key, jobs[0])
        self.assertEqual(jobs[0]["STATUS"], "OK")


class A8SecurityTests(unittest.TestCase):
    VALID_PIN = "a" * 64

    def test_remote_ui_client_is_fail_closed_on_tls_config(self):
        with self.assertRaises(rp.PrinterReadError):
            rp.RemoteUIClient("printer.local")
        with self.assertRaises(rp.PrinterReadError):
            rp.RemoteUIClient("printer.local", tls_pin_sha256="not-a-pin")
        with self.assertRaises(rp.PrinterReadError):
            rp.RemoteUIClient("printer.local", tls_ca_file="/nonexistent/ca.pem")
        with self.assertRaises(rp.PrinterReadError):
            rp.RemoteUIClient(
                "printer.local", tls_pin_sha256=self.VALID_PIN, tls_ca_file="/nonexistent/ca.pem"
            )
        client = rp.RemoteUIClient("printer.local", tls_pin_sha256="AA:" * 31 + "AA")
        self.assertIsNotNone(client.opener)

    def test_getter_enforces_readonly_params_and_endpoint_allowlist(self):
        client = rp.RemoteUIClient("printer.local", tls_pin_sha256=self.VALID_PIN)
        client.sbid = "session"
        with self.assertRaises(rp.PrinterReadError):
            client.getter("evil.cgi")
        with self.assertRaises(rp.PrinterReadError):
            client.getter("job_log_data.cgi", {"GETINFO": "1"})
        with self.assertRaises(rp.PrinterReadError):
            client.getter("job_log_data.cgi", {"OTHER": "1"})
        with self.assertRaises(rp.PrinterReadError):
            client.getter("sysinfo_data.cgi", {"JOB_LOG_NUM": "10"})

        captured = []

        def fake_request(path, data=None):
            captured.append((path, dict(data or {})))
            return (
                "<response><PAGE_JOB><JOBLOG_TOAL>0</JOBLOG_TOAL>"
                "<JOBLOG_START_NUM>0</JOBLOG_START_NUM><RESULT>RW_OK</RESULT></PAGE_JOB></response>"
            )

        client._request = fake_request
        client.getter("job_log_data.cgi", {"JOB_LOG_NUM": "10"})
        self.assertEqual(captured[0][0], "job_log_data.cgi")
        self.assertEqual(captured[0][1]["GETINFO"], "0")
        self.assertEqual(captured[0][1]["JOB_LOG_NUM"], "10")
        self.assertEqual(captured[0][1]["SBID"], "session")

    def test_connection_error_is_redacted(self):
        client = rp.RemoteUIClient("printer.local", tls_pin_sha256=self.VALID_PIN)

        class BrokenOpener:
            def open(self, *args, **kwargs):
                raise OSError("failed http://192.0.2.77/rui/ printer.local")

        client.opener = BrokenOpener()
        with self.assertRaises(rp.PrinterReadError) as context:
            client._request("logon_manager.html")
        message = str(context.exception)
        self.assertIn("logon_manager.html", message)
        self.assertNotIn("192.0.2.77", message)
        self.assertNotIn("printer.local", message)
        self.assertEqual(
            rp.redact_error_text("host printer.local ip 192.0.2.77", "printer.local"),
            "host <host> ip <ip>",
        )

    def test_redirects_outside_printer_are_rejected(self):
        handler = rp._SameHostRedirectHandler("printer.local")
        req = urllib.request.Request("https://printer.local/rui/index.html")
        with self.assertRaises(rp.PrinterReadError):
            handler.redirect_request(req, None, 302, "Found", {}, "https://evil.example/")
        with self.assertRaises(rp.PrinterReadError):
            handler.redirect_request(req, None, 302, "Found", {}, "http://printer.local/rui/")
        with self.assertRaises(rp.PrinterReadError):
            handler.redirect_request(req, None, 302, "Found", {}, "https://printer.local:8443/rui/")

    def test_xml_redaction_covers_location_and_latitude(self):
        xml = """<response><PAGE_SYSTEMINFO>
            <ROM_VER>3.010</ROM_VER>
            <LOCATION>SECRET_ROOM</LOCATION>
            <LATITUDE>50.0</LATITUDE>
            <HOSTNAME>SECRET_HOST</HOSTNAME>
        </PAGE_SYSTEMINFO></response>"""
        redacted = rp.redact_remote_ui(rp.parse_xml_response(xml))
        info = redacted["PAGE_SYSTEMINFO"]
        self.assertEqual(info["ROM_VER"], "3.010")
        for key in ("LOCATION", "LATITUDE", "HOSTNAME"):
            self.assertEqual(info[key], rp.REDACTED)


class A9ModesAndFailureTests(unittest.TestCase):
    def _row(self, start, status, total_ink, area):
        row = {
            "START_TIME": start,
            "END_TIME": start,
            "STATUS": status,
            "MEDIA_TYPE": "Matte",
            "USED_AREA": str(area),
            "TOTAL_INK": total_ink,
        }
        for field in rp.INK_FIELDS:
            row[field] = "0.000"
        return row

    def _page_xml(self, total, start, rows):
        row_xml = []
        for index, row in enumerate(rows):
            fields = "".join(f"<{k}>{v}</{k}>" for k, v in row.items())
            row_xml.append(f"<JOB_LOG_{index}>{fields}</JOB_LOG_{index}>")
        return f"""<response><PAGE_JOB>{''.join(row_xml)}
            <JOBLOG_TOAL>{total}</JOBLOG_TOAL>
            <JOBLOG_START_NUM>{start}</JOBLOG_START_NUM>
            <RESULT>RW_OK</RESULT></PAGE_JOB></response>"""

    IPP_SAMPLE = """    Get printer status attributes [PASS]
        RECEIVED: 88 bytes in response
        status-code = successful-ok (successful-ok)
        printer-state (enum) = idle
        printer-firmware-string-version (textWithoutLanguage) = 3.010
        queued-job-count (integer) = 0
"""

    def test_status_mode_uses_local_status_test_file(self):
        completed = mock.Mock(returncode=0, stdout=self.IPP_SAMPLE, stderr="")
        with mock.patch.object(rp.subprocess, "run", return_value=completed) as run:
            parsed = rp.read_ipp("printer.local", timeout=2, status_only=True)
        args = run.call_args[0][0]
        self.assertIn(str(rp.IPPTOOL_STATUS_TEST), args)
        self.assertTrue(rp.IPPTOOL_STATUS_TEST.is_file())
        self.assertEqual(parsed["attributes"]["printer-state"], "idle")

    def test_effective_timeout_raises_after_deadline(self):
        with self.assertRaises(rp.PrinterReadError):
            rp._effective_timeout(8.0, time.monotonic() - 1)

    def test_collect_remote_ui_returns_partial_results_and_logs_out(self):
        case = self

        class FakeClient:
            instances = []

            def __init__(self, host, timeout=8.0, tls_pin_sha256=None, tls_ca_file=None, deadline=None):
                self.logged_out = False
                FakeClient.instances.append(self)

            def login(self):
                pass

            def getter(self, endpoint, extra=None):
                if endpoint == "err_log_data.cgi":
                    raise rp.PrinterReadError("Błąd pojedynczego gettera")
                if endpoint == "job_log_data.cgi":
                    start = int(extra["JOB_LOG_NUM"])
                    return rp.parse_xml_response(case._page_xml(1, start, [
                        case._row("24/11/2026 22:06:27", "OK", "00001.000", 100)
                    ]))
                return rp.parse_xml_response("<response><RESULT>OK</RESULT><VALUE>1</VALUE></response>")

            def logout(self):
                self.logged_out = True

        with mock.patch.object(rp, "RemoteUIClient", FakeClient):
            data = rp.collect_remote_ui(
                "printer.local", tls_pin_sha256="a" * 64, gross_pln_per_ml_value=2.9375
            )
        self.assertIsNone(data["error_history"])
        self.assertIsNotNone(data["status"])
        self.assertTrue(data["job_history"]["complete"])
        self.assertEqual(data["partial_errors"][0]["source"], "error_history")
        self.assertTrue(FakeClient.instances[0].logged_out)

    def test_cli_dry_run_makes_no_network_calls_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            stdout = io.StringIO()
            with mock.patch.object(rp, "read_ipp", side_effect=AssertionError("network")), \
                 mock.patch.object(rp, "collect_remote_ui", side_effect=AssertionError("network")):
                with contextlib.redirect_stdout(stdout):
                    rc = rp.main([
                        "--host", "printer.local", "--out-dir", str(out_dir),
                        "--dry-run", "--mode", "status",
                    ])
            self.assertEqual(rc, 0)
            self.assertFalse(out_dir.exists())
            self.assertIn("Tryb dry-run", stdout.getvalue())

    def test_cli_status_mode_skips_remote_ui_and_writes_report(self):
        fake_ipp = {"status_code": "successful-ok", "attributes": {"printer-state": "idle"}}
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            stdout = io.StringIO()
            with mock.patch.object(rp, "read_ipp", return_value=fake_ipp) as read_ipp, \
                 mock.patch.object(rp, "collect_remote_ui", side_effect=AssertionError("not called")):
                with contextlib.redirect_stdout(stdout):
                    rc = rp.main([
                        "--host", "printer.local", "--out-dir", str(out_dir), "--mode", "status",
                    ])
            self.assertEqual(rc, 0)
            self.assertTrue(read_ipp.call_args.kwargs["status_only"])
            files = list(out_dir.glob("readout-*.json"))
            self.assertEqual(len(files), 1)
            report = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(report["mode"], "status")
            self.assertEqual(report["ipp"]["attributes"]["printer-state"], "idle")
            self.assertIsNone(report["remote_ui"])
            self.assertEqual(list(out_dir.glob("jobs-*.csv")), [])

    def test_cli_partial_failure_writes_sanitized_error(self):
        fake_ipp = {"status_code": "successful-ok", "attributes": {"printer-state": "idle"}}
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            stdout = io.StringIO()
            stderr = io.StringIO()
            with mock.patch.object(rp, "read_ipp", return_value=fake_ipp), \
                 mock.patch.object(rp, "collect_remote_ui", side_effect=rp.PrinterReadError("błąd 192.0.2.5 printer.local")):
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    rc = rp.main(["--host", "printer.local", "--out-dir", str(out_dir)])
            self.assertEqual(rc, 1)
            self.assertNotIn("192.0.2.5", stderr.getvalue())
            self.assertNotIn("printer.local", stderr.getvalue())
            files = list(out_dir.glob("readout-*.json"))
            self.assertEqual(len(files), 1)
            report = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(report["errors"][0]["source"], "remote_ui")


if __name__ == "__main__":
    unittest.main()
