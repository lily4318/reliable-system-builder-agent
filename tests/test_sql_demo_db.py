"""Regression tests for the sqlcmd file protocol. Native engine evidence is in the lesson brief."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import subprocess

from src import sql_demo_db


RECEIPT = b"SQL311 tables=31 populated=27 rows=471 primary_keys=31"


class SqlDemoBootstrapTests(TestCase):
    def test_validated_sources_run_in_one_utf8_file_and_receipt_follows_commit(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            schema = root / "schema.md"
            data = root / "data.md"
            schema_text = "# Structure\n\x60\x60\x60sql=\nCREATE TABLE dbo.Sample (n int);\nGO\n\x60\x60\x60\n"
            data_text = "# Data\n\x60\x60\x60sql=\nINSERT dbo.Sample VALUES (1);\n\x60\x60\x60\n"
            schema.write_bytes(schema_text.replace("\n", "\r\n").encode("utf-8-sig"))
            data.write_bytes(data_text.encode("utf-8"))
            pins = {k: sha256(s.encode()).hexdigest() for k, s in
                    (("schema", schema_text), ("data", data_text))}
            staged = []

            def client(cmd, **kwargs):
                self.assertIn("-b", cmd)
                self.assertNotIn("input", kwargs)
                path = Path(cmd[cmd.index("-i") + 1])
                staged.append(path)
                self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))
                batch = path.read_text(encoding="utf-8-sig")
                tokens = [":ON ERROR EXIT", "DB_NAME()", "BEGIN TRANSACTION", "sp_getapplock",
                          "already contains objects", "CREATE TABLE dbo.Sample", "INSERT dbo.Sample",
                          "DECLARE @actual", "COMMIT TRANSACTION;", "SELECT CONCAT('SQL311"]
                offsets = [batch.index(s) for s in tokens]
                self.assertEqual(offsets, sorted(offsets))
                self.assertNotIn("GO\nGO\n", batch)
                return subprocess.CompletedProcess(cmd, 0, RECEIPT + b"\r\n")

            args = ["init", "--server", "test", "--schema", str(schema), "--data", str(data)]
            with patch.dict(sql_demo_db.SOURCE_DIGESTS, pins), patch("subprocess.run", side_effect=client), redirect_stdout(StringIO()):
                self.assertEqual(sql_demo_db.main(args), 0)
            self.assertEqual(len(staged), 1)
            self.assertFalse(staged[0].exists())

    def test_changed_preview_is_rejected_before_connecting(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "changed.md"
            source.write_text("changed", encoding="utf-8")
            args = ["init", "--server", "test", "--schema", str(source), "--data", str(source)]
            with patch("subprocess.run") as client, redirect_stderr(StringIO()):
                self.assertNotEqual(sql_demo_db.main(args), 0)
                client.assert_not_called()

    def test_verify_needs_both_success_exit_and_exact_server_receipt(self):
        args = ["verify", "--server", "test"]
        for code, result, success in [(0, b"", False), (0, RECEIPT + b"9", False),
                                      (16, RECEIPT, False), (0, RECEIPT + b"\r\n", True)]:
            with self.subTest(code=code, result=result):
                proc = subprocess.CompletedProcess([], code, result)
                with patch("subprocess.run", return_value=proc), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                    self.assertEqual(sql_demo_db.main(args) == 0, success)
