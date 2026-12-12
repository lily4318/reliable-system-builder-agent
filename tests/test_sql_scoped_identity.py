import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.sql_scoped_identity import SCHEMA, enable_foreign_keys


class ScopedIdentityTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        enable_foreign_keys(self.db)
        for statement in SCHEMA:
            self.db.execute(statement)
        self.db.executemany("INSERT INTO participants VALUES (?, ?)",
                            [("A", "001"), ("A", "1"), ("B", "001")])
        self.db.commit()

    def test_exact_composite_keys_and_repeat_visits(self):
        self.db.executemany("INSERT INTO visits VALUES (?, ?, ?)",
                            [("A", "001", 1), ("A", "001", 2), ("B", "001", 1)])
        self.assertEqual(self.db.execute("SELECT * FROM participants ORDER BY 1, 2").fetchall(),
                         [("A", "001"), ("A", "1"), ("B", "001")])
        self.assertEqual(self.db.execute("SELECT * FROM visits ORDER BY 1, 2, 3").fetchall(),
                         [("A", "001", 1), ("A", "001", 2), ("B", "001", 1)])
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO visits VALUES (?, ?, ?)", ("A", "001", 1))

    def test_bad_identity_and_visit_types_leave_all_rows_unchanged(self):
        before = list(self.db.iterdump())
        for row in [("A", "001"), ("A", None), (None, "x"), ("A", 1), ("A", b"001"), ("A", " ")]:
            with self.subTest(row=row), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("INSERT INTO participants VALUES (?, ?)", row)
        for row in [("C", "001", 1), ("A", "missing", 1), ("A", None, 1),
                    ("A", "001", "1"), ("A", "001", 0), ("A", "001", 1.5)]:
            with self.subTest(row=row), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("INSERT INTO visits VALUES (?, ?, ?)", row)
        self.assertEqual(list(self.db.iterdump()), before)

    def test_delete_and_late_failure_rollback(self):
        with self.db:
            self.db.execute("INSERT INTO visits VALUES ('A', '001', 1)")
        before = list(self.db.iterdump())
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute("DELETE FROM participants WHERE study_id='A' AND participant_code='001'")
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute("INSERT INTO participants VALUES ('A', 'new')")
            self.db.execute("INSERT INTO visits VALUES ('B', 'new', 1)")
        self.assertEqual(list(self.db.iterdump()), before)

    def test_connection_configuration_and_ordinary_schema_counterexamples(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.sqlite"
            with sqlite3.connect(path) as writer:
                enable_foreign_keys(writer)
                for statement in SCHEMA:
                    writer.execute(statement)
            writer.close()
            reader = sqlite3.connect(path)
            self.addCleanup(reader.close)
            reader.execute("PRAGMA foreign_keys=OFF")
            reader.execute("BEGIN")
            with self.assertRaises(RuntimeError):
                enable_foreign_keys(reader)
            reader.rollback()
            enable_foreign_keys(reader)
            with self.assertRaises(sqlite3.IntegrityError):
                reader.execute("INSERT INTO visits VALUES ('A', '001', 1)")
            self.assertEqual(reader.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.db.execute("CREATE TABLE weak (scope TEXT, code TEXT, PRIMARY KEY(scope, code))")
        self.db.execute("INSERT INTO weak VALUES ('A', NULL)")
        self.db.execute("INSERT INTO weak VALUES ('A', NULL)")
        self.db.execute("INSERT INTO weak VALUES ('B', 1)")
        self.assertEqual(self.db.execute("SELECT code FROM weak WHERE scope='B'").fetchone(), ("1",))
        self.assertEqual(self.db.execute("SELECT count(*) FROM weak WHERE scope='A'").fetchone(), (2,))

    def test_reopened_database_preserves_report_scope_and_zero_visits(self):
        # A later reporting process consumes an already persisted study database.
        import json
        import subprocess
        import sys

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.sqlite"
            writer = sqlite3.connect(path)
            try:
                enable_foreign_keys(writer)
                for statement in SCHEMA:
                    writer.execute(statement)
                with writer:
                    writer.executemany("INSERT INTO participants VALUES (?, ?)",
                                       [("A", "001"), ("A", "1"), ("B", "001")])
                    writer.executemany("INSERT INTO visits VALUES (?, ?, ?)",
                                       [("A", "001", 1), ("A", "001", 2), ("B", "001", 1)])
            finally:
                writer.close()
            before = path.read_bytes()
            worker = '''
import json, sqlite3, sys
from pathlib import Path
from src.sql_scoped_identity import enable_foreign_keys
with sqlite3.connect(Path(sys.argv[1]).resolve().as_uri() + "?mode=ro", uri=True) as db:
    enable_foreign_keys(db)
    query = """SELECT p.participant_code, COUNT(v.visit_no)
               FROM participants p LEFT JOIN visits v
                 ON p.participant_code = v.participant_code {scope}
               WHERE p.study_id = ?
               GROUP BY p.study_id, p.participant_code ORDER BY p.participant_code"""
    print(json.dumps({"correct": db.execute(query.format(scope="AND p.study_id = v.study_id"), ("A",)).fetchall(),
                      "wrong": db.execute(query.format(scope=""), ("A",)).fetchall(),
                      "foreign_key_errors": db.execute("PRAGMA foreign_key_check").fetchall()}))
'''
            result = subprocess.run([sys.executable, "-c", worker, str(path)],
                                    capture_output=True, text=True, check=True, timeout=10)
            report = json.loads(result.stdout)
            self.assertEqual(report["correct"], [["001", 2], ["1", 0]])
            self.assertEqual(report["wrong"], [["001", 3], ["1", 0]])
            self.assertEqual(report["foreign_key_errors"], [])
            self.assertEqual(path.read_bytes(), before)
