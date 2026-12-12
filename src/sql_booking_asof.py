"""Read-only synthetic booking history report; not an authorization layer."""
import sqlite3


SQL = """
WITH ranked AS (
    SELECT scope, booking_id, event_id, event_at, status,
           ROW_NUMBER() OVER (
               PARTITION BY scope, booking_id
               ORDER BY event_at DESC, event_id DESC
           ) AS rn
    FROM booking_events
    WHERE scope = :scope AND event_at <= :cutoff
)
SELECT b.booking_id, r.event_id, r.event_at, r.status
FROM bookings AS b
LEFT JOIN ranked AS r
    ON r.scope = b.scope AND r.booking_id = b.booking_id AND r.rn = 1
WHERE b.scope = :scope AND b.created_at <= :cutoff
ORDER BY b.booking_id
"""


def report(db: sqlite3.Connection, scope: str, cutoff: int):
    """One row per eligible booking, NULL event fields if no eligible event.

    Trusted fixed schema: unique (scope, booking_id), unique event ID within
    booking, non-null integer times and IDs, non-null status, event time >=
    creation time. A greater event ID wins equal event times by lab contract.
    Cutoff is inclusive, in the same integer time unit as both tables.
    Assumes immutable history; no guarantee against later backdated writes.
    """
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("scope required")
    if type(cutoff) is not int or not 0 <= cutoff <= 2**63 - 1:
        raise ValueError("invalid cutoff")
    return db.execute(SQL, {"scope": scope, "cutoff": cutoff}).fetchall()
