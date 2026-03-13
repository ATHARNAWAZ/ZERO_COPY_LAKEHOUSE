---
title: Geographic Analysis
---

# Geographic Analysis — Pickup & Dropoff Zones

## Top 20 Pickup Zones by Revenue

```sql top_pickup_zones
select
    zone_name,
    borough,
    total_revenue,
    trip_count,
    avg_fare,
    avg_distance
from marts.fct_revenue_by_zone
order by total_revenue desc
limit 20
```

<BarChart
  data={top_pickup_zones}
  x="zone_name"
  y="total_revenue"
  title="Top 20 Pickup Zones by Revenue"
  yFmt="$#,##0"
  swapXY=true
/>

---

## Top 20 Dropoff Zones by Trip Count

```sql top_dropoff_zones
select
    dropoff_zone                        as zone_name,
    dropoff_borough                     as borough,
    count(*)                            as trip_count,
    round(sum(total_amount), 2)         as total_revenue,
    round(avg(fare_amount), 2)          as avg_fare
from marts.fct_trips
where dropoff_zone is not null
group by dropoff_zone, dropoff_borough
order by trip_count desc
limit 20
```

<BarChart
  data={top_dropoff_zones}
  x="zone_name"
  y="trip_count"
  title="Top 20 Dropoff Zones by Trip Count"
  yFmt="#,##0"
  swapXY=true
/>

---

## Borough Comparison

```sql borough_summary
select
    pickup_borough                  as borough,
    count(*)                        as total_trips,
    sum(total_amount)               as total_revenue,
    avg(fare_amount)                as avg_fare,
    avg(trip_distance)              as avg_distance_miles,
    avg(trip_duration_minutes)      as avg_duration_minutes
from marts.fct_trips
where pickup_borough is not null
group by pickup_borough
order by total_revenue desc
```

<DataTable
  data={borough_summary}
  title="Borough-Level Summary"
  fmt="#,##0"
/>
