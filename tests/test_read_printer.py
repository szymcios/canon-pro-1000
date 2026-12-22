import sys
import unittest
from pathlib import Path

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

    def test_parse_ipptool_output_converts_values_and_redacts(self):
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
"""
        parsed = rp.parse_ipptool_output(text)
        self.assertEqual(parsed["status_code"], "successful-ok")
        attrs = parsed["attributes"]
        self.assertEqual(attrs["queued-job-count"], 0)
        self.assertIs(attrs["color-supported"], True)
        self.assertEqual(attrs["marker-levels"], [10, 20])
        self.assertEqual(attrs["printer-state"], "idle")
        self.assertEqual(attrs["printer-uuid"], rp.REDACTED)
        self.assertEqual(attrs["printer-uri-supported"], rp.REDACTED)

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


if __name__ == "__main__":
    unittest.main()
