#!/usr/bin/env python3
"""Download and unpack the USGS sources of a build.

    python3 tools/fetch.py --work ../usgs-3dhp-work

Downloads, anonymously over HTTPS from the USGS National Map bucket
(prd-tnm, us-west-2; free to read in-region):

  the two 3DHP GeoPackage zips of the release in tools/hydro.py
  (FISCAL_YEAR / STAMP), with their FGDC XML, browse JPG and ReadMe PDF,
  to <work>/src/<release dir>/;
  the WBD national GeoPackage zip, to <work>/src/wbd/.

Then unzips the two 3DHP GeoPackages to <work>/gpkg/ and writes the WBD
HUC12 polygons to <work>/raw/wbd_hu12.parquet, which tools/build_data.py
joins against. A file that is already there with the size and ETag that the
bucket reports is not fetched again (state in <work>/src/etags.json).
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hydro  # noqa: E402
from sync import list_prefix  # noqa: E402

UA = {"User-Agent": "portolan-mirror-fetch (+https://github.com/portolan-mirrors/usgs-3dhp)"}


def download(key: str, size: int, etag: str, dest: Path, state: dict) -> None:
    if dest.exists() and dest.stat().st_size == size and state.get(key) == etag:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    print(f"get {key} ({size / 1e9:.2f} GB)", flush=True)
    req = urllib.request.Request(f"{hydro.HTTPS}/{key}", headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as f:
        shutil.copyfileobj(r, f, 1 << 24)
    if tmp.stat().st_size != size:
        raise SystemExit(f"{key}: got {tmp.stat().st_size} bytes, the listing says {size}")
    tmp.rename(dest)
    state[key] = etag


def unzip_member(zpath: Path, suffix: str, dest_dir: Path) -> Path:
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.endswith(suffix)]
        if len(names) != 1:
            raise SystemExit(f"{zpath}: expected one {suffix}, found {names}")
        out = dest_dir / Path(names[0]).name
        if out.exists() and out.stat().st_size == z.getinfo(names[0]).file_size \
                and out.stat().st_mtime >= zpath.stat().st_mtime:
            return out
        print(f"unzip {out.name}", flush=True)
        dest_dir.mkdir(parents=True, exist_ok=True)
        with z.open(names[0]) as src, (out.with_suffix(".part")).open("wb") as f:
            shutil.copyfileobj(src, f, 1 << 24)
        out.with_suffix(".part").rename(out)
        return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, type=Path)
    args = ap.parse_args()
    work = args.work.resolve()
    state_path = work / "src" / "etags.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    try:
        for region in hydro.REGIONS:
            prefix = hydro.release_dir(region)
            objects = list_prefix(prefix)
            if not any(o["key"] == hydro.release_zip(region) for o in objects):
                raise SystemExit(f"{hydro.release_zip(region)} is not in the bucket")
            for o in objects:
                download(o["key"], o["size"], o["etag"], work / "src" / o["key"][len(hydro.GPKG_PREFIX):], state)
        wbd = [o for o in list_prefix(hydro.WBD_PREFIX) if o["key"] == hydro.WBD_ZIP]
        if not wbd:
            raise SystemExit(f"{hydro.WBD_ZIP} is not in the bucket")
        download(wbd[0]["key"], wbd[0]["size"], wbd[0]["etag"], work / "src" / "wbd" / "WBD_National_GPKG.zip", state)
    finally:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    for region in hydro.REGIONS:
        unzip_member(work / "src" / hydro.release_zip(region)[len(hydro.GPKG_PREFIX):], ".gpkg", work / "gpkg")
    wbd_gpkg = unzip_member(work / "src" / "wbd" / "WBD_National_GPKG.zip", ".gpkg", work / "src" / "wbd")
    hu12 = work / "raw" / "wbd_hu12.parquet"
    if not hu12.exists() or hu12.stat().st_mtime < wbd_gpkg.stat().st_mtime:
        print("stage WBD HUC12", flush=True)
        hu12.parent.mkdir(parents=True, exist_ok=True)
        sql = (f"INSTALL spatial; LOAD spatial; COPY (SELECT huc12, name, ST_AsWKB(shape) AS geometry "
               f"FROM ST_Read('{wbd_gpkg}', layer='WBDHU12')) TO '{hu12}.part' (FORMAT parquet)")
        subprocess.run([sys.executable, "-c", f"import duckdb; duckdb.sql({sql!r})"], check=True)
        Path(f"{hu12}.part").rename(hu12)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
