{{
  config(
    materialized='table',
    tags=['mart', 'fact']
  )
}}

select
    trip_id,
    vendor_id,
    pickup_datetime,
    dropoff_datetime,
    pickup_date,
    pickup_hour,
    trip_duration_minutes,
    is_long_trip,
    pickup_location_id,
    dropoff_location_id,
    pickup_zone,
    pickup_borough,
    pickup_service_zone,
    dropoff_zone,
    dropoff_borough,
    passenger_count,
    trip_distance,
    payment_type,
    fare_amount,
    tip_amount,
    total_amount,
    congestion_surcharge,
    revenue_per_mile,
    revenue_per_minute,
    tip_pct,
    time_of_day,
    day_of_week
from {{ ref('int_trips_enriched') }}
