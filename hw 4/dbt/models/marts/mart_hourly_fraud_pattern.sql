select weekday, transaction_hour, count() as transactions,
    sum(target) as fraud_count, 100.0 * avg(target) as fraud_rate,
    sum(amount) as total_amount
from {{ ref('stg_transactions') }}
group by weekday, transaction_hour
