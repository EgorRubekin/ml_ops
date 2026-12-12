select *
from (select sum(transactions) as n from {{ ref('mart_fraud_by_category') }})
where n != (select count() from {{ ref('stg_transactions') }})
