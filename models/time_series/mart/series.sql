{# 題名は、地域のほかの分類の項目名を並べたもの。単位は、値の種類（ContentsCode）の項目に付いている #}

with members as (
    select s.table_id, s.series_id, m.* exclude (table_id)
    from (
        select table_id, series_id, unnest(codes) as code, generate_subscripts(codes, 1)::integer as position
        from {{ ref('stg_series') }}
    ) s
    join {{ ref('stg_members') }} m using (table_id, position, code)
)

select
    members.table_id,
    members.series_id,
    string_agg(name, ', ' order by position) filter (where dimension_id != 'Region') as title,
    coalesce(any_value(name) filter (where dimension_id = 'Region'), 'Sweden') as area_name,
    coalesce(any_value(code) filter (where dimension_id = 'Region'), '00') as area_code,
    any_value(unit) filter (where dimension_id = 'ContentsCode') as unit,
    any_value(decimal_places) filter (where dimension_id = 'ContentsCode') as decimal_places,
    any_value(t.source_url) as source_url
from members
join {{ ref('stg_tables') }} t using (table_id)
group by members.table_id, members.series_id
order by members.table_id, members.series_id
