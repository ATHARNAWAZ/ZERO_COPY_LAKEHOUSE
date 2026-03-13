{{
  config(
    materialized='table',
    tags=['mart', 'fact', 'zones']
  )
}}

select
    pickup_location_id                              as zone_id,
    pickup_zone                                     as zone_name,
    pickup_borough                                  as borough,
    pickup_service_zone                             as service_zone,
    count(*)                                        as trip_count,
    round(sum(total_amount), 2)                     as total_revenue,
    round(avg(fare_amount), 2)                      as avg_fare,
    round(avg(tip_amount), 2)                       as avg_tip,
    round(avg(trip_distance), 2)                    as avg_distance,
    round(avg(trip_duration_minutes), 2)            as avg_duration_minutes,
    round(sum(total_amount) / count(*), 2)          as revenue_per_trip
from {{ ref('int_trips_enriched') }}
where pickup_zone is not null
group by
    pickup_location_id,
    pickup_zone,
    pickup_borough,
    pickup_service_zone
order by total_revenue desc
