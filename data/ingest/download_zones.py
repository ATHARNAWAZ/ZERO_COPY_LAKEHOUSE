#!/usr/bin/env python3
"""
Download the TLC Taxi Zone lookup CSV used by stg_taxi_zones.
Saves to data/raw/taxi_zone_lookup.csv
"""

import os
import logging
from pathlib import Path
import requests

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"
OUTPUT = Path(os.getenv("DATA_PATH", "data/raw")) / "taxi_zone_lookup.csv"


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if OUTPUT.exists():
        log.info("Already present: %s", OUTPUT)
        return

    log.info("Downloading taxi zone lookup from %s", URL)
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    OUTPUT.write_bytes(resp.content)
    log.info("Saved %s (%d bytes)", OUTPUT, len(resp.content))


if __name__ == "__main__":
    main()
