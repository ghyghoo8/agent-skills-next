"""Counterexample for scope and design choices. Uses only disposable SQLite databases."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


def replay(db, mode, rows):
    with closing(sqlite3.connect(db)) as conn, conn:
        sql = 'INSERT INTO ledger VALUES (?,?)'
        if mode == 'unique':
            sql += ' ON CONFLICT(event) DO NOTHING'
        seen = set()
        for event, amount in rows:
            if mode == 'memory' and event in seen:
                continue
            seen.add(event)
            conn.execute(sql, (event, amount))


def observe(folder, mode):
    db = folder / f"{mode}.db"
    key = 'PRIMARY KEY' if mode == 'unique' else ''
    with closing(sqlite3.connect(db)) as conn:
        conn.execute(f"CREATE TABLE ledger(event TEXT NOT NULL {key}, amount INTEGER NOT NULL)")
    results = []
    for batch in [[('a', 3), ('a', 3), ('b', 3)], [('a', 3), ('c', 5)]]:
        replay(db, mode, batch)
        with closing(sqlite3.connect(db)) as conn:
            results.append(conn.execute("SELECT count(*), sum(amount) FROM ledger").fetchone())
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        for mode, expected in [('append', [(3, 9), (5, 17)]),
                               ('memory', [(2, 6), (4, 14)]),
                               ('unique', [(2, 6), (3, 11)])]:
            actual = observe(Path(tmp), mode)
            print(mode, actual)
            if actual != expected:
                raise SystemExit('unexpected observation')
