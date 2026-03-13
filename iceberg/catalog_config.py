#!/usr/bin/env python3
"""
Shared Iceberg catalog configuration.
Uses SQLite-backed catalog for local demo (no AWS required).
"""

import os
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog

NAMESPACE = "nyc_taxi"
CATALOG_URI = os.getenv("ICEBERG_CATALOG_URI", "sqlite:///data/iceberg_catalog.db")
WAREHOUSE_PATH = os.getenv("ICEBERG_WAREHOUSE_PATH", "data/iceberg_warehouse")


def get_catalog() -> SqlCatalog:
    """Return a connected Iceberg SQLite catalog, creating the namespace if needed."""
    warehouse = Path(WAREHOUSE_PATH).resolve()
    warehouse.mkdir(parents=True, exist_ok=True)
    # On Windows, drive letters (C:) are mistaken for URI schemes.
    # Prefix with file:/// so fsspec gets scheme="file" not scheme="c".
    warehouse_str = "file:///" + str(warehouse).replace("\\", "/").lstrip("/")
    catalog = SqlCatalog(
        "nyc_taxi_catalog",
        **{
            "uri": CATALOG_URI,
            "warehouse": warehouse_str,
            # fsspec FileIO handles Windows paths correctly (avoids PyArrow /C:/ bug)
            "py-io-impl": "pyiceberg.io.fsspec.FsspecFileIO",
        },
    )
    existing = [ns[0] for ns in catalog.list_namespaces()]
    if NAMESPACE not in existing:
        catalog.create_namespace(NAMESPACE)
    return catalog
