select
    table_id,
    title,
    subject,
    case last_period[5:5] when '' then 'annual' when 'H' then 'half_yearly' when 'K' then 'quarterly' when 'M' then 'monthly' end as frequency,
    first_period,
    last_period,
    released_at::timestamptz at time zone 'UTC' as released_at,
    source_url
from {{ ref('raw_tables') }}
