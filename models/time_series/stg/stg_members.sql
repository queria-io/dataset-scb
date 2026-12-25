{# 「01 Stockholm county」のように、項目名の先頭にもコードが付いている統計表がある #}

select
    table_id,
    position::integer as position,
    dimension_id,
    dimension,
    code,
    case when starts_with(name, code || ' ') then name[len(code) + 2:] else name end as name,
    nullif(unit, '') as unit,
    decimal_places::integer as decimal_places
from {{ ref('raw_members') }}
