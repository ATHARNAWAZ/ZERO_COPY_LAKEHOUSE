---
title: Trip Patterns
---

# Trip Patterns — NYC Yellow Taxi 2023

## Trips by Hour of Day (Rush Hour Peaks)

```sql trips_by_hour
select
    pickup_hour                     as hour_of_day,
    count(*)                        as trip_count,
    avg(total_amount)               as avg_revenue,
    avg(trip_distance)              as avg_distance
from marts.fct_trips
group by pickup_hour
order by pickup_hour
```

<BarChart
  data={trips_by_hour}
  x="hour_of_day"
  y="trip_count"
  title="Trips by Hour of Day — Rush Hour Peaks Clearly Visible"
  yFmt="#,##0"
/>

---

## Trips by Day of Week

```sql trips_by_dow
select
    day_of_week,
    count(*)                        as trip_count,
    sum(total_amount)               as total_revenue,
    avg(fare_amount)                as avg_fare
from marts.fct_trips
group by day_of_week
order by trip_count desc
```

<BarChart
  data={trips_by_dow}
  x="day_of_week"
  y="trip_count"
  title="Trips by Day of Week"
  yFmt="#,##0"
/>

---

## Avg Trip Duration by Month

```sql duration_by_month
select
    date_trunc('month', pickup_date)    as month,
    avg(trip_duration_minutes)          as avg_duration_minutes,
    avg(trip_distance)                  as avg_distance_miles,
    count(*)                            as trip_count
from marts.fct_trips
group by 1
order by 1
```

<LineChart
  data={duration_by_month}
  x="month"
  y="avg_duration_minutes"
  title="Average Trip Duration by Month (minutes)"
  yFmt="#,##0.0"
/>

---

## Top 10 Busiest Days of the Year

```sql busiest_days
select
    date,
    total_trips,
    total_revenue,
    avg_fare,
    avg_trip_distance
from intermediate.int_revenue_daily
order by total_trips desc
limit 10
```

<DataTable
  data={busiest_days}
  title="Top 10 Busiest Days"
  fmt="#,##0"
/>
