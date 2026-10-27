# Zero-Copy Lakehouse

A full analytics lakehouse that runs on a laptop: a year of NYC yellow-taxi trips (2023) in **Apache Iceberg**, transformed with **dbt on DuckDB**, tested, documented, benchmarked against cloud-warehouse pricing and served in an **Evidence** dashboard. No warehouse bill.

```
NYC TLC Parquet (12 months) ──► Iceberg tables (PyIceberg, SQLite catalog)
                                   │  time travel · schema evolution
                                   ▼
                          dbt + DuckDB: staging → intermediate → marts
                                   │  tests · z-score anomaly test · semantic layer metrics
                                   ▼
                   Evidence dashboard · benchmarks · optional MotherDuck sync
```

## What it shows

| Area | Where |
|---|---|
| Iceberg tables, snapshots and **time travel** | `iceberg/create_tables.py`, `iceberg/time_travel.py` |
| **Schema evolution** without rewriting data | `iceberg/schema_evolution.py` |
| dbt layers: `stg_taxi_trips` → `int_trips_enriched`, `int_revenue_daily` → `fct_trips`, `fct_revenue_by_zone`, `dim_zones` | `dbt/models/` |
| Data tests, incl. a **z-score anomaly test** that fails when daily revenue is more than 3σ from its 7-day rolling mean | `dbt/tests/singular/test_revenue_zscore.sql` |
| dbt **semantic layer** metrics | `dbt/semantic_layer/metrics.yml` |
| Query benchmarks with **estimated** Snowflake (XS) and Redshift (dc2.large) cost from public pricing | `benchmarks/run_benchmarks.py`, `benchmarks/results/` |
| CI: dbt build and docs on every push | `.github/workflows/` |
| Optional cloud sync of the marts to MotherDuck | `motherduck/` |

## Run it

Requirements: Python 3.11, Node 18 (dashboard only).

```bash
git clone https://github.com/ATHARNAWAZ/zero-copy-lakehouse
cd zero-copy-lakehouse
pip install -r requirements.txt

make run          # ingest → iceberg → dbt run → benchmark
make dbt-test     # run all data tests
make dbt-docs     # browse lineage and docs
cd dashboard && npm install && npm run dev   # Evidence dashboard
```

Individual steps: `make ingest`, `make iceberg`, `make dbt-run`, `make benchmark`, `make sync` (MotherDuck, needs a token in `.env`).

## Notes on the benchmark

DuckDB timings are measured locally. Snowflake and Redshift figures are **cost estimates** from their public pricing models (including Snowflake's 60-second minimum billing), not runs on those platforms. The point is the order of magnitude for small analytical workloads, not a vendor shoot-out.

## Stack

DuckDB · dbt-duckdb · PyIceberg · Apache Iceberg · pandas · PyArrow · Evidence · MotherDuck · GitHub Actions
