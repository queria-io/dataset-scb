{# 時期の書き方は 2026（年）、2026H1（半年）、2026K3（四半期）、2026M07（月）の 4 つ #}

select
    table_id,
    series_id,
    case period[5:5]
        when '' then make_date(period::integer, 1, 1)
        when 'H' then make_date(period[1:4]::integer, period[6:]::integer * 6 - 5, 1)
        when 'K' then make_date(period[1:4]::integer, period[6:]::integer * 3 - 2, 1)
        when 'M' then make_date(period[1:4]::integer, period[6:]::integer, 1)
    end as period_start,
    period as reference_period,
    value::double as value,
    status as status_code
from {{ ref('raw_observations') }}
