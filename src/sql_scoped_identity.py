"""Synthetic SQLite study-scoped identity contract, not authorization."""
import sqlite3

SCHEMA = (
    """CREATE TABLE participants (
        study_id ANY NOT NULL CHECK(typeof(study_id) = 'text' AND length(trim(study_id)) > 0),
        participant_code ANY NOT NULL CHECK(typeof(participant_code) = 'text' AND length(trim(participant_code)) > 0),
        PRIMARY KEY (study_id, participant_code)
    ) STRICT""",
    """CREATE TABLE visits (
        study_id ANY NOT NULL CHECK(typeof(study_id) = 'text'),
        participant_code ANY NOT NULL CHECK(typeof(participant_code) = 'text'),
        visit_no ANY NOT NULL CHECK(typeof(visit_no) = 'integer' AND visit_no > 0),
        PRIMARY KEY (study_id, participant_code, visit_no),
        FOREIGN KEY (study_id, participant_code)
            REFERENCES participants(study_id, participant_code) ON DELETE RESTRICT
    ) STRICT""",
)


def enable_foreign_keys(db: sqlite3.Connection) -> None:
    """Call on every connection before any transaction; fail closed."""
    if db.in_transaction:
        raise RuntimeError("configure foreign keys before transaction")
    db.execute("PRAGMA foreign_keys = ON")
    if db.execute("PRAGMA foreign_keys").fetchone() != (1,):
        raise RuntimeError("foreign key enforcement unavailable")
