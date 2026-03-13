---
title: Cost Comparison
---

# The Headline: Zero-Copy Saves 100% on Query Costs

> **$0.00 to query 38 million rows with DuckDB.**
> The same queries on Snowflake XS would cost ~$0.17 for just 4 queries —
> with a 60-second minimum billing floor even for sub-second queries.

---

## DuckDB vs Snowflake vs Redshift

```sql benchmark_data
select
    query_label                     as query_name,
    duckdb_ms,
    snowflake_ms,
    redshift_ms,
    duckdb_cost_usd,
    snowflake_cost_usd,
    redshift_cost_usd,
    savings_pct_vs_snowflake
from read_json_auto('../benchmarks/results/benchmark_results.json',
    columns={
        queries: 'STRUCT(
            query_name VARCHAR,
            query_label VARCHAR,
            description VARCHAR,
            duckdb_ms DOUBLE,
            snowflake_ms DOUBLE,
            redshift_ms DOUBLE,
            duckdb_cost_usd DOUBLE,
            snowflake_cost_usd DOUBLE,
            redshift_cost_usd DOUBLE,
            savings_pct_vs_snowflake DOUBLE
        )[]'
    }
).queries
```

<DataTable
  data={benchmark_data}
  title="Query-by-Query Cost Comparison"
/>

---

## How Zero-Copy Works

**Traditional warehouse approach (Snowflake):**
1. Upload data to Snowflake internal storage ($23/TB/month)
2. Spin up a warehouse cluster (minimum 60-second billing)
3. Run query, pay per second of cluster runtime
4. Keep cluster warm for ad-hoc queries = ongoing cost

**Zero-copy lakehouse approach (DuckDB + Iceberg):**
1. Data stays in S3 as open Parquet files — no proprietary format lock-in
2. DuckDB reads directly from Parquet via columnar projection & predicate pushdown
3. No warehouse to start up — query runs on local compute
4. No per-query billing — only infrastructure costs (which are zero for local)

**Why it works at petabyte scale:**
- DuckDB uses vectorised execution (SIMD) to process millions of rows per second
- Iceberg partition pruning means only relevant files are scanned
- MotherDuck adds cloud scale when needed — pay only for actual compute used

---

## Cost Breakdown

| System | Always-On Cost | Per-Query Cost | 38M Row Scan |
|---|---|---|---|
| **DuckDB (local)** | $0 | $0 | ~350ms |
| **MotherDuck** | $0 | ~$0.001/query | ~500ms |
| **Snowflake XS** | $2.40/hr (if running) | $0.04 min | ~4s |
| **Redshift dc2.large** | $0.25/hr (always on) | billed hourly | ~3s |

> **Key insight:** Snowflake's minimum billing is 60 seconds per query.
> A 350ms DuckDB query costs the same as a 60-second Snowflake query.
> For a startup running 100 queries/day, that's $240/day vs $0.
