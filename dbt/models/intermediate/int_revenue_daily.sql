{{
  config(
    materialized='table',
    tags=['intermediate', 'revenue']
  )
}}

with base as (
    select * from {{ ref('int_trips_enriched') }}
),

daily as (
    select
        pickup_date                                         as date,
        count(*)                                            as total_trips,
        round(sum(total_amount), 2)                         as total_revenue,
        round(avg(fare_amount), 2)                          as avg_fare,
        round(avg(tip_amount), 2)                           as avg_tip_amount,
        round(
            avg(case when fare_amount > 0 then tip_amount / fare_amount * 100 else 0 end),
            2
        )                                                   as avg_tip_pct,
        round(avg(trip_distance), 2)                        as avg_trip_distance,
        round(avg(trip_duration_minutes), 2)                as avg_duration_minutes,
        round(
            sum(case when is_long_trip then 1 else 0 end)::double / count(*) * 100,
            2
        )                                                   as pct_long_trips,
        count(distinct pickup_borough)                      as active_boroughs
    from base
    group by pickup_date
)

select * from daily
order by date
