#!/usr/bin/env python3
"""Check the USGS bucket for a new 3DHP release or a changed object.

    python3 tools/sync.py                 # report; exit 0 unchanged, 10 changed
    python3 tools/sync.py --json out.json # also write the findings as JSON
    python3 tools/sync.py --write-state   # record the listing, right after tools/fetch.py

One anonymous ListObjectsV2 request per prefix (HTTPS, no credentials) over
s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/ (19 objects) and the
WBD national GeoPackage prefix. The listing is compared with
tools/upstream.json, which records the ETag, size and LastModified of every
object of the mirrored release, and of the WBD zip:

- new release: a release directory (3dhp_all_GPKG_<FY>_<Region>_<YYYYMMDD>/)
  whose fiscal year is later than hydro.FISCAL_YEAR, or of the same fiscal
  year with another date stamp (a re-issue);
- changed: an object of the mirrored release whose ETag or size moved, or
  that appeared or disappeared;
- wbd: the WBD zip changed (the huc2/huc12 columns may then move).

USGS publishes one release a year at the start of the fiscal year
(October), so the weekly workflow (.github/workflows/sync.yml) usually finds
nothing. A rebuild needs about 24 GB of zips, 70 GB of unzipped GeoPackage and
40 GB of output, more than a GitHub-hosted runner's 14 GB disk, so on a change
the workflow opens (or comments on) one issue and a maintainer rebuilds by
hand (AGENTS.md, "Rebuild by hand").
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hydro  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "tools" / "upstream.json"
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"
UA = {"User-Agent": "portolan-mirror-sync (+https://github.com/portolan-mirrors/usgs-3dhp)"}
RELEASE = re.compile(r"3dhp_all_GPKG_(FY\d{2})_([A-Za-z]+)_(\d{8})/")


def list_prefix(prefix: str) -> list[dict]:
    """Every object under prefix: key, size, etag (quotes stripped), last_modified."""
    out, token = [], None
    while True:
        params = {"list-type": "2", "prefix": prefix}
        if token:
            params["continuation-token"] = token
        url = f"{hydro.HTTPS}/?{urllib.parse.urlencode(params)}"
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                    root = ET.fromstring(r.read())
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(5 * 2 ** attempt)
        for c in root.iter(f"{NS}Contents"):
            key = c.findtext(f"{NS}Key")
            if key.endswith("/"):
                continue
            out.append({"key": key, "size": int(c.findtext(f"{NS}Size")),
                        "etag": c.findtext(f"{NS}ETag").strip('"'),
                        "last_modified": c.findtext(f"{NS}LastModified")})
        if root.findtext(f"{NS}IsTruncated") != "true":
            return out
        token = root.findtext(f"{NS}NextContinuationToken")


def releases(objects: list[dict]) -> dict[str, dict]:
    """Release directory -> {fiscal_year, region, stamp}."""
    out = {}
    for o in objects:
        m = RELEASE.search(o["key"])
        if m:
            out[m.group(0)] = {"fiscal_year": m.group(1), "region": m.group(2), "stamp": m.group(3)}
    return out


def fy(label: str) -> int:
    return int(label[2:])


def current_dirs() -> set[str]:
    return {hydro.release_dir(r)[len(hydro.GPKG_PREFIX):] for r in hydro.REGIONS}


def snapshot() -> dict:
    gpkg = list_prefix(hydro.GPKG_PREFIX)
    mine = current_dirs()
    objects = {o["key"]: {k: o[k] for k in ("etag", "size", "last_modified")}
               for o in gpkg if RELEASE.search(o["key"]) and RELEASE.search(o["key"]).group(0) in mine}
    wbd = {o["key"]: {k: o[k] for k in ("etag", "size", "last_modified")}
           for o in list_prefix(hydro.WBD_PREFIX) if o["key"] == hydro.WBD_ZIP}
    return {"releases": releases(gpkg), "objects": objects, "wbd": wbd}


def compare(state: dict, now: dict) -> dict:
    mine = current_dirs()
    new = sorted(d for d, r in now["releases"].items()
                 if d not in mine and (fy(r["fiscal_year"]) > fy(hydro.FISCAL_YEAR)
                                       or (r["fiscal_year"] == hydro.FISCAL_YEAR
                                           and r["stamp"] != hydro.STAMP)))
    old, cur = state.get("objects", {}), now["objects"]
    changed = sorted(k for k in set(old) | set(cur)
                     if (old.get(k) or {}).get("etag") != (cur.get(k) or {}).get("etag")
                     or (old.get(k) or {}).get("size") != (cur.get(k) or {}).get("size"))
    wbd = sorted(k for k in set(state.get("wbd", {})) | set(now["wbd"])
                 if (state.get("wbd", {}).get(k) or {}).get("etag") != (now["wbd"].get(k) or {}).get("etag"))
    return {"mirrored": {"fiscal_year": hydro.FISCAL_YEAR, "stamp": hydro.STAMP, "doi": hydro.DOI},
            "new_releases": new, "changed_objects": changed, "wbd_changed": wbd,
            "changed": bool(new or changed or wbd)}


def report_md(found: dict) -> str:
    lines = [f"The weekly check of `s3://{hydro.BUCKET}/{hydro.GPKG_PREFIX}` found a change. "
             f"This mirror holds {hydro.FISCAL_YEAR} (stamp {hydro.STAMP}, "
             f"[doi:{hydro.DOI}]({hydro.DOI_URL})).", ""]
    if found["new_releases"]:
        lines += ["New release directories:", ""] + [f"- `{d}`" for d in found["new_releases"]] + [""]
    if found["changed_objects"]:
        lines += ["Objects of the mirrored release whose ETag or size changed, or that appeared "
                  "or disappeared:", ""] + [f"- `{k}`" for k in found["changed_objects"]] + [""]
    if found["wbd_changed"]:
        lines += ["The WBD national GeoPackage changed (the `huc2` and `huc12` columns may "
                  "move):", ""] + [f"- `{k}`" for k in found["wbd_changed"]] + [""]
    lines += ["A rebuild does not fit on a GitHub-hosted runner. Rebuild by hand: see "
              "\"Rebuild by hand\" and \"A new fiscal year\" in AGENTS.md. Its steps run "
              "`python3 tools/sync.py --write-state` right after `tools/fetch.py`, so "
              "`tools/upstream.json` records the objects the rebuild used; commit it with "
              "the rebuilt metadata."]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", type=Path, help="write the findings here")
    ap.add_argument("--markdown", type=Path, help="write an issue body here when something changed")
    ap.add_argument("--write-state", action="store_true", help="record the current listing")
    args = ap.parse_args()
    now = snapshot()
    if args.write_state:
        missing = current_dirs() - set(now["releases"])
        if missing:
            raise SystemExit(f"the mirrored release is not in the bucket: {sorted(missing)}")
        STATE.write_text(json.dumps({"fiscal_year": hydro.FISCAL_YEAR, "stamp": hydro.STAMP,
                                     "objects": now["objects"], "wbd": now["wbd"]},
                                    indent=1, sort_keys=True) + "\n")
        print(f"wrote {STATE.relative_to(ROOT)}: {len(now['objects'])} objects")
        return 0
    state = json.loads(STATE.read_text())
    found = compare(state, now)
    print(json.dumps(found, indent=1))
    if args.json:
        args.json.write_text(json.dumps(found, indent=1) + "\n")
    if args.markdown and found["changed"]:
        args.markdown.write_text(report_md(found))
    return 10 if found["changed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
