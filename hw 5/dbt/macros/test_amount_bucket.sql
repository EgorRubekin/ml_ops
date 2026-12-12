{% test bucket_boundaries(model) %}
    select * from (
        select {{ amount_bucket('99.99') }} as a,
               {{ amount_bucket('100') }} as b,
               {{ amount_bucket('499.99') }} as c,
               {{ amount_bucket('500') }} as d
    ) where a != 'SMALL' or b != 'MEDIUM' or c != 'MEDIUM' or d != 'LARGE'
{% endtest %}
