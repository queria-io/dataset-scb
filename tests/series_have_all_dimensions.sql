-- どの系列にも、表の分類がすべてそろっている
select s.series_id
from {{ ref('stg_series') }} s
join (select table_id, max(position) as n from {{ ref('stg_members') }} group by all) t using (table_id)
left join (select series_id, count(*) as found from {{ ref('series_dimensions') }} group by all) d using (series_id)
where found is distinct from n or len(s.codes) != n
