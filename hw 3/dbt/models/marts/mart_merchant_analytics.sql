select merch, count() as transactions, sum(amount) as turnover,
    100.0 * avg(target) as fraud_rate,
    toUInt8(count() >= 30 and avg(target) >= 0.05) as suspicious
from {{ ref('stg_transactions') }}
group by merch
