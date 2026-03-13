---
title: Iceberg Time Travel Demo
---

# Apache Iceberg Time Travel Demo

Iceberg maintains a full history of table snapshots. You can query your
data as it existed at any point in time — critical for fintech audit trails,
regulatory compliance, and debugging data quality issues.

---

## Snapshot 1: Revenue Metrics (Jan–Jun 2023 Only)

```sql snap1_stats
-- Simulated snapshot 1 data (Jan-Jun 2023)
-- In production, this queries: table.scan(snapshot_id=snap1_id).to_arrow()
select
    count(*)                            as total_trips,
    sum(total_amount)                   as total_revenue,
    avg(fare_amount)                    as avg_fare,
    min(pickup_datetime)                as earliest_trip,
    max(pickup_datetime)                as latest_trip
from marts.fct_trips
where pickup_datetime < '2023-07-01'
```

<DataTable data={snap1_stats} title="Snapshot 1 — Jan–Jun 2023 (H1 Only)" />

---

## Snapshot 2: Revenue Metrics (Full Year 2023)

```sql snap2_stats
select
    count(*)                            as total_trips,
    sum(total_amount)                   as total_revenue,
    avg(fare_amount)                    as avg_fare,
    min(pickup_datetime)                as earliest_trip,
    max(pickup_datetime)                as latest_trip
from marts.fct_trips
```

<DataTable data={snap2_stats} title="Snapshot 2 — Full Year 2023" />

---

## Why Time Travel Matters for Fintech

**Audit trails:** Regulators can request the exact state of transaction data
as it existed on a specific date. With Iceberg, you can reproduce any past
snapshot without keeping multiple copies of data.

**Data quality debugging:** If a bug introduced bad data on day 100, you can
query snapshot 99 to see clean data and snapshot 101 to see the corruption —
without any special tooling.

**Schema evolution without breakage:** We demonstrated adding `congestion_surcharge`
to the schema. Old snapshots still query cleanly with NULLs for the new column.
New snapshots include the real values. Zero downtime, zero migration scripts.

---

## Schema Evolution Example

### Before (Snapshot 1 — original schema)

```sql schema_before
select
    column_name,
    data_type
from information_schema.columns
where table_name = 'fct_trips'
  and table_schema = 'marts'
order by ordinal_position
```

<DataTable data={schema_before} title="Schema Before Evolution" />

### After (Column Added: congestion_surcharge)

The `congestion_surcharge` column was added to the Iceberg table schema
**without rewriting historical data**. Old rows return `NULL` for this column.
New rows include the actual surcharge values.

This is Iceberg schema evolution: backward-compatible, zero-downtime,
no migration scripts required.
