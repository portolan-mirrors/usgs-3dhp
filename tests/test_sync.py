#!/usr/bin/env python3
"""Unit tests of the change detection in tools/sync.py, with no network.

- an unchanged listing reports nothing;
- a later fiscal year, or a re-issue of the same fiscal year under another
  date stamp, is a new release; an earlier one (FY25) is not;
- an ETag or size change, or an object that appears or disappears in the
  mirrored release, is a change;
- a WBD change is reported apart;
- tools/upstream.json records the release that tools/hydro.py names.

    python3 tests/test_sync.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import hydro  # noqa: E402
import sync  # noqa: E402

failures = []


def expect(cond: bool, msg: str) -> None:
    if not cond:
        failures.append(msg)
        print(f"FAIL  {msg}")


state = json.loads((ROOT / "tools" / "upstream.json").read_text())
expect(state["fiscal_year"] == hydro.FISCAL_YEAR and state["stamp"] == hydro.STAMP,
       "tools/upstream.json does not record the release in tools/hydro.py")
expect(any(k == hydro.release_zip(r) for k in state["objects"] for r in hydro.REGIONS),
       "tools/upstream.json lists no release zip")


def now_from_state(extra_dirs: list[str] = ()) -> dict:
    keys = list(state["objects"]) + [f"{hydro.GPKG_PREFIX}{d}x.zip" for d in extra_dirs]
    return {"releases": sync.releases([{"key": k} for k in keys]),
            "objects": copy.deepcopy(state["objects"]), "wbd": copy.deepcopy(state["wbd"])}


r = sync.compare(state, now_from_state())
expect(not r["changed"], f"an unchanged listing reported a change: {r}")

r = sync.compare(state, now_from_state(["3dhp_all_GPKG_FY25_CONUS_20250313/"]))
expect(not r["changed"], "an older fiscal year was reported as new")

nxt = f"FY{int(hydro.FISCAL_YEAR[2:]) + 1}"
r = sync.compare(state, now_from_state([f"3dhp_all_GPKG_{nxt}_CONUS_20270115/"]))
expect(r["new_releases"] == [f"3dhp_all_GPKG_{nxt}_CONUS_20270115/"], f"next FY not found: {r}")

r = sync.compare(state, now_from_state([f"3dhp_all_GPKG_{hydro.FISCAL_YEAR}_Alaska_20260401/"]))
expect(r["changed"] and r["new_releases"], "a re-issue of the same FY was not found")

now = now_from_state()
zip_key = hydro.release_zip("conus")
now["objects"][zip_key]["etag"] = "0" * 32 + "-9"
r = sync.compare(state, now)
expect(r["changed_objects"] == [zip_key], f"an ETag change was not found: {r}")

now = now_from_state()
now["objects"][zip_key]["size"] += 1
expect(sync.compare(state, now)["changed_objects"] == [zip_key], "a size change was not found")

now = now_from_state()
del now["objects"][zip_key]
expect(sync.compare(state, now)["changed_objects"] == [zip_key], "a removed object was not found")

now = now_from_state()
for k in now["wbd"]:
    now["wbd"][k]["etag"] = "f" * 32
r = sync.compare(state, now)
expect(r["changed"] and r["wbd_changed"] and not r["changed_objects"], f"WBD change: {r}")
expect("Rebuild by hand" in sync.report_md(r), "the issue body does not point at the rebuild")

if failures:
    raise SystemExit(1)
print("ok    sync change detection")
