select
    {{ dbt_date.now('UTC') }} as loaded_at,
    transaction_id,
    transaction_time,
    toDate(transaction_time) as transaction_date,
    toHour(transaction_time) as transaction_hour,
    toDayOfWeek(transaction_time) as weekday,
    UPPER(TRIM(us_state)) as us_state,
    TRIM(merch) as merch,
    TRIM(cat_id) as cat_id,
    toFloat64(amount) as amount,
    toUInt8(target) as target,
    {{ dbt_utils.generate_surrogate_key(['name_1', 'name_2', 'lat', 'lon']) }} as customer_id,
    {{ amount_bucket('amount') }} as amount_bucket
from {{ source('raw', 'transactions') }} final
where isFinite(amount)
  and amount >= 0
  and target in (0, 1)
