#!/usr/bin/env python3
"""
Phase 2: Create Iceberg taxi_trips table and write two snapshots.

Snapshot 1 — Jan–Jun 2023
Snapshot 2 — Jul–Dec 2023 (appended to snapshot 1)

Requires:  data/raw/yellow_tripdata_2023-*.parquet
Output:    Two snapshot IDs printed to stdout
"""

import os
import sys
import logging
import uuid
from pathlib import Path

import duckdb
import pyarrow as pa
from pyiceberg.schema import Schema
from pyiceberg.types import (
    NestedField, StringType, LongType, FloatType, TimestampType,
)
from pyiceberg.partitioning import PartitionSpec, PartitionField
from pyiceberg.transforms import MonthTransform
from pyiceberg.table.sorting import SortOrder

from catalog_config import get_catalog, NAMESPACE

# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

TABLE_NAME = "taxi_trips"
DATA_DIR = Path(os.getenv("DATA_PATH", "data/raw"))

ICEBERG_SCHEMA = Schema(
    NestedField(1,  "trip_id",            StringType(),    required=False),
    NestedField(2,  "vendor_id",          LongType(),      required=False),
    NestedField(3,  "pickup_datetime",    TimestampType(), required=False),
    NestedField(4,  "dropoff_datetime",   TimestampType(), required=False),
    NestedField(5,  "passenger_count",    LongType(),      required=False),
    NestedField(6,  "trip_distance",      FloatType(),     required=False),
    NestedField(7,  "pickup_location_id", LongType(),      required=False),
    NestedField(8,  "dropoff_location_id",LongType(),      required=False),
    NestedField(9,  "payment_type",       LongType(),      required=False),
    NestedField(10, "fare_amount",        FloatType(),     required=False),
    NestedField(11, "tip_amount",         FloatType(),     required=False),
    NestedField(12, "total_amount",       FloatType(),     required=False),
)

PARTITION_SPEC = PartitionSpec(
    PartitionField(
        source_id=3,
        field_id=1000,
        transform=MonthTransform(),
        name="pickup_month",
    )
)


def parquet_glob(months: list[str]) -> str:
    """Return a DuckDB-compatible glob for the given month list."""
    if len(months) == 1:
        return str(DATA_DIR / f"yellow_tripdata_2023-{months[0]}.parquet")
    patterns = ", ".join(
        f"'{DATA_DIR / f'yellow_tripdata_2023-{m}.parquet'}'" for m in months
    )
    return patterns


def load_months_as_arrow(months: list[str]) -> pa.Table:
    """Read Parquet files for the given months and return a typed Arrow table."""
    files = [str(DATA_DIR / f"yellow_tripdata_2023-{m:02d}.parquet") for m in months]
    existing = [f for f in files if Path(f).exists()]
    if not existing:
        log.error("No Parquet files found in %s for months %s", DATA_DIR, months)
        sys.exit(1)

    conn = duckdb.connect()
    file_list = ", ".join(f"'{f}'" for f in existing)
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
            TRY_CAST(total_amount AS FLOAT)                AS total_amount
        FROM read_parquet([{file_list}])
        WHERE tpep_pickup_datetime IS NOT NULL
          AND tpep_dropoff_datetime IS NOT NULL
    """
    arrow_table = conn.execute(query).arrow()
    conn.close()
    log.info("  Loaded %s rows for months %s", f"{len(arrow_table):,}", months)
    return arrow_table


def main() -> None:
    log.info("=== Phase 2: Create Iceberg Tables ===")

    catalog = get_catalog()
    full_table_name = f"{NAMESPACE}.{TABLE_NAME}"

    # Drop and recreate for a clean demo
    if catalog.table_exists(full_table_name):
        log.info("Dropping existing table %s for fresh demo", full_table_name)
        catalog.drop_table(full_table_name)

    table = catalog.create_table(
        identifier=full_table_name,
        schema=ICEBERG_SCHEMA,
        partition_spec=PARTITION_SPEC,
        sort_order=SortOrder(),
    )
    log.info("Created Iceberg table: %s", full_table_name)

    # -----------------------------------------------------------------------
    # Snapshot 1 — Jan–Jun 2023
    # -----------------------------------------------------------------------
    log.info("Writing Snapshot 1 (Jan–Jun 2023)…")
    h1_months = [1, 2, 3, 4, 5, 6]
    h1_data = load_months_as_arrow(h1_months)
    table.append(h1_data)

    snap1 = table.current_snapshot()
    snap1_id = snap1.snapshot_id
    snap1_rows = snap1.summary.get("total-records", "unknown")
    log.info("  ✓ Snapshot 1 ID   : %s", snap1_id)
    log.info("  ✓ Snapshot 1 rows : %s", snap1_rows)

    # -----------------------------------------------------------------------
    # Snapshot 2 — Jul–Dec 2023 (append)
    # -----------------------------------------------------------------------
    log.info("Writing Snapshot 2 (Jul–Dec 2023)…")
    h2_months = [7, 8, 9, 10, 11, 12]
    h2_data = load_months_as_arrow(h2_months)
    table.append(h2_data)

    snap2 = table.current_snapshot()
    snap2_id = snap2.snapshot_id
    snap2_rows = snap2.summary.get("total-records", "unknown")
    log.info("  ✓ Snapshot 2 ID   : %s", snap2_id)
    log.info("  ✓ Snapshot 2 rows : %s", snap2_rows)

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    print("")
    print("=" * 55)
    print("  ICEBERG TABLE CREATION COMPLETE")
    print("=" * 55)
    print(f"  Table            : {full_table_name}")
    print(f"  Snapshot 1 ID    : {snap1_id}  (Jan–Jun 2023)")
    print(f"  Snapshot 1 rows  : {snap1_rows}")
    print(f"  Snapshot 2 ID    : {snap2_id}  (full year 2023)")
    print(f"  Snapshot 2 rows  : {snap2_rows}")
    print("=" * 55)

    # Persist IDs for use by time_travel.py and benchmarks
    # Save relative to project root (one level up from iceberg/)
    project_root = Path(__file__).parent.parent
    ids_file = project_root / "data" / "snapshot_ids.txt"
    ids_file.parent.mkdir(parents=True, exist_ok=True)
    ids_file.write_text(f"{snap1_id}\n{snap2_id}\n")
    log.info("Snapshot IDs saved to %s", ids_file)


if __name__ == "__main__":
    main()
