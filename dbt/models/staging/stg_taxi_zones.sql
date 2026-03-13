{{
  config(
    materialized='view',
    tags=['staging', 'zones']
  )
}}

with source as (
    select *
    from read_csv_auto(
        '{{ env_var("DATA_PATH", "../data/raw") }}/taxi_zone_lookup.csv',
        header=true
    )
),

cleaned as (
    select
        try_cast("LocationID" as bigint)    as zone_id,
        trim("Borough")                     as borough,
        trim("Zone")                        as zone_name,
        trim("service_zone")                as service_zone
    from source
    where "LocationID" is not null
)

select * from cleaned
