{# 値。表と系列に絞り込んで読むことが多いので、その順に並べる #}

select o.*, t.source_url
from {{ ref('stg_observations') }} o
join {{ ref('stg_tables') }} t using (table_id)
order by o.table_id, o.series_id, o.period_start
