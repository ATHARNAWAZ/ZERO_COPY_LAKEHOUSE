{{
  config(
    materialized='table',
    tags=['intermediate', 'enriched']
  )
}}

with trips as (
    select * from {{ ref('stg_taxi_trips') }}
),

zones as (
    select * from {{ ref('stg_taxi_zones') }}
),

enriched as (
    select
        -- trip identifiers
        t.trip_id,
        t.vendor_id,

        -- timestamps
        t.pickup_datetime,
        t.dropoff_datetime,
        t.trip_duration_minutes,
        t.is_long_trip,

        -- location with zone names
        t.pickup_location_id,
        t.dropoff_location_id,
        pu.zone_name                                        as pickup_zone,
        pu.borough                                          as pickup_borough,
        pu.service_zone                                     as pickup_service_zone,
        do_.zone_name                                       as dropoff_zone,
        do_.borough                                         as dropoff_borough,

        -- trip attributes
        t.passenger_count,
        t.trip_distance,
        t.payment_type,

        -- financials
        t.fare_amount,
        t.extra,
        t.mta_tax,
        t.tip_amount,
        t.tolls_amount,
        t.improvement_surcharge,
        t.congestion_surcharge,
        t.total_amount,

        -- derived revenue metrics
        case
            when t.trip_distance > 0
            then round(t.total_amount / t.trip_distance, 4)
            else null
        end                                                 as revenue_per_mile,

        case
            when t.trip_duration_minutes > 0
            then round(t.total_amount / t.trip_duration_minutes, 4)
            else null
        end                                                 as revenue_per_minute,

        case
            when t.fare_amount > 0
            then round(t.tip_amount / t.fare_amount * 100, 2)
            else 0
        end                                                 as tip_pct,

        -- time-of-day buckets
        case
            when extract('hour' from t.pickup_datetime) between 6 and 11 then 'morning'
            when extract('hour' from t.pickup_datetime) between 12 and 16 then 'afternoon'
            when extract('hour' from t.pickup_datetime) between 17 and 21 then 'evening'
            else 'night'
        end                                                 as time_of_day,

        -- day of week (DuckDB: DAYNAME returns 'Monday', 'Tuesday', etc.)
        dayname(t.pickup_datetime)                          as day_of_week,

        extract('hour' from t.pickup_datetime)              as pickup_hour,
        cast(t.pickup_datetime as date)                     as pickup_date

    from trips t
    left join zones pu on t.pickup_location_id = pu.zone_id
    left join zones do_ on t.dropoff_location_id = do_.zone_id
)

select * from enriched
