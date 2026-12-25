-- 1 行が 1 系列の 1 つの分類
select series_id, dimension from {{ ref('series_dimensions') }} group by all having count(*) > 1
