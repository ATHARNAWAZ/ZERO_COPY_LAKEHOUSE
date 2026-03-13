#!/usr/bin/env python3
"""
Phase 4: Attach MotherDuck cloud DuckDB.
Verifies connectivity and lists available cloud databases.
"""

import os
import sys
import logging

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def main() -> None:
    token = os.getenv("MOTHERDUCK_TOKEN", "")
    if not token:
        log.warning(
            "MOTHERDUCK_TOKEN not set. "
            "Set it in .env to enable cloud sync. "
            "Running in offline mode."
        )
        print("MotherDuck attachment skipped — no token provided.")
        print("To enable: set MOTHERDUCK_TOKEN in your .env file")
        print("Get a token at: https://app.motherduck.com/settings/tokens")
        return

    try:
        import duckdb

        conn = duckdb.connect()
        conn.execute("INSTALL motherduck; LOAD motherduck;")
        conn.execute(f"SET motherduck_token='{token}';")
        conn.execute("ATTACH 'md:zero_copy_lakehouse' AS cloud;")

        databases = conn.execute("SHOW DATABASES").fetchall()
        log.info("Connected to MotherDuck successfully")
        log.info("Available databases: %s", [d[0] for d in databases])
        print("")
        print("=" * 50)
        print("  MotherDuck Connection: SUCCESS")
        print("=" * 50)
        for db in databases:
            print(f"  Database: {db[0]}")
        print("=" * 50)
        conn.close()

    except Exception as exc:
        log.error("MotherDuck connection failed: %s", exc)
        log.info("Continuing in local-only mode")
        print(f"MotherDuck unavailable ({exc}). Local DuckDB will be used.")


if __name__ == "__main__":
    main()
