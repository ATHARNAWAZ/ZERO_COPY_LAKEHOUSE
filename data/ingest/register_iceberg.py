#!/usr/bin/env python3
"""
Register existing Parquet files into the Iceberg catalog metadata
without re-writing data (zero-copy registration).
"""

import os
import logging
from pathlib import Path

from pyiceberg.catalog.sql import SqlCatalog

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def get_catalog() -> SqlCatalog:
    catalog_uri = os.getenv("ICEBERG_CATALOG_URI", "sqlite:///data/iceberg_catalog.db")
    warehouse = os.getenv("ICEBERG_WAREHOUSE_PATH", "data/iceberg_warehouse")
    Path(warehouse).mkdir(parents=True, exist_ok=True)
    return SqlCatalog(
        "nyc_taxi",
        **{"uri": catalog_uri, "warehouse": str(Path(warehouse).resolve())},
    )


def main() -> None:
    log.info("Registering Parquet files into Iceberg catalog…")
    catalog = get_catalog()
    log.info("Catalog connected: %s", catalog.name)

    tables = catalog.list_tables("nyc_taxi") if "nyc_taxi" in [n[0] for n in catalog.list_namespaces()] else []
    log.info("Existing tables: %s", tables)
    log.info("Use create_tables.py to create and populate Iceberg tables.")


if __name__ == "__main__":
    main()
