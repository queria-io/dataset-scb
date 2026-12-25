-- 県の人口の合計が、全国の人口と一致する。2025 年からは秘匿のための乱数が入るので、0.01% までの差を許す
select o.period_start, sum(value) filter (where area_code != '00') as counties, any_value(value) filter (where area_code = '00') as country
from {{ ref('observations') }} o
join {{ ref('series') }} s using (series_id)
where s.table_id = 'TAB628' and s.title = 'total, Population' and len(area_code) = 2
group by all
having country is null or abs(counties - country) > 0.0001 * country
