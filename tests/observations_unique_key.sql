-- 1 行が 1 系列の 1 時期
select series_id, period_start from {{ ref('observations') }} group by all having count(*) > 1
