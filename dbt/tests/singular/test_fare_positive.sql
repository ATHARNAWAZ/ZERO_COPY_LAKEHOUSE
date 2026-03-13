-- Singular test: ensures all fct_trips rows have a positive fare_amount.
-- Fails if any row has fare_amount <= 0.

select
    trip_id,
    fare_amount
from {{ ref('fct_trips') }}
where fare_amount <= 0
