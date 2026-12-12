select amount, {{ amount_bucket('amount') }} as amount_bucket from {{ ref('bucket_cases') }}
