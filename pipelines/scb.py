"""スウェーデン統計局（SCB）の統計データベースから統計表を取得する。

API は PxWebApi 2.0。表 1 つにつき、分類の項目と注記（metadata）と、値（data）を取る。

- 値は JSON-stat 2.0。分類の項目の組み合わせの順に並んだ 1 本の配列で返る
- 1 回に取れる値の数に上限があるので、項目の最も多い分類で分けて取る
- 系列に ID が無いので、表 ID と、時期のほかの分類の項目コードを「/」でつないで ID にする
"""

import csv
import json
import logging
import re
import time
from collections.abc import Iterator
from itertools import batched, product
from math import prod
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request

import duckdb

from shared.fetch import request, write_atomic

logger = logging.getLogger("pipelines")

ROOT = "https://statistikdatabasen.scb.se/api/v2"
# 統計表のページ。最後に表の名前が付く
PAGES = "https://www.statistikdatabasen.scb.se/goto/en/ssd"
USER_AGENT = "dataset-scb"
# 1 回に取る値の数。配布元の案内にある上限
MAX_VALUES = 100_000
# 要求の間隔（秒）。配布元の案内にある上限は 10 秒に 10 回
INTERVAL = 1.1
# 配布元は、ある表にも一時的に 404 や 500 を返し、すぐ後の同じ要求には答えることがある。
# 長く待つより回数を増やすほうが通るので、短い間隔（秒）で繰り返す
ATTEMPTS = 10
RETRY_WAIT = 5

# 収録する表。キーは API の表 ID、値は表のページの URL に付く名前（API の応答には無い）
TABLES = {
    "TAB4365": "BefUtvKon1749",
    "TAB5890": "BefolkningR1860N",
    "TAB6667": "BefolkningR1860NCKM",
    "TAB6574": "FolkmDesoAldKon",
    "TAB628": "BefArealTathetKon",
    "TAB694": "BefProgOsiktNetN",
    "TAB4161": "BefPrognosOversiktN",
    "TAB4805": "FruktsamhetSum",
    "TAB4376": "LevandeFodda",
    "TAB2542": "LivslangdEttariga",
    "TAB1617": "ImmiEmiFod",
    "TAB6641": "ImmiEmiFodCKM",
    "TAB6387": "AKURLBefM",
    "TAB6516": "AKURLBefK",
    "TAB6514": "AKURLBefAr",
    "TAB2923": "NAKUBefolkningLK",
    "TAB2922": "NAKUBefolkningLAr",
    "TAB5663": "NTAM0210C",
    "TAB6598": "KPI2020COICOPM",
    "TAB6590": "KPIF2020",
    "TAB6594": "HIKP2025",
    "TAB7052": "KPI2020Amed",
    "TAB3102": "NR0103ENS2010T01Kv",
    "TAB4553": "NR0103ENS2010T10SKv",
    "TAB3610": "NR0103ENS2010T01NA",
    "TAB3112": "NR0103ENS2010T06Kv",
    "TAB5616": "NR0103ENS2010T06NA",
    "TAB6728": "NR0103ENS2010BNPCapA",
    "TAB3138": "NR0105ENS2010T01A",
    "TAB3143": "NR0105ENS2010T06A",
    "TAB1121": "TabVX1DispInkN",
    "TAB3463": "NR0105ENS2010T02B",
    "TAB824": "BO0104T04",
    "TAB1149": "FastpiPSRegAr",
    "TAB1150": "FastpiPSRegKv",
    "TAB1166": "FastprisPSRegAr",
    "TAB4590": "BO0406Tab01",
    "TAB2538": "LghReHustypAr",
    "TAB5391": "ImportExportSnabbM",
    "TAB3195": "OImpExpLandTotAr",
    "TAB3948": "DetOms07N",
    "TAB1872": "IPI2010KedjM",
    "TAB4310": "SSDHalvarElHus",
    "TAB5794": "FoUuSvutg",
}

# 市町村より細かい統計地区（DeSO・RegSO）のコード。例は 0114A0010、0114R001
SMALL_AREA = re.compile(r"\d{4}([A-C]\d{4}|R\d{3})")


def call(path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body else None
    headers = {"User-Agent": USER_AGENT, "Content-Type": "application/json"}
    req = Request(f"{ROOT}/{path}", data=data, headers=headers)
    for attempt in range(1, ATTEMPTS + 1):
        time.sleep(INTERVAL)
        try:
            return json.loads(request(req, lambda r: r.read(), timeout=120))
        except HTTPError as error:
            if error.code not in (404, 500) or attempt == ATTEMPTS:
                raise
            logger.warning("attempt %d: %s (%s)", attempt, req.full_url, error)
            time.sleep(RETRY_WAIT)
    raise AssertionError("unreachable")


def clean(text: str) -> str:
    return " ".join(text.split())


def codes(variable: dict) -> list[str]:
    """項目コードを、配布元の順に並べたもの。"""
    index = variable["category"]["index"]
    return [code for code in sorted(index, key=index.get) if not SMALL_AREA.match(code)]


def time_id(meta: dict) -> str:
    return meta["role"]["time"][0]


def dimension_ids(meta: dict) -> list[str]:
    """時期のほかの分類。"""
    return [name for name in meta["id"] if name != time_id(meta)]


def table_row(table_id: str, meta: dict) -> dict:
    periods = codes(meta["dimension"][time_id(meta)])
    return {
        "table_id": table_id,
        "title": clean(meta["label"]),
        "subject": meta["extension"]["px"]["subject-area"],
        "first_period": min(periods),
        "last_period": max(periods),
        "released_at": meta["updated"],
        "source_url": f"{PAGES}/{TABLES[table_id]}",
    }


def member_rows(table_id: str, meta: dict) -> list[dict]:
    return [
        {
            "table_id": table_id,
            "position": position,
            "dimension_id": name,
            "dimension": clean(variable["label"]),
            "code": code,
            "name": clean(variable["category"]["label"][code]),
            "unit": clean(variable["category"].get("unit", {}).get(code, {}).get("base", "")),
            "decimal_places": variable["category"].get("unit", {}).get(code, {}).get("decimals"),
        }
        for position, name in enumerate(dimension_ids(meta), 1)
        for variable in [meta["dimension"][name]]
        for code in codes(variable)
    ]


def note_rows(table_id: str, meta: dict) -> list[dict]:
    """表・分類・項目に付いた注記。中身が「X」だけの注記は捨てる。"""
    variables = [(clean(meta["dimension"][name]["label"]), meta["dimension"][name]) for name in meta["id"]]
    notes = [
        *((None, None, note) for note in meta.get("note", [])),
        *((label, None, note) for label, variable in variables for note in variable.get("note", [])),
        *(
            (label, code, note)
            for label, variable in variables
            for code, items in variable["category"].get("note", {}).items()
            if not SMALL_AREA.match(code)
            for note in items
        ),
    ]
    kept = [(dimension, code, note.strip()) for dimension, code, note in notes if note.strip() != "X"]
    return [
        {"table_id": table_id, "note_id": n, "dimension": dimension, "code": code, "note": note}
        for n, (dimension, code, note) in enumerate(kept, 1)
    ]


def selections(meta: dict) -> Iterator[dict[str, list[str]]]:
    """1 回の上限に収まる項目の組。"""
    members = {name: codes(meta["dimension"][name]) for name in meta["id"]}
    widest = max(members, key=lambda name: len(members[name]))
    others = prod(len(m) for name, m in members.items() if name != widest)
    for part in batched(members[widest], max(1, MAX_VALUES // others)):
        yield {**members, widest: list(part)}


def value_rows(table_id: str, meta: dict) -> Iterator[tuple]:
    for selected in selections(meta):
        body = {"selection": [{"variableCode": name, "valueCodes": m} for name, m in selected.items()]}
        data = call(f"tables/{table_id}/data?lang=en&outputFormat=json-stat2", body)
        # 返る項目の順は、頼んだ順ではなく応答の index が決める
        members = [codes(data["dimension"][name]) for name in data["id"]]
        if len(data["value"]) != prod(len(m) for m in selected.values()):
            raise ValueError(f"{table_id}: 値の数が頼んだ数と違う")
        status = data.get("status") or {}
        for n, (value, combination) in enumerate(zip(data["value"], product(*members), strict=True)):
            row = dict(zip(data["id"], combination))
            series_id = "/".join([table_id, *(row[name] for name in dimension_ids(meta))])
            yield table_id, series_id, row[time_id(meta)], value, status.get(str(n))


def write_values(table_id: str, meta: dict, out: Path) -> int:
    path = out / "downloads" / f"{table_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["table_id", "series_id", "period", "value", "status"])
        writer.writerows(value_rows(table_id, meta))
    with duckdb.connect() as con:
        count = con.execute(f"""
            copy (select * from read_csv('{path}', header = true, all_varchar = true, delim = ',', quote = '"'))
            to '{out}/observations/{table_id}.parquet' (compression zstd)
        """).fetchone()[0]
    path.unlink()
    return count


def fetch_table(table_id: str, out: Path) -> dict:
    meta = call(f"tables/{table_id}/metadata?lang=en")
    # ほかの機関の統計表は、利用条件が別
    if meta["source"] != "Statistics Sweden":
        raise ValueError(f"{table_id}: 出典が Statistics Sweden ではない ({meta['source']})")
    logger.info("%s: %d values", table_id, write_values(table_id, meta, out))
    return meta


def write_rows(path: Path, rows: list[dict]) -> None:
    write_atomic(path, "\n".join(json.dumps(row, ensure_ascii=False) for row in rows))


def fetch_all(out: Path) -> None:
    for name in ("downloads", "observations"):
        (out / name).mkdir(parents=True, exist_ok=True)
    # 収録をやめた表の値が残らないようにする
    for old in (out / "observations").glob("*.parquet"):
        old.unlink()
    metas = {table_id: fetch_table(table_id, out) for table_id in TABLES}
    write_rows(out / "tables.ndjson", [table_row(t, m) for t, m in metas.items()])
    write_rows(out / "members.ndjson", [row for t, m in metas.items() for row in member_rows(t, m)])
    write_rows(out / "notes.ndjson", [row for t, m in metas.items() for row in note_rows(t, m)])
