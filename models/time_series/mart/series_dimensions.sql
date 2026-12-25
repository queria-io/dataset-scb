{# 系列の分類。codes の n 番目が、n 番目の分類の項目コード #}

with positions as (
    select table_id, series_id, unnest(codes) as code, generate_subscripts(codes, 1)::integer as position
    from {{ ref('stg_series') }}
)

select p.table_id, p.series_id, m.dimension, p.position, m.code, m.name
from positions p
join {{ ref('stg_members') }} m using (table_id, position, code)
order by p.table_id, m.dimension, m.name, p.series_id
