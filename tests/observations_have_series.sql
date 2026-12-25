-- 値の系列は系列の一覧に必ずあり、値が無い行には理由の印がある
select distinct series_id from {{ ref('observations') }}
where series_id not in (select series_id from {{ ref('series') }}) or (value is null and status_code is null)
