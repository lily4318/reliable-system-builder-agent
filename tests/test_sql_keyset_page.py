import sqlite3
import unittest

from src.sql_keyset_page import Cursor, page


class KeysetPageTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('CREATE TABLE bookings(scope TEXT NOT NULL, booking_id INTEGER NOT NULL, slot INTEGER NOT NULL, PRIMARY KEY(scope, booking_id))')
        self.db.execute('CREATE INDEX booking_page ON bookings(scope, slot, booking_id)')
        self.db.executemany('INSERT INTO bookings VALUES(?,?,?)', [
            ('A', 3, 10), ('A', 1, 10), ('A', 2, 10), ('A', 4, 20), ('A', 5, 30),
            ('B', 1, 10), ('B', 6, 5), ("A' OR 1=1 --", 9, 0)])

    def test_ties_and_all_page_sizes_match_oracle(self):
        expected = [(1, 10), (2, 10), (3, 10), (4, 20), (5, 30)]
        for size in (1, 2, 3, 5, 100):
            with self.subTest(size=size):
                result, cursor = [], None
                for _ in range(len(expected) + 1):
                    rows, cursor = page(self.db, 'A', size, cursor)
                    self.assertLessEqual(len(rows), size)
                    result.extend(rows)
                    if cursor is None:
                        break
                self.assertIsNone(cursor)
                self.assertEqual(result, expected)

    def test_scope_and_parameterization(self):
        self.assertEqual(page(self.db, 'B', 100), ([(6, 5), (1, 10)], None))
        self.assertEqual(page(self.db, "A' OR 1=1 --", 100), ([(9, 0)], None))
        with self.assertRaises(ValueError):
            page(self.db, 'B', 2, Cursor('A', 10, 2))

    def test_empty_and_exact_boundary(self):
        self.assertEqual(page(self.db, 'C', 1), ([], None))
        self.assertEqual(page(self.db, 'A', 2, Cursor('A', 30, 5)), ([], None))
        self.assertEqual(page(self.db, 'A', 2, Cursor('A', 10, 3)), ([(4, 20), (5, 30)], None))

    def test_invalid_input_and_no_mutation(self):
        before = self.db.execute('SELECT * FROM bookings ORDER BY scope, booking_id').fetchall()
        for size in (0, -1, 101, True, 1.5, '2'):
            with self.subTest(size=size), self.assertRaises(ValueError):
                page(self.db, 'A', size)
        for bad in (Cursor('A', True, 1), Cursor('A', 10, '1'), object()):
            with self.subTest(cursor=bad), self.assertRaises(ValueError):
                page(self.db, 'A', 2, bad)
        with self.assertRaises(ValueError):
            page(self.db, '', 2)
        self.assertEqual(self.db.execute('SELECT * FROM bookings ORDER BY scope, booking_id').fetchall(), before)
