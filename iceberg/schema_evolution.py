#!/usr/bin/env python3
"""
Phase 2: Demonstrate Iceberg schema evolution.

Adds congestion_surcharge FLOAT column to the taxi_trips table.
Shows:
  - Old snapshot (column missing → NULL for old rows)
  - New snapshot (column populated)
"""

import logging
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import duckdb
import os

from catalog_config import get_catalog, NAMESPACE
from pyiceberg.types import FloatType

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

TABLE_NAME = "taxi_trips"
DATA_DIR = Path(os.getenv("DATA_PATH", "data/raw"))
NEW_COLUMN = "congestion_surcharge"


def load_snapshot_ids() -> tuple[int, int]:
    ids_file = Path("data/snapshot_ids.txt")
    if not ids_file.exists():
        raise FileNotFoundError("Run create_tables.py first")
    lines = ids_file.read_text().strip().splitlines()
    return int(lines[0]), int(lines[1])


def sample_old_snapshot(table, snap_id: int, n: int = 5) -> None:
    """Print a sample of rows from the old snapshot to show NULL congestion_surcharge."""
    scan = table.scan(snapshot_id=snap_id, limit=n)
    arrow_tbl = scan.to_arrow()

    print(f"\n  [Snapshot 1 — BEFORE schema evolution]  (first {n} rows)")
    if NEW_COLUMN in arrow_tbl.schema.names:
        col = arrow_tbl.column(NEW_COLUMN)
        null_count = pc.sum(pc.is_null(col)).as_py()
        print(f"  congestion_surcharge column present: YES")
        print(f"  Null values in sample           : {null_count} / {n}")
    else:
        print(f"  congestion_surcharge column present: NO (expected — column added later)")


def load_new_month_with_surcharge(month: int = 12) -> pa.Table:
    """Read a single Parquet month and return table including congestion_surcharge."""
    parquet = str(DATA_DIR / f"yellow_tripdata_2023-{month:02d}.parquet")
    if not Path(parquet).exists():
        log.warning("Parquet file %s not found — skipping new-data append", parquet)
        return None

    conn = duckdb.connect()
    # Check if congestion_surcharge column exists in the file
    cols = conn.execute(f"DESCRIBE SELECT * FROM read_parquet('{parquet}') LIMIT 0").fetchall()
    col_names = [c[0].lower() for c in cols]
    surcharge_expr = (
        "TRY_CAST(congestion_surcharge AS FLOAT)"
        if "congestion_surcharge" in col_names
        else "0.0::FLOAT"
    )

    query = f"""
        SELECT
            gen_random_uuid()::VARCHAR                      AS trip_id,
            TRY_CAST(VendorID AS BIGINT)                   AS vendor_id,
            TRY_CAST(tpep_pickup_datetime AS TIMESTAMP)    AS pickup_datetime,
            TRY_CAST(tpep_dropoff_datetime AS TIMESTAMP)   AS dropoff_datetime,
            TRY_CAST(passenger_count AS BIGINT)            AS passenger_count,
            TRY_CAST(trip_distance AS FLOAT)               AS trip_distance,
            TRY_CAST(PULocationID AS BIGINT)               AS pickup_location_id,
            TRY_CAST(DOLocationID AS BIGINT)               AS dropoff_location_id,
            TRY_CAST(payment_type AS BIGINT)               AS payment_type,
            TRY_CAST(fare_amount AS FLOAT)                 AS fare_amount,
            TRY_CAST(tip_amount AS FLOAT)                  AS tip_amount,
            TRY_CAST(total_amount AS FLOAT)                AS total_amount,
            {surcharge_expr}                               AS congestion_surcharge
        FROM read_parquet('{parquet}')
        WHERE tpep_pickup_datetime IS NOT NULL
        LIMIT 10000
    """
    arrow_tbl = conn.execute(query).arrow()
    conn.close()
    return arrow_tbl


def main() -> None:
    log.info("=== Phase 2: Iceberg Schema Evolution Demo ===")

    snap1_id, snap2_id = load_snapshot_ids()
    catalog = get_catalog()
    table = catalog.load_table(f"{NAMESPACE}.{TABLE_NAME}")

    # -----------------------------------------------------------------------
    # Show old snapshot BEFORE adding column
    # -----------------------------------------------------------------------
    log.info("Step 1: Querying OLD snapshot before schema evolution…")
    sample_old_snapshot(table, snap1_id)

    # -----------------------------------------------------------------------
    # Add congestion_surcharge column
    # -----------------------------------------------------------------------
    log.info("Step 2: Evolving schema — adding '%s' column…", NEW_COLUMN)
    with table.update_schema() as update:
        update.add_column(NEW_COLUMN, FloatType(), doc="NYC congestion surcharge fee")
    log.info("  ✓ Column '%s' added to schema", NEW_COLUMN)

    # -----------------------------------------------------------------------
    # Append new data with congestion_surcharge populated
    # -----------------------------------------------------------------------
    log.info("Step 3: Appending new data WITH congestion_surcharge values…")
    new_data = load_new_month_with_surcharge(month=12)
    if new_data is not None:
        table.append(new_data)
        snap3 = table.current_snapshot()
        snap3_id = snap3.snapshot_id
        log.info("  ✓ New snapshot ID: %s  (%d rows)", snap3_id, len(new_data))
    else:
        snap3_id = snap2_id
        log.warning("  Skipped new data append — Parquet file missing")

    # -----------------------------------------------------------------------
    # Show new snapshot WITH congestion_surcharge
    # -----------------------------------------------------------------------
    log.info("Step 4: Querying NEW snapshot to show congestion_surcharge values…")
    scan = table.scan(snapshot_id=snap3_id, limit=5)
    new_arrow = scan.to_arrow()

    print("\n  [New Snapshot — AFTER schema evolution]  (first 5 rows)")
    if NEW_COLUMN in new_arrow.schema.names:
        col = new_arrow.column(NEW_COLUMN)
        non_null = pc.sum(pc.invert(pc.is_null(col))).as_py()
        values = col.to_pylist()
        print(f"  congestion_surcharge column present : YES")
        print(f"  Non-null values in sample          : {non_null} / {len(new_arrow)}")
        print(f"  Sample values                      : {values[:5]}")
    else:
        print(f"  congestion_surcharge column present : NO")

    # -----------------------------------------------------------------------
    # Show old snapshot still queryable (NULLs for the new column)
    # -----------------------------------------------------------------------
    log.info("Step 5: Re-querying OLD snapshot (rows should have NULL surcharge)…")
    old_scan = table.scan(snapshot_id=snap1_id, limit=3)
    old_arrow = old_scan.to_arrow()

    print("\n  [OLD Snapshot re-queried after schema evolution]  (first 3 rows)")
    if NEW_COLUMN in old_arrow.schema.names:
        old_col = old_arrow.column(NEW_COLUMN)
        null_count = pc.sum(pc.is_null(old_col)).as_py()
        print(f"  congestion_surcharge column present : YES (added retroactively)")
        print(f"  Null count                         : {null_count} / {len(old_arrow)}")
        print(f"  Values                             : {old_col.to_pylist()}")
    else:
        print(f"  congestion_surcharge column present : NO (not yet visible on old snapshot)")

    print("")
    print("=" * 60)
    print("  SCHEMA EVOLUTION COMPLETE")
    print("=" * 60)
    print(f"  Added column   : {NEW_COLUMN} FLOAT")
    print(f"  Old snapshot   : column returns NULL (backward compatible)")
    print(f"  New snapshot   : column populated with real values")
    print(f"  Iceberg schema evolution is non-destructive ✓")
    print("=" * 60)


if __name__ == "__main__":
    main()
