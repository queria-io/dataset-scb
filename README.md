# スウェーデン統計局の人口・雇用・物価・GDP 統計

スウェーデン統計局（Statistics Sweden、SCB）が公表する統計のうち、主要な 44 の統計表です。月・四半期・半年・年の値を、全国・県・市町村などの地域ごとに持ちます。

| テーブル | 内容 |
| --- | --- |
| `time_series.observations` | 系列×時期の値 |
| `time_series.series` | 系列の一覧（題名、地域、単位） |
| `time_series.series_dimensions` | 系列ごとの分類（性別、年齢、産業、品目など） |
| `time_series.tables` | 統計表の一覧 |
| `time_series.notes` | 統計表の注記 |

収録している統計表:

| 分野 | 統計表 |
| --- | --- |
| 人口 | `TAB4365`（1749 年からの人口と増減）、`TAB5890`・`TAB6667`（年齢別）、`TAB6574`（市町村の年齢別）、`TAB628`（人口密度と面積）、`TAB4161`・`TAB694`（将来推計）、`TAB1617`・`TAB6641`（出生地域別の移民） |
| 出生・死亡 | `TAB4805`（合計特殊出生率）、`TAB4376`（出生・死亡など、1749 年から）、`TAB2542`（生命表） |
| 雇用 | `TAB6387`（労働力調査、月）、`TAB6516`（四半期）、`TAB6514`（年）、`TAB2923`・`TAB2922`（県別）、`TAB5663`（市町村別） |
| 物価 | `TAB6598`（消費者物価指数、品目別）、`TAB7052`（年平均）、`TAB6590`（金利を固定した消費者物価指数）、`TAB6594`（EU 基準の消費者物価指数） |
| GDP | `TAB3102`・`TAB4553`（支出側、四半期）、`TAB3610`（支出側、年）、`TAB3112`（産業別、四半期）、`TAB5616`（産業別、年）、`TAB6728`（1 人あたり）、`TAB3138`（県別）、`TAB3143`（市町村別） |
| 所得 | `TAB1121`（ジニ係数、相対的貧困率など）、`TAB3463`（世帯の可処分所得） |
| 住宅 | `TAB824`（住宅数）、`TAB1149`・`TAB1150`（住宅価格指数）、`TAB1166`（売買の件数と価格）、`TAB4590`（家賃）、`TAB2538`（完成戸数） |
| 産業・貿易 | `TAB5391`（輸出入、月）、`TAB3195`（相手国別）、`TAB3948`（小売）、`TAB1872`（鉱工業生産）、`TAB4310`（家庭の電気料金）、`TAB5794`（研究開発費） |

## 出典と利用条件

- 出典: Statistics Sweden（SCB）。各行の `source_url` が統計表のページです
- ライセンス: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。[配布元の説明](https://www.scb.se/en/services/open-data-api/)
- 統計表ごとに違うファイルの形を 1 つにそろえています。値は変えていません
- 市町村より細かい統計地区（DeSO・RegSO）の値は収録していません

## 使い方

消費者物価指数（総合）の前年同月比（%）:

```sql
SELECT a.period_start, round(100 * (a.value / b.value - 1), 1) AS change
FROM scb.time_series.observations a
JOIN scb.time_series.observations b
  ON b.series_id = a.series_id AND b.period_start = a.period_start - INTERVAL 1 YEAR
WHERE a.series_id = 'TAB6598/00/0000080H' AND b.series_id = 'TAB6598/00/0000080H'
ORDER BY a.period_start;
```

失業率（15〜74 歳、年平均）:

```sql
SELECT period_start, value
FROM scb.time_series.observations
WHERE table_id = 'TAB6514' AND series_id = 'TAB6514/ALÖSP/O_DATA/1+2/tot15-74/000007V1'
ORDER BY period_start;
```

人口の多い市町村:

```sql
SELECT s.area_code, s.area_name, o.value AS population
FROM scb.time_series.series s
JOIN scb.time_series.observations o USING (table_id, series_id)
WHERE s.table_id = 'TAB628' AND s.title = 'total, Population' AND length(s.area_code) = 4
QUALIFY o.period_start = max(o.period_start) OVER ()
ORDER BY population DESC
LIMIT 10;
```

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
