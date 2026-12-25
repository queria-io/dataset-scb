-- 表の値が、スウェーデン統計局が公表した値と一致する。結果が 0 行なら成功。
-- 後から改定されない値だけを入れる。
with published (label, source_url, expected, actual) as (
    values
    (
        '人口 2025 年 12 月 31 日',
        'https://www.statistikdatabasen.scb.se/goto/en/ssd/BefUtvKon1749',
        10605529,
        (select value from {{ ref('observations') }} where series_id = 'TAB4365/1+2/000000LV' and reference_period = '2025')
    ),
    (
        '消費者物価指数の前年同月比 2026 年 11 月（%）',
        'https://www.scb.se/PR0101-en',
        1.9,
        (select value from {{ ref('observations') }} where series_id = 'TAB6598/00/00000805' and reference_period = '2026M11')
    )
)

select label, source_url, expected, actual
from published
where actual is distinct from expected
