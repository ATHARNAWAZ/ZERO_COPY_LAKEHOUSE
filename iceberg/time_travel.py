#!/usr/bin/env python3
"""
Phase 2: Demonstrate Iceberg time-travel queries.

Reads snapshot IDs from data/snapshot_ids.txt (written by create_tables.py).
Queries the table AS OF each snapshot and prints:
  - Row counts (must differ)
  - Date ranges (must differ)
"""

import logging
from pathlib import Path

import pyarrow.compute as pc

from catalog_config import get_catalog, NAMESPACE

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

TABLE_NAME = "taxi_trips"


def load_snapshot_ids() -> tuple[int, int]:
    ids_file = Path("data/snapshot_ids.txt")
    if not ids_file.exists():
        raise FileNotFoundError(
            "data/snapshot_ids.txt not found — run create_tables.py first"
        )
    lines = ids_file.read_text().strip().splitlines()
    return int(lines[0]), int(lines[1])


def query_snapshot(table, snapshot_id: int) -> dict:
    """Return row count and date range for a given snapshot."""
    scan = table.scan(snapshot_id=snapshot_id)
    arrow_table = scan.to_arrow()

    rows = len(arrow_table)
    pickups = arrow_table.column("pickup_datetime")
    min_date = pc.min(pickups).as_py()
    max_date = pc.max(pickups).as_py()
    return {"rows": rows, "min_date": min_date, "max_date": max_date}


def main() -> None:
    log.info("=== Phase 2: Iceberg Time Travel Demo ===")

    snap1_id, snap2_id = load_snapshot_ids()
    log.info("Loaded snapshot IDs: snap1=%s  snap2=%s", snap1_id, snap2_id)

    catalog = get_catalog()
    table = catalog.load_table(f"{NAMESPACE}.{TABLE_NAME}")

    log.info("Querying Snapshot 1 (Jan–Jun 2023)…")
    s1 = query_snapshot(table, snap1_id)

    log.info("Querying Snapshot 2 (Full year 2023)…")
    s2 = query_snapshot(table, snap2_id)

    print("")
    print("=" * 60)
    print("  ICEBERG TIME TRAVEL RESULTS")
    print("=" * 60)
    print(f"  Snapshot 1  (ID: {snap1_id})")
    print(f"    Rows       : {s1['rows']:,}")
    print(f"    Date range : {s1['min_date']}  →  {s1['max_date']}")
    print("")
    print(f"  Snapshot 2  (ID: {snap2_id})")
    print(f"    Rows       : {s2['rows']:,}")
    print(f"    Date range : {s2['min_date']}  →  {s2['max_date']}")
    print("")
    print(f"  Row difference  : {s2['rows'] - s1['rows']:,} additional rows in Snapshot 2")
    print(f"  Date difference : Snapshot 2 covers {s2['max_date']} vs {s1['max_date']}")
    print("=" * 60)

    # Sanity assertions
    assert s1["rows"] != s2["rows"], "ERROR: Row counts must differ between snapshots!"
    assert s1["max_date"] < s2["max_date"], "ERROR: Date ranges must differ!"
    log.info("✓ Time travel assertions passed")


if __name__ == "__main__":
    main()
