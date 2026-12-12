select us_state, count() as transactions, 100.0 * avg(target) as fraud_rate,
    uniqExact(customer_id) as unique_customers, uniqExact(merch) as unique_merchants,
    sum(amount) as total_amount, sumIf(amount, target = 1) as fraud_amount
from {{ ref('stg_transactions') }}
group by us_state
