#!/usr/bin/env python3
"""
Fetch NYC Yellow Taxi trip data (2023) from the TLC public dataset.
Downloads all 12 monthly Parquet files to data/raw/.
"""

import os
import sys
import logging
import time
from pathlib import Path

import requests
from tqdm import tqdm

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
MONTHS = [f"{m:02d}" for m in range(1, 13)]
OUTPUT_DIR = Path(os.getenv("DATA_PATH", "data/raw"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)


def human_bytes(num: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(num) < 1024.0:
            return f"{num:.1f} {unit}"
        num /= 1024.0
    return f"{num:.1f} TB"


def download_file(url: str, dest: Path, chunk_size: int = 1024 * 64) -> int:
    """Download *url* to *dest*, showing a tqdm progress bar. Returns file size."""
    response = requests.get(url, stream=True, timeout=120)
    response.raise_for_status()

    total = int(response.headers.get("content-length", 0))
    dest.parent.mkdir(parents=True, exist_ok=True)

    with (
        open(dest, "wb") as fh,
        tqdm(
            desc=dest.name,
            total=total,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
            leave=False,
        ) as bar,
    ):
        for chunk in response.iter_content(chunk_size=chunk_size):
            fh.write(chunk)
            bar.update(len(chunk))

    return dest.stat().st_size


def verify_with_duckdb(raw_dir: Path) -> int:
    """Open all downloaded Parquet files with DuckDB and return total row count."""
    try:
        import duckdb

        pattern = str(raw_dir / "yellow_tripdata_*.parquet")
        conn = duckdb.connect()
        conn.execute(
            f"CREATE VIEW raw_taxi_trips AS SELECT * FROM read_parquet('{pattern}')"
        )
        row_count = conn.execute("SELECT COUNT(*) FROM raw_taxi_trips").fetchone()[0]
        conn.close()
        return row_count
    except Exception as exc:
        log.warning("DuckDB verification skipped: %s", exc)
        return -1


def main() -> None:
    log.info("=== NYC Taxi Data Ingestion ===")
    log.info("Output directory: %s", OUTPUT_DIR.resolve())

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    downloaded_files: list[Path] = []
    skipped: int = 0
    total_bytes: int = 0
    start = time.time()

    for month in MONTHS:
        filename = f"yellow_tripdata_2023-{month}.parquet"
        url = f"{BASE_URL}/{filename}"
        dest = OUTPUT_DIR / filename

        if dest.exists() and dest.stat().st_size > 0:
            log.info("  SKIP  %s (already exists, %s)", filename, human_bytes(dest.stat().st_size))
            skipped += 1
            total_bytes += dest.stat().st_size
            downloaded_files.append(dest)
            continue

        log.info("  GET   %s", url)
        try:
            size = download_file(url, dest)
            total_bytes += size
            downloaded_files.append(dest)
            log.info("  ✓     %s  (%s)", filename, human_bytes(size))
        except requests.HTTPError as exc:
            log.error("  ✗     Failed to download %s: %s", filename, exc)
            sys.exit(1)

    elapsed = time.time() - start
    new_files = len(downloaded_files) - skipped

    log.info("")
    log.info("=== Download Summary ===")
    log.info("  Files downloaded : %d", new_files)
    log.info("  Files skipped    : %d (already present)", skipped)
    log.info("  Total files      : %d", len(downloaded_files))
    log.info("  Total size       : %s", human_bytes(total_bytes))
    log.info("  Elapsed          : %.1f s", elapsed)

    # --- DuckDB verification ---
    log.info("")
    log.info("=== DuckDB Verification ===")
    row_count = verify_with_duckdb(OUTPUT_DIR)
    if row_count >= 0:
        log.info("  Total rows in raw_taxi_trips : {:,}".format(row_count))
        log.info("  ✓ DuckDB can query all Parquet files successfully")
    else:
        log.warning("  DuckDB verification could not complete — install duckdb to verify")

    log.info("")
    log.info("Phase 1 complete. Ready for Iceberg table creation.")


if __name__ == "__main__":
    main()
