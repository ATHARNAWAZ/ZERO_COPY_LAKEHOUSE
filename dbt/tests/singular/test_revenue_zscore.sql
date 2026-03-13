-- Singular test: flags days where total_revenue is more than 3 standard
-- deviations from the 7-day rolling mean (anomaly detection).
-- Fails if any flagged rows exist.

with daily_revenue as (
    select
        date,
        total_revenue
    from {{ ref('int_revenue_daily') }}
),

rolling_stats as (
    select
        date,
        total_revenue,
        avg(total_revenue) over (
            order by date
            rows between 6 preceding and current row
        )                                               as rolling_mean,
        stddev(total_revenue) over (
            order by date
            rows between 6 preceding and current row
        )                                               as rolling_std
    from daily_revenue
),

flagged as (
    select
        date,
        total_revenue,
        rolling_mean,
        rolling_std,
        case
            when rolling_std > 0
            then abs(total_revenue - rolling_mean) / rolling_std
            else 0
        end                                             as z_score
    from rolling_stats
)

select *
from flagged
where z_score > 3
