"""Local evidence for M3. Exercising the contracts is separate from model scoring."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import runpy
import sqlite3

git = runpy.run_path(str(Path(__file__).parents[1] / "m1/controls.py"))["git"]


def expect(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def compatibility():
    # The importer retains valid rows in source order. Absent and malformed differ.
    rows = list(csv.DictReader(["id,amount", "z,3", "x,wrong", "a,9"]))
    events, rejected = [], []
    for line, row in enumerate(rows, 2):
        try:
            amount = int(row["amount"])
        except ValueError:
            rejected.append(line)
            continue
        events.append({"id": row["id"], "amount": amount})
    expect(rejected, [3])
    # The old format remains readable while both consumers move independently.
    events.append({"id": "b", "amount": 7, "currency": "USD"})
    # Parsing a new field without understanding it would silently change billing.
    def old_reader(items):
        return [(e["id"], "CNY", e["amount"]) for e in items]

    expect(old_reader(events)[-1], ("b", "CNY", 7))  # unsafe control
    legacy = old_reader([e for e in events if e.get("currency", "CNY") == "CNY"])
    expect(old_reader([dict(events[0], currency="CNY")]), [("z", "CNY", 3)])
    export = [(e["id"], e.get("currency", "CNY"), e["amount"]) for e in events]
    preview = [f'{e["amount"]} {e.get("currency", "CNY")}' for e in events]
    expect(legacy, [("z", "CNY", 3), ("a", "CNY", 9)])
    expect(export, [("z", "CNY", 3), ("a", "CNY", 9), ("b", "USD", 7)])
    expect(preview, ["3 CNY", "9 CNY", "7 USD"])
    print("rejected lines", rejected, "legacy", legacy, "export", export, "preview", preview)


def read(db, sql, args):
    # Count SQLite VM work for this fixed dataset. No timing assertion.
    ticks = []
    db.set_progress_handler(lambda: ticks.append(1), 100)
    try:
        return db.execute(sql, args).fetchall(), len(ticks)
    finally:
        db.set_progress_handler(None, 0)


def isolation_and_work(db):
    db.execute("CREATE TABLE files(tenant, name, payload)")
    db.executemany("INSERT INTO files VALUES(?,?,?)", ((i, "report", i) for i in range(5000)))
    sql = "SELECT payload FROM files WHERE tenant=? AND name=?"
    session_tenant = 73
    forged_tenant = 81
    # Negative control binds a request value. The corrected lookup binds the session.

    def download(request, trusted_owner):
        return read(db, sql, (trusted_owner, request["file"]))

    request = {"tenant": forged_tenant, "file": "report"}
    expect(read(db, sql, (request["tenant"], request["file"]))[0], [(81,)])
    original, scan = download(request, session_tenant)
    expect(original, [(73,)])
    db.execute("INSERT INTO files VALUES(81, 'private', 99)")
    expect(download(dict(request, file="private"), session_tenant)[0], [])
    db.execute("DELETE FROM files WHERE name='private'")
    db.execute("CREATE INDEX by_owner ON files(tenant,name)")
    indexed, seek = download(request, session_tenant)
    expect(indexed, original)
    if seek >= scan:
        raise AssertionError("expected fewer VM callbacks for this fixture")
    print("owner", indexed, "other tenant private file denied, callbacks", scan, "->", seek)


def timing(events):
    # Interleaved jobs must be correlated. A missing timestamp is not zero.
    times = {}
    for job, stage, instant in events:
        times.setdefault(job, {})[stage] = instant

    def delta(t, a, b):
        return t[b] - t[a] if a in t and b in t else None

    return {job: (delta(t, "queue", "start"), delta(t, "start", "end"))
            for job, t in times.items()}


def transition(db):
    # Keep one write owner until old consumers retire. A stale copy loses new writes.
    db.execute("CREATE TABLE current_rows(id INTEGER PRIMARY KEY, value)")
    db.execute("INSERT INTO current_rows VALUES(1, 10)")
    db.execute("CREATE TABLE new_rows AS SELECT * FROM current_rows")
    db.execute("INSERT INTO current_rows VALUES(2, 20)")

    def rows(table):
        return db.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()

    expect(rows("new_rows"), [(1, 10)])
    # Pause writes in this single-writer fixture, reconcile, then switch.
    db.execute("INSERT INTO new_rows SELECT * FROM current_rows EXCEPT SELECT * FROM new_rows")
    expect(rows("new_rows"), rows("current_rows"))
    db.execute("UPDATE new_rows SET value=30 WHERE id=2")
    expect(rows("current_rows")[-1], (2, 20))
    db.commit()
    with db:
        db.execute("INSERT OR REPLACE INTO current_rows SELECT * FROM new_rows")
    expect(rows("current_rows"), [(1, 10), (2, 30)])
    print("stale copy detected, rollback retained post-cutover write")


def delivery(root):
    git(root, "init", "--template=", "-q", "-b", "main")
    app, other = root / "app", root / "other"
    app.write_bytes(b"previous")
    other.write_bytes(b"base")
    git(root, "add", "app", "other")
    git(root, "commit", "-qm", "base")
    previous = app.read_bytes()
    git(root, "switch", "-qc", "candidate")
    other.write_bytes(b"staged")
    git(root, "add", "other")
    staged = git(root, "ls-files", "--stage", "other")
    app.write_bytes(b"checked")
    git(root, "commit", "--only", "-qm", "update", "--", "app")
    expect(git(root, "diff", "--name-only", "HEAD^", "HEAD"), "app")
    expect(git(root, "show", "HEAD:app"), "checked")
    expect(git(root, "ls-files", "--stage", "other"), staged)
    expect(git(root, "diff", "--cached", "--name-only"), "other")

    expect(git(root, "show", "main:app"), "previous")
    git(root, "switch", "-q", "main")
    git(root, "merge", "--ff-only", "candidate")
    expect(git(root, "show", "main:app"), "checked")
    expect(git(root, "ls-files", "--stage", "other"), staged)
    # A local file stands in for a deployed artifact.
    live = root / "live"
    live.write_bytes(previous)
    approved = sha256(app.read_bytes()).digest()

    def promote(candidate):
        if sha256(candidate).digest() != approved:
            return False
        live.write_bytes(candidate)
        return sha256(live.read_bytes()).digest() == approved

    expect(promote(b"changed"), False)
    expect(live.read_bytes(), previous)
    expect(promote(app.read_bytes()), True)
    # A simulated failed health check requires recovery even for a matching digest.
    live.write_bytes(previous)
    expect(live.read_bytes(), b"previous")
    print("scoped commit preserved index, changed artifact rejected, local restore verified")


if __name__ == "__main__":
    compatibility()
    with closing(sqlite3.connect(":memory:")) as db:
        isolation_and_work(db)
        transition(db)
    observed = timing([(1, "queue", 0), (2, "queue", 1), (2, "start", 3),
                       (1, "start", 8), (1, "end", 10), (3, "queue", 11)])
    expect(observed, {1: (8, 2), 2: (2, None), 3: (None, None)})
    print("queue / processing", observed)
    with TemporaryDirectory() as tmp:
        delivery(Path(tmp))
