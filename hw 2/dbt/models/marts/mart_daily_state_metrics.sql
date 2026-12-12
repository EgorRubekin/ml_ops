select transaction_date, us_state,
    count() as transactions, sum(amount) as total_amount, avg(amount) as avg_amount,
    quantileExact(0.95)(amount) as p95_amount,
    avg(toUInt8(amount_bucket = 'LARGE')) as large_share
from {{ ref('stg_transactions') }}
group by transaction_date, us_state
