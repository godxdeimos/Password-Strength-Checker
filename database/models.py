import sqlite3
from contextlib import closing

CATEGORIES = ("Weak", "Medium", "Strong")


def initialize(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS counts (strength TEXT PRIMARY KEY CHECK(strength IN ('Weak','Medium','Strong')), count INTEGER NOT NULL CHECK(count >= 0))")
        db.executemany("INSERT OR IGNORE INTO counts VALUES (?, 0)", [(c,) for c in CATEGORIES])


def record(path, strength):
    if strength not in CATEGORIES:
        raise ValueError("Invalid strength")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE counts SET count = count + 1 WHERE strength = ?", (strength,))


def counts(path):
    with closing(sqlite3.connect(path)) as db:
        return dict(db.execute("SELECT strength, count FROM counts"))
