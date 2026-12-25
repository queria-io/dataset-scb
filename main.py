"""スウェーデン統計局（SCB）のデータパイプライン。

1. scb: 統計データベースの API から統計表を取得し、形をそろえて data/ に書く
2. dbt: dbt ビルド
"""

import logging
from pathlib import Path

from dbt.cli.main import dbtRunner

from pipelines import scb

logging.basicConfig(level=logging.INFO, format="%(message)s")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def fetch():
    scb.fetch_all(Path("data"))


def main():
    fetch()
    dbt_build()


if __name__ == "__main__":
    main()
