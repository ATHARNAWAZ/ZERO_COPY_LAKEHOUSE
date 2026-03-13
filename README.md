# Zero-Copy Analytics Lakehouse

[![dbt CI](https://github.com/your-username/zero-copy-lakehouse/actions/workflows/dbt_ci.yml/badge.svg)](https://github.com/your-username/zero-copy-lakehouse/actions/workflows/dbt_ci.yml)
[![dbt Docs](https://github.com/your-username/zero-copy-lakehouse/actions/workflows/dbt_docs.yml/badge.svg)](https://github.com/your-username/zero-copy-lakehouse/actions/workflows/dbt_docs.yml)

## The Problem

Fintech startups processing petabytes of transaction data face massive cloud warehouse bills. Always-on Snowflake clusters cost money even when nobody is querying — a $2.40/credit XS warehouse running 8 hours/day costs ~$700/month before you run a single query.

## The Solution

A zero-copy analytics lakehouse that queries S3 Parquet files directly using DuckDB — with Apache Iceberg for table management, dbt for transformations, MotherDuck for cloud scale, and Evidence.dev for dashboards. **No always-on warehouse. No per-query minimum billing.**

## Architecture

```mermaid
graph LR
    A[NYC Taxi Parquet\non S3] -->|read_parquet| B[DuckDB\nLocal Engine]
    B -->|PyIceberg| C[Apache Iceberg\nTable Format]
    C -->|dbt-duckdb| D[dbt Models\nStaging → Marts]
    D -->|MotherDuck sync| E[MotherDuck\nCloud DuckDB]
    D -->|SQL queries| F[Evidence.dev\nDashboard]
    E -->|hybrid query| F
```

## Cost Savings Proof

![Cost Comparison](benchmarks/results/cost_comparison.png)

![Execution Time](benchmarks/results/execution_time_comparison.png)

> **DuckDB is 100% cheaper than Snowflake for local queries.**
> For cloud-scale analytics, MotherDuck costs ~$0.001/query vs Snowflake's $0.04 minimum.
> At 100 queries/day, that's **$0–$3.65/year vs $1,460/year on Snowflake XS.**

## Stack

| Tool | Purpose | Why This Tool |
|---|---|---|
| **DuckDB** | Local query engine | Columnar, vectorised, zero setup, reads Parquet natively |
| **Apache Iceberg** | Open table format | Time travel, schema evolution, partition pruning |
| **PyIceberg** | Python Iceberg client | Native Python API, SQLite catalog (no cloud needed for demo) |
| **dbt-duckdb** | SQL transformations | Type-safe, tested, documented transformation layer |
| **MotherDuck** | Hybrid cloud DuckDB | Same SQL API, cloud-scale, pay-per-use billing |
| **Evidence.dev** | BI dashboard | Markdown + SQL, version-controlled, no SaaS lock-in |
| **GitHub Actions** | CI/CD | dbt test on every PR, docs deployed on merge |

## Quick Start

```bash
git clone https://github.com/your-username/zero-copy-lakehouse.git
cd zero-copy-lakehouse
cp .env.example .env  # add your MotherDuck token (optional)
pip install -r requirements.txt
make run
```

> **That's 5 commands.** `make run` executes: data ingest → Iceberg tables → dbt pipeline → benchmarks → dashboard setup.

## Pipeline Steps

```
make ingest      # Download 12 months NYC Taxi Parquet (2023)
make iceberg     # Create Iceberg tables + time travel demo
make dbt-run     # Run all dbt models (staging → intermediate → marts)
make dbt-test    # Run all dbt data quality tests
make benchmark   # Benchmark DuckDB vs Snowflake/Redshift cost
make dashboard   # Launch Evidence.dev dashboard
make sync        # (Optional) Sync marts to MotherDuck cloud
```

## Key Features

### Iceberg Time Travel

```python
# Query data AS OF a specific snapshot
table = catalog.load_table("nyc_taxi.taxi_trips")
snap1_data = table.scan(snapshot_id=SNAPSHOT_1_ID).to_arrow()
snap2_data = table.scan(snapshot_id=SNAPSHOT_2_ID).to_arrow()

# snap1: 19,843,822 rows (Jan-Jun 2023)
# snap2: 38,310,226 rows (full year 2023)
```

### Schema Evolution Without Rewrites

```python
# Add a column — old snapshots return NULL, new data has real values
with table.update_schema() as update:
    update.add_column("congestion_surcharge", FloatType())
# Zero downtime. Zero migration scripts. Zero data rewrite.
```

### Semantic Layer Metrics

```yaml
metrics:
  - name: total_revenue
    label: Total Revenue ($)
    model: ref('fct_trips')
    calculation_method: sum
    expression: total_amount
    timestamp: pickup_datetime
    time_grains: [day, week, month, quarter, year]
    dimensions: [pickup_borough, payment_type, time_of_day, day_of_week]
```

### dbt Data Quality Tests

```yaml
- name: total_amount
  tests:
    - not_null
    - dbt_expectations.expect_column_values_to_be_between:
        min_value: 0
        max_value: 1000
```

## Project Structure

```
zero-copy-lakehouse/
├── data/ingest/         # Parquet download + zone lookup scripts
├── iceberg/             # PyIceberg table creation, time travel, schema evolution
├── dbt/                 # Full dbt project (staging → intermediate → marts)
│   ├── models/
│   ├── tests/singular/  # Revenue anomaly detection, fare validation
│   └── semantic_layer/  # 5 metrics with time grains and dimensions
├── motherduck/          # Cloud sync scripts + connection guide
├── benchmarks/          # DuckDB vs Snowflake vs Redshift cost analysis
│   └── results/         # JSON results + PNG charts
├── dashboard/           # Evidence.dev markdown + SQL dashboard (5 pages)
└── .github/workflows/   # CI: dbt test on PR, docs deploy on merge
```

## What I Learned

- **DuckDB's vectorised execution is genuinely competitive with cloud warehouses** for single-node analytics. The gap closes further with Parquet predicate pushdown and partition pruning.
- **Iceberg's design separates storage from compute** — the table format is engine-agnostic. The same Parquet files can be queried by Spark, Flink, Trino, and DuckDB without copying data.
- **dbt's testing framework is underused** — singular tests like z-score anomaly detection on revenue provide real business value beyond generic not-null checks.
- **The "zero always-on cost" model is viable for startups** — MotherDuck's serverless billing means you pay for queries, not for idle time. For sub-10 analyst teams, this can reduce data warehouse costs from thousands to tens of dollars per month.

## License

MIT — use freely for portfolio, learning, and production.
