import random
import sqlite3
import unittest

from src.sql_booking_asof import SQL, report


class BookingAsOfTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE bookings(scope TEXT NOT NULL, booking_id INTEGER NOT NULL,
                created_at INTEGER NOT NULL, PRIMARY KEY(scope, booking_id));
            CREATE TABLE booking_events(scope TEXT NOT NULL, booking_id INTEGER NOT NULL,
                event_id INTEGER NOT NULL, event_at INTEGER NOT NULL, status TEXT NOT NULL,
                PRIMARY KEY(scope, booking_id, event_id),
                FOREIGN KEY(scope, booking_id) REFERENCES bookings(scope, booking_id));
        """)

    def load(self, bookings, events):
        self.db.executemany("INSERT INTO bookings VALUES (?, ?, ?)", bookings)
        self.db.executemany("INSERT INTO booking_events VALUES (?, ?, ?, ?, ?)", events)

    def test_fixed_boundary_and_scope(self):
        self.load([('A', 1, 0), ('A', 2, 0), ('A', 3, 10), ('A', 4, 0), ('B', 1, 0)],
                  [('A', 1, 9, 2, 'pending'), ('A', 1, 2, 5, 'confirmed'),
                   ('A', 1, 3, 5, 'cancelled'), ('A', 1, 4, 6, 'confirmed'),
                   ('A', 4, 1, 6, 'pending'), ('B', 1, 3, 5, 'foreign')])
        expected = [(1, 3, 5, 'cancelled'), (2, None, None, None), (4, None, None, None)]
        self.assertEqual(report(self.db, 'A', 5), expected)
        self.assertEqual(report(self.db, 'A', 6)[0], (1, 4, 6, 'confirmed'))
        self.assertEqual(report(self.db, 'B', 5), [(1, 3, 5, 'foreign')])
        self.assertEqual(report(self.db, 'missing', 5), [])
        # Demonstrate that moving the cutoff after ranking loses valid history.
        late_cutoff = SQL.replace(' AND event_at <= :cutoff', '').replace(
            'AND r.rn = 1', 'AND r.rn = 1 AND r.event_at <= :cutoff')
        self.assertNotEqual(self.db.execute(late_cutoff, {'scope': 'A', 'cutoff': 5}).fetchall(), expected)
        # A WHERE predicate on the nullable right row drops the zero-event cohort.
        inner = SQL.replace('AND r.rn = 1', '').replace('WHERE b.scope', 'WHERE r.rn = 1 AND b.scope')
        self.assertNotEqual(self.db.execute(inner, {'scope': 'A', 'cutoff': 5}).fetchall(), expected)

    def test_parameter_and_read_only(self):
        scope = "A' OR 1=1 --"
        self.load([(scope, 1, 0), ('A', 1, 0)], [(scope, 1, 1, 0, 'pending')])
        before = list(self.db.iterdump())
        self.assertEqual(report(self.db, scope, 0), [(1, 1, 0, 'pending')])
        for bad in (True, -1, 2**63, 1.5, '0', None):
            with self.assertRaises(ValueError):
                report(self.db, scope, bad)
        for bad in ('', ' ', None, 1):
            with self.assertRaises(ValueError):
                report(self.db, bad, 0)
        self.assertEqual(list(self.db.iterdump()), before)

    def test_seeded_oracle(self):
        rng = random.Random(517)
        bookings, events = [], []
        for scope in ('A', 'B', 'C'):
            for bid in range(1, 21):
                created = rng.randrange(6)
                bookings.append((scope, bid, created))
                for eid in range(1, rng.randrange(1, 9)):
                    events.append((scope, bid, eid, created + rng.randrange(8), rng.choice(('pending', 'cancelled', 'confirmed'))))
        rng.shuffle(events)
        self.load(bookings, events)
        for scope in ('A', 'B', 'C'):
            for cutoff in range(14):
                expected = []
                for s, bid, created in bookings:
                    if s != scope or created > cutoff:
                        continue
                    candidates = [e for e in events if e[:2] == (s, bid) and e[3] <= cutoff]
                    winner = max(candidates, key=lambda e: (e[3], e[2]), default=None)
                    expected.append((bid, *winner[2:]) if winner else (bid, None, None, None))
                self.assertEqual(report(self.db, scope, cutoff), sorted(expected))
