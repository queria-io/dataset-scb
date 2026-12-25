{# 系列 ID は「表 ID/1 番目の分類のコード/2 番目の分類のコード/…」 #}

select distinct
    table_id,
    series_id,
    string_split(series_id, '/')[2:] as codes
from {{ ref('raw_observations') }}
