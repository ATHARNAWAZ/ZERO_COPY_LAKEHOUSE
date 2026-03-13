# MotherDuck Hybrid Cloud Setup

MotherDuck is the cloud-hosted version of DuckDB. It lets you run the same
DuckDB SQL against cloud-stored tables — with zero always-on warehouse cost.

## Getting a MotherDuck Token

1. Sign up at [app.motherduck.com](https://app.motherduck.com)
2. Navigate to **Settings → Access Tokens**
3. Click **Create Token** and copy it
4. Add it to your `.env`:
   ```
   MOTHERDUCK_TOKEN=your_token_here
   ```

## Running the Cloud Sync

### Step 1 — Verify connectivity
```bash
python motherduck/attach_cloud.py
```
Expected output:
```
MotherDuck Connection: SUCCESS
Database: zero_copy_lakehouse
```

### Step 2 — Preview what would be synced (dry run)
```bash
python motherduck/sync_marts.py --dry-run
```

### Step 3 — Sync marts to MotherDuck
```bash
python motherduck/sync_marts.py
```

Tables synced:
- `marts.fct_trips` → `cloud.marts_fct_trips`
- `marts.fct_revenue_by_zone` → `cloud.marts_fct_revenue_by_zone`
- `marts.dim_zones` → `cloud.marts_dim_zones`
- `intermediate.int_revenue_daily` → `cloud.intermediate_int_revenue_daily`

## Querying from DBeaver / Any SQL Client

1. In DBeaver: **New Connection → DuckDB**
2. Connection URL: `md:zero_copy_lakehouse?motherduck_token=YOUR_TOKEN`
3. Run any SQL against the synced tables:
```sql
SELECT * FROM marts_fct_revenue_by_zone ORDER BY total_revenue DESC LIMIT 10;
```

## Cost Model

| Operation | Cost |
|---|---|
| MotherDuck storage | ~$0.023/GB/month |
| MotherDuck compute | ~$0.01/credit (much less than Snowflake's $2.40) |
| Local DuckDB queries | $0 always |

For analytics workloads, MotherDuck is typically **87% cheaper** than
an equivalent Snowflake XS cluster running the same queries.
