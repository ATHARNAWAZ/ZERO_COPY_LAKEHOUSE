#!/usr/bin/env python3
"""
Phase 4: Sync dbt mart tables from local DuckDB to MotherDuck cloud.

Usage:
  python sync_marts.py            # run full sync
  python sync_marts.py --dry-run  # preview without writing
"""

import os
import sys
import time
import argparse
import logging
from pathlib import Path

log = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

MART_TABLES = [
    "marts.fct_trips",
    "marts.fct_revenue_by_zone",
    "marts.dim_zones",
    "intermediate.int_revenue_daily",
]

LOCAL_DB = Path(os.getenv("DUCKDB_PATH", "data/warehouse.duckdb"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sync dbt marts to MotherDuck")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be synced without writing to MotherDuck",
    )
    return parser.parse_args()


def get_local_row_count(conn, schema: str, table: str) -> int:
    try:
        result = conn.execute(f"SELECT COUNT(*) FROM {schema}.{table}").fetchone()
        return result[0] if result else 0
    except Exception:
        return -1


def sync_to_motherduck(args: argparse.Namespace) -> None:
    token = os.getenv("MOTHERDUCK_TOKEN", "")

    if not LOCAL_DB.exists():
        log.error(
            "Local warehouse not found: %s — run dbt run first", LOCAL_DB
        )
        sys.exit(1)

    import duckdb

    local_conn = duckdb.connect(str(LOCAL_DB), read_only=True)

    print("")
    print("=" * 65)
    print(f"  {'DRY RUN — ' if args.dry_run else ''}Mart Sync to MotherDuck")
    print("=" * 65)
    print(f"  Source   : {LOCAL_DB}")
    print(f"  Target   : md:zero_copy_lakehouse")
    print(f"  Mode     : {'DRY RUN (no writes)' if args.dry_run else 'LIVE SYNC'}")
    print("-" * 65)

    rows_summary: list[dict] = []

    for full_table in MART_TABLES:
        schema, table = full_table.split(".")
        rows = get_local_row_count(local_conn, schema, table)
        rows_summary.append({"table": full_table, "rows": rows})

        if args.dry_run:
            print(f"  [DRY RUN] Would sync  {full_table:<35}  {rows:>12,} rows")
        else:
            print(f"  Queuing   {full_table:<35}  {rows:>12,} rows")

    local_conn.close()

    if args.dry_run:
        print("-" * 65)
        print("  Dry run complete — no data was written to MotherDuck")
        print("=" * 65)
        return

    if not token:
        log.warning("MOTHERDUCK_TOKEN not set — skipping live sync")
        print("-" * 65)
        print("  Set MOTHERDUCK_TOKEN in .env to enable live cloud sync")
        print("=" * 65)
        return

    # Live sync
    import duckdb as duckdb_md

    md_conn = duckdb_md.connect()
    md_conn.execute("INSTALL motherduck; LOAD motherduck;")
    md_conn.execute(f"SET motherduck_token='{token}';")
    md_conn.execute("ATTACH 'md:zero_copy_lakehouse' AS cloud;")
    md_conn.execute(f"ATTACH '{LOCAL_DB}' AS local_db (READ_ONLY);")

    total_rows_synced = 0
    start_total = time.time()

    for item in rows_summary:
        schema, table = item["table"].split(".")
        t0 = time.time()
        try:
            md_conn.execute(f"""
                CREATE OR REPLACE TABLE cloud.{schema}_{table} AS
                SELECT * FROM local_db.{schema}.{table}
            """)
            elapsed = (time.time() - t0) * 1000
            total_rows_synced += item["rows"]
            print(f"  ✓  {item['table']:<35}  {item['rows']:>12,} rows  {elapsed:.0f} ms")
        except Exception as exc:
            print(f"  ✗  {item['table']:<35}  ERROR: {exc}")

    md_conn.close()
    total_elapsed = (time.time() - start_total)

    print("-" * 65)
    print(f"  Total rows synced : {total_rows_synced:,}")
    print(f"  Total time        : {total_elapsed:.1f} s")
    print("=" * 65)


def main() -> None:
    args = parse_args()
    sync_to_motherduck(args)


if __name__ == "__main__":
    main()
