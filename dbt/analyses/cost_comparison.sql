-- Analysis: Estimated cost comparison between DuckDB, Snowflake, and Redshift
-- for representative queries on the NYC Taxi dataset.
--
-- DuckDB: $0 (local compute) or ~$0.001/query on MotherDuck
-- Snowflake XS: $2.40/credit, ~1 credit/hr minimum
-- Redshift dc2.large: $0.25/hr

with query_profiles as (
    select 'full_table_scan'               as query_name,
           0                              as duckdb_cost_usd,
           0.04                           as snowflake_cost_usd,
           0.007                          as redshift_cost_usd
    union all
    select 'top_zones_revenue',           0, 0.04, 0.007
    union all
    select 'rolling_7day_avg',            0, 0.04, 0.007
    union all
    select 'time_travel_comparison',      0, 0.08, 0.014
),

savings as (
    select
        query_name,
        duckdb_cost_usd,
        snowflake_cost_usd,
        redshift_cost_usd,
        snowflake_cost_usd - duckdb_cost_usd        as savings_vs_snowflake,
        round(
            (snowflake_cost_usd - duckdb_cost_usd)
            / snowflake_cost_usd * 100, 1
        )                                           as pct_savings_vs_snowflake
    from query_profiles
)

select
    query_name,
    duckdb_cost_usd,
    snowflake_cost_usd,
    redshift_cost_usd,
    savings_vs_snowflake,
    pct_savings_vs_snowflake,
    sum(snowflake_cost_usd) over ()                 as total_snowflake_cost,
    sum(duckdb_cost_usd) over ()                    as total_duckdb_cost,
    round(
        (sum(snowflake_cost_usd) over () - sum(duckdb_cost_usd) over ())
        / sum(snowflake_cost_usd) over () * 100, 1
    )                                               as overall_pct_savings
from savings
order by query_name
