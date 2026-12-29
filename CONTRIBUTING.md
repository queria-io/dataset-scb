# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
uv run python -c "import main; main.fetch()"
uv run dbt build --profiles-dir ci   # 公開しないビルド
scripts/build.sh                     # ビルドして Queria に公開する
```

取得には 5〜10 分かかります。要求は 10 秒に 10 回、1 回に 10 万値までに抑えています。毎週、すべての統計表を取り直します。

統計表を足すときは、`pipelines/scb.py` の `TABLES` に API の表 ID（例は `TAB6598`）と、表のページの URL に付く名前（例は `KPI2020COICOPM`）を足し、README.md と `datapackage.json` の説明も直します。周期が `stg_tables.sql` に無い統計表では、`tests/tables_are_complete.sql` が失敗します。
