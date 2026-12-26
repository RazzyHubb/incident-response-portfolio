"""Load the unmodified CSV rows and run a candidate's own SQLite SELECT."""
import argparse
import csv
from pathlib import Path
import sqlite3
import sys

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("query", nargs="?", type=Path)
parser.add_argument("--seconds", type=int, choices=[60, 120], default=60)
args = parser.parse_args()
db = sqlite3.connect(":memory:")
try:
    for table in ("events", "catalog", "changes"):
        with (base / "evidence" / (table + ".csv")).open(newline="") as f:
            records = csv.reader(f)
            columns = next(records)
            if not all(c.isidentifier() and c.isascii() for c in columns):
                raise ValueError("Invalid header")
            db.execute("CREATE TABLE "+table+" ("+", ".join(c+" TEXT" for c in columns)+")")
            db.executemany("INSERT INTO "+table+" VALUES ("+",".join("?" for c in columns)+")", records)
            if not args.query:
                print(table, db.execute("SELECT count(*) FROM "+table).fetchone()[0], ", ".join(columns))
    db.commit()
    db.execute("PRAGMA query_only=ON")
    if args.query:
        q = args.query.read_text(encoding="utf-8")
        cur = db.execute(q, {"window_seconds":args.seconds})
        if not cur.description:
            raise ValueError("Provide one SELECT statement")
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(c[0] for c in cur.description)
        out.writerows(cur)
    else:
        print("SQLite",sqlite3.sqlite_version,"| input loaded successfully")
except (ValueError, OSError, sqlite3.Error) as exc:
    sys.exit(str(exc))
finally:
    db.close()
