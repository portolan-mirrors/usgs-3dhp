#!/usr/bin/env python3
"""Layout, item-mirror and style gates for every collection.

1. The root links exactly the collections of tools/hydro.py LAYERS.
2. Every collection has item links (one item per GeoParquet file), so every
   collection MUST publish an `items.parquet` stac-geoparquet mirror with
   role `collection-mirror` (PORTO-FMT-040, PORTO-FMT-041), and no
   collection-level data asset. A single-file collection would expose its
   file as a collection-level `data` asset and no items instead
   (PORTO-CORE-017, rashid PTL-COL-001) and be exempt from the mirror; this
   catalog has none, and the gate encodes the exception anyway.
3. Each item matches tools/build_report.json: one per region or CONUS HUC2
   partition, with a `data` asset carrying file:size, file:checksum,
   table:row_count and proj:code, and the row counts add up to the
   collection's table:row_count.
4. Each collection has one PMTiles link with layers, exactly one default
   style and a thumbnail; every `match` value of every style occurs in the
   data, as tools/build_data.py measured it.
5. Every table:columns entry has a description.
6. With LAYOUT_DATA_DIR set to a local build, items.parquet has one row per
   item and the stac-geoparquet columns stac_version, assets, bbox and
   geometry, and every local data file matches its recorded checksum.

    python3 tests/test_layout.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "catalog"
sys.path.insert(0, str(ROOT / "tools"))

import hydro  # noqa: E402

failures = []


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL  {msg}")


def multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


report = json.loads((ROOT / "tools" / "build_report.json").read_text())
root = json.loads((CAT / "catalog.json").read_text())
children = [link["href"] for link in root["links"] if link["rel"] == "child"]
expected = [f"./{s}/collection.json" for s in hydro.LAYERS]
if children != expected:
    fail(f"root child links {children} are not {expected}")

data_dir = os.environ.get("LAYOUT_DATA_DIR")
local = Path(data_dir).resolve() if data_dir else None


def style_classes(style: dict) -> list:
    out = []
    for layer in style["layers"]:
        for key in ("fill-color", "circle-color", "line-color"):
            expr = layer.get("paint", {}).get(key)
            if isinstance(expr, list) and expr and expr[0] == "match" and expr[1] != ["get", "workunitid"]:
                out += [(expr[1][1], expr[i]) for i in range(2, len(expr) - 1, 2)]
    return out


def present(slug: str) -> set:
    vals = set()
    for region in hydro.REGIONS:
        for code in report[region][slug]["profile"].get("featuretype", {}):
            c = int(code)
            table = (hydro.FLOWLINE_TYPES if slug == "flowlines" else hydro.WATERBODY_TYPES
                     if slug == "waterbodies" else hydro.HYDROLOCATION_TYPES)
            vals |= {("featuretype", c), ("featuretypelabel", table[c][0])}
    return vals


def check_local(slug: str, rel: str, asset: dict) -> None:
    if local is None:
        return
    path = local / slug / rel.removeprefix("./")
    if not path.exists():
        fail(f"{slug}: {rel} is not in {local}")
    elif multihash(path) != asset.get("file:checksum"):
        fail(f"{slug}: {rel} does not match its file:checksum")


for slug, href in zip(hydro.LAYERS, expected):
    cpath = (CAT / href).resolve()
    if not cpath.exists():
        fail(f"{slug}: no collection.json")
        continue
    coll = json.loads(cpath.read_text())
    assets = coll["assets"]
    items = [link for link in coll["links"] if link["rel"] == "item"]
    data = [k for k, a in assets.items() if "data" in a.get("roles", [])]
    if items:
        mirror = [a for a in assets.values() if "collection-mirror" in a.get("roles", [])]
        if len(mirror) != 1 or mirror[0].get("href") != "./items.parquet":
            fail(f"{slug}: has {len(items)} items but no items.parquet collection-mirror asset")
        elif mirror[0].get("type") != "application/vnd.apache.parquet":
            fail(f"{slug}: items.parquet has type {mirror[0].get('type')}")
        if data:
            fail(f"{slug}: has items and also collection-level data assets {data}")
    elif len(data) != 1:
        fail(f"{slug}: a single-file collection needs exactly one collection-level data asset")
    want = sorted(hydro.item_id(r, p) for r in hydro.REGIONS
                  for p in (report[r][slug].get("partitions") or [None]))
    got = sorted(Path(link["href"]).stem for link in items)
    if got != want:
        fail(f"{slug}: items {got} are not the built files {want}")
    total = 0
    for link in items:
        ipath = (cpath.parent / link["href"]).resolve()
        if not ipath.exists():
            fail(f"{slug}: item link {link['href']} has no file")
            continue
        item = json.loads(ipath.read_text())
        if item.get("collection") != slug or item["id"] != ipath.stem:
            fail(f"{ipath}: id or collection is wrong")
        a = item["assets"].get("data", {})
        for k in ("file:size", "file:checksum", "table:row_count", "proj:code"):
            if k not in a:
                fail(f"{ipath}: data asset lacks {k}")
        total += a.get("table:row_count", 0)
        check_local(slug, f"{item['id']}/{a.get('href', '').removeprefix('./')}", a)
    if total != coll.get("table:row_count"):
        fail(f"{slug}: item rows add up to {total}, table:row_count is {coll.get('table:row_count')}")

    pm = [link for link in coll["links"] if link["rel"] == "pmtiles"]
    if len(pm) != 1 or not pm[0].get("pmtiles:layers"):
        fail(f"{slug}: needs one rel:pmtiles link with pmtiles:layers")
    check_local(slug, assets["pmtiles"]["href"], assets["pmtiles"])
    styles = [a for a in assets.values() if "style" in a.get("roles", [])]
    if sum("default" in a["roles"] for a in styles) != 1:
        fail(f"{slug}: needs exactly one default style")
    have = present(slug)
    for a in styles:
        style = json.loads((cpath.parent / a["href"]).read_text())
        for key, val in style_classes(style):
            if (key, val) not in have:
                fail(f"{slug}: style {a['href']} matches {key} = {val!r}, which the data lacks")
    if "thumbnail" not in assets:
        fail(f"{slug}: no thumbnail")
    for col in coll.get("table:columns", []):
        if not col.get("description"):
            fail(f"{slug}: column {col['name']} has no description")
    if local is not None:
        index = local / slug / "items.parquet"
        if not index.exists():
            fail(f"{slug}: no items.parquet in {local}")
        else:
            import pyarrow.parquet as pq
            t = pq.read_table(index)
            for c in ("stac_version", "assets", "bbox", "geometry"):
                if c not in t.column_names:
                    fail(f"{slug}: items.parquet lacks {c}")
            if t.num_rows != len(items):
                fail(f"{slug}: items.parquet has {t.num_rows} rows for {len(items)} items")
            mirror = assets.get("items", {})
            if multihash(index) != mirror.get("file:checksum"):
                fail(f"{slug}: items.parquet does not match its file:checksum")

if failures:
    print(f"{len(failures)} layout failure(s)")
    raise SystemExit(1)
print(f"ok    layout of {len(expected)} collections")
