{{
  config(
    materialized='view',
    tags=['staging', 'taxi']
  )
}}

with source as (
    select *
    from read_parquet('{{ env_var("DATA_PATH", "../data/raw") }}/yellow_tripdata_*.parquet')
),

cleaned as (
    select
        -- identifiers
        gen_random_uuid()::varchar                          as trip_id,
        try_cast("VendorID" as bigint)                      as vendor_id,

        -- timestamps
        try_cast(tpep_pickup_datetime as timestamp)         as pickup_datetime,
        try_cast(tpep_dropoff_datetime as timestamp)        as dropoff_datetime,

        -- trip details
        try_cast(passenger_count as bigint)                 as passenger_count,
        try_cast(trip_distance as double)                   as trip_distance,
        try_cast("PULocationID" as bigint)                  as pickup_location_id,
        try_cast("DOLocationID" as bigint)                  as dropoff_location_id,
        try_cast(payment_type as bigint)                    as payment_type,

        -- financials
        try_cast(fare_amount as double)                     as fare_amount,
        try_cast(extra as double)                           as extra,
        try_cast(mta_tax as double)                         as mta_tax,
        try_cast(tip_amount as double)                      as tip_amount,
        try_cast(tolls_amount as double)                    as tolls_amount,
        try_cast(improvement_surcharge as double)           as improvement_surcharge,
        try_cast(total_amount as double)                    as total_amount,
        try_cast(congestion_surcharge as double)            as congestion_surcharge,

        -- derived
        date_diff(
            'minute',
            try_cast(tpep_pickup_datetime as timestamp),
            try_cast(tpep_dropoff_datetime as timestamp)
        )                                                   as trip_duration_minutes,

        case
            when date_diff(
                'minute',
                try_cast(tpep_pickup_datetime as timestamp),
                try_cast(tpep_dropoff_datetime as timestamp)
            ) > 30 then true
            else false
        end                                                 as is_long_trip

    from source
    where
        try_cast(fare_amount as double) > 0
        and try_cast(trip_distance as double) > 0
        and try_cast(passenger_count as bigint) > 0
        and try_cast(tpep_pickup_datetime as timestamp) is not null
        and try_cast(tpep_dropoff_datetime as timestamp) is not null
        and try_cast(total_amount as double) > 0
        and try_cast(total_amount as double) < 1000
)

select * from cleaned
