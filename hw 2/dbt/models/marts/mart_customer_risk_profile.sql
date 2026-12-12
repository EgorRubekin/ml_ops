select customer_id, count() as transactions,
    min(transaction_time) as first_transaction, max(transaction_time) as last_transaction,
    100.0 * avg(target) as fraud_rate, avg(amount) as avg_amount,
    case when avg(target) >= 0.1 then 'HIGH'
         when avg(target) >= 0.02 then 'MEDIUM' else 'LOW' end as risk_level
from {{ ref('stg_transactions') }}
group by customer_id
