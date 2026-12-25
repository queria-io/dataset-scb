-- 失業率が、失業者数÷労働力人口と、丸めの範囲で合う（15〜74 歳、年平均）
select u.period_start, r.value as rate, 100 * u.value / l.value as calculated
from {{ ref('observations') }} u
join {{ ref('observations') }} l using (period_start)
join {{ ref('observations') }} r using (period_start)
where u.series_id = 'TAB6514/ALÖS/O_DATA/1+2/tot15-74/000007V1'
  and l.series_id = 'TAB6514/IAKR/O_DATA/1+2/tot15-74/000007V1'
  and r.series_id = 'TAB6514/ALÖSP/O_DATA/1+2/tot15-74/000007V1'
  and not coalesce(abs(rate - calculated) <= 0.06, false)
