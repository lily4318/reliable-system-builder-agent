"""Read-only keyset paging for a synthetic, fixed appointment-list scope."""
from dataclasses import dataclass
import sqlite3


@dataclass(frozen=True)
class Cursor:
    scope: str
    slot: int
    booking_id: int


def page(db: sqlite3.Connection, scope: str, size: int, after: Cursor | None = None):
    """Return (rows, next cursor); assumes stable rows and a trusted scope.

    The cursor is an internal value, not a signed public token or authorization.
    Schema requires non-null integer slot and booking_id, unique (scope, booking_id).
    """
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("scope required")
    if type(size) is not int or not 1 <= size <= 100:
        raise ValueError("page size outside 1..100")
    sql = "SELECT booking_id, slot FROM bookings WHERE scope = ?"
    params = [scope]
    if after is not None:
        if (not isinstance(after, Cursor) or after.scope != scope
                or type(after.slot) is not int or type(after.booking_id) is not int):
            raise ValueError("invalid cursor for scope")
        sql += " AND (slot > ? OR (slot = ? AND booking_id > ?))"
        params.extend([after.slot, after.slot, after.booking_id])
    rows = db.execute(sql + " ORDER BY slot, booking_id LIMIT ?", (*params, size + 1)).fetchall()
    visible = rows[:size]
    next_cursor = Cursor(scope, visible[-1][1], visible[-1][0]) if len(rows) > size else None
    return visible, next_cursor
