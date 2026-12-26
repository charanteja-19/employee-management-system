"""Create the database, tables and (optionally) sample data.

Usage:
    python init_db.py              # tables + sample data
    python init_db.py --no-sample  # tables only
"""
import argparse
import os
from pathlib import Path

import pymysql

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE = Path(__file__).parent / "database"


def statements(path):
    """Split a .sql file into single statements (ignores -- comments)."""
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if not l.strip().startswith("--")]
    for stmt in "\n".join(lines).split(";"):
        stmt = stmt.strip()
        # The database is created/selected below using DB_NAME from .env
        if stmt and not stmt.upper().startswith(("CREATE DATABASE", "USE ")):
            yield stmt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-sample", action="store_true", help="skip the sample data")
    args = parser.parse_args()

    db_name = os.environ.get("DB_NAME", "employee_db")
    conn = pymysql.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        charset="utf8mb4",
    )
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cur.execute(f"USE `{db_name}`")
        files = ["schema.sql"] + ([] if args.no_sample else ["sample_data.sql"])
        for name in files:
            for stmt in statements(BASE / name):
                cur.execute(stmt)
            print(f"Ran {name}")
    conn.commit()
    conn.close()
    print(f"Database '{db_name}' is ready. Start the app with:  python app.py")


if __name__ == "__main__":
    main()
