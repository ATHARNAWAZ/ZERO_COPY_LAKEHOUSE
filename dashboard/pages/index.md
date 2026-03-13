---
title: Revenue Overview 2023
---

# NYC Yellow Taxi — Revenue Overview 2023

Zero-Copy Analytics Lakehouse · Data refreshed from DuckDB · No warehouse cost

```sql total_stats
select
    sum(total_amount)                               as total_revenue,
    count(*)                                        as total_trips,
    avg(fare_amount)                                as avg_fare,
    avg(tip_amount)                                 as avg_tip,
    avg(trip_distance)                              as avg_distance
from marts.fct_trips
```

<BigValue
  data={total_stats}
  value="total_revenue"
  title="Total Revenue 2023"
  fmt="$#,##0.00"
/>

<BigValue
  data={total_stats}
  value="total_trips"
  title="Total Trips 2023"
  fmt="#,##0"
/>

<BigValue
  data={total_stats}
  value="avg_fare"
  title="Avg Fare Per Trip"
  fmt="$#,##0.00"
/>

<BigValue
  data={total_stats}
  value="avg_tip"
  title="Avg Tip Per Trip"
  fmt="$#,##0.00"
/>

---

## Daily Revenue Trend

```sql daily_revenue
select
    date,
    total_revenue,
    total_trips,
    avg_fare
from intermediate.int_revenue_daily
order by date
```

<LineChart
  data={daily_revenue}
  x="date"
  y="total_revenue"
  title="Daily Revenue — Full Year 2023"
  yFmt="$#,##0"
  labels=true
/>

---

## Revenue by Payment Type

```sql revenue_by_payment
select
    case payment_type
        when 1 then 'Credit Card'
        when 2 then 'Cash'
        when 3 then 'No Charge'
        when 4 then 'Dispute'
        when 5 then 'Unknown'
        when 6 then 'Voided'
        else 'Other'
    end                             as payment_method,
    count(*)                        as trip_count,
    sum(total_amount)               as total_revenue,
    avg(fare_amount)                as avg_fare
from marts.fct_trips
group by payment_type
order by trip_count desc
```

<BarChart
  data={revenue_by_payment}
  x="payment_method"
  y="total_revenue"
  title="Revenue by Payment Type"
  yFmt="$#,##0"
  swapXY=false
/>

---

## Revenue by Borough

```sql revenue_by_borough
select
    pickup_borough                  as borough,
    count(*)                        as trip_count,
    sum(total_amount)               as total_revenue,
    avg(fare_amount)                as avg_fare,
    avg(trip_distance)              as avg_distance
from marts.fct_trips
where pickup_borough is not null
group by pickup_borough
order by total_revenue desc
```

<BarChart
  data={revenue_by_borough}
  x="borough"
  y="total_revenue"
  title="Total Revenue by Borough"
  yFmt="$#,##0"
/>

<DataTable data={revenue_by_borough} fmt="$#,##0" />
