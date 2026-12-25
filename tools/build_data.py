#!/usr/bin/env python3
"""Build the GeoParquet and PMTiles of the mirror from the USGS GeoPackages.

    python3 tools/build_data.py --work ../usgs-3dhp-work [--only conus/flowlines ...]
                                [--tiles [LAYER ...]] [--memory 30GB] [--threads 32]

With no --only and no --tiles it builds every layer, then tiles every layer.
--only builds the named region/layer pairs and tiles nothing; --tiles alone
tiles the named layers from the built files and builds nothing.

Reads <work>/gpkg/3dhp_all_<Region>_<stamp>_GPKG.gpkg (tools/fetch.py unzips
them) and <work>/raw/wbd_hu12.parquet (tools/fetch.py, from the WBD national
GeoPackage), and writes under <work>/publish/:

  <layer>/conus-huc2-<NN>/conus-huc2-<NN>.parquet   CONUS flowlines, waterbodies and
                                                    reach code points, one per HUC2
  <layer>/conus/conus.parquet                       the other CONUS layers
  <layer>/alaska/alaska.parquet                     every Alaska layer
  <layer>/<layer>.pmtiles                           both regions, EPSG:3857 tiles

and tools/build_report.json (row counts, checksums, extents, value profiles).

Per layer:
1. Stage. DuckDB ST_Read copies the GeoPackage layer to <work>/raw (WKB, XYZM
   kept) once; the row count must equal the layer's feature count (ogrinfo).
2. HUC. A point on each feature (ST_PointOnSurface of its 2D geometry) is
   joined to the WBD HUC12 polygons, reprojected to the layer CRS. A point in
   no HUC12 polygon (offshore, or beyond the WBD edge) leaves huc12 null and
   takes huc2 from the nearest HUC12 polygon within 25 km, or, farther out,
   from the HUC12 whose interior point is nearest. The counts of these cases
   are in the report.
3. Write. Every source column except the GeoPackage fid, in source order, then
   m_start/m_end (flowlines: the M of the first and last vertex; GeoParquet has
   no M), huc2, huc12, geometry (XYZ, source CRS) and a bbox covering column.
   Rows are Hilbert-sorted on the region extent. GeoParquet 1.1, zstd.
4. Check. Rows out == rows in, id3dhp unique, gpio check passes.

Tiles (--tiles): tippecanoe over the EPSG:4326 FlatGeobuf of the built files
of both regions. A flowline's first zoom comes from the total length of its
mainstem (sum of lengthkm over its mainstemid, written to the tiles as
mainstem_km), so rivers appear before brooks; a waterbody's from its
areasqkm. The point layers drop the densest points at low zooms.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import duckdb
import pyproj

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hydro  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "tools" / "build_report.json"

# Hilbert bounds: the layer extents of the two GeoPackages, rounded outward.
BOUNDS = {
    "conus": (-2400000, 250000, 2350000, 3200000),
    "alaska": (-2200000, 380000, 1550000, 2400000),
}
ROW_GROUP = 100_000
TILE_MINZOOM = 2
TILE_MAXZOOM = 12
GEOJSON_TYPES = {"POINT": "Point", "LINESTRING": "LineString", "POLYGON": "Polygon",
                 "MULTIPOINT": "MultiPoint", "MULTILINESTRING": "MultiLineString",
                 "MULTIPOLYGON": "MultiPolygon"}
HUC12_PREFIX = {"conus": [f"{i:02d}" for i in range(1, 19)], "alaska": ["19"]}


def check(cond, msg: str) -> None:
    if not cond:
        raise SystemExit(f"build_data: {msg}")


def lit(v) -> str:
    return "'" + str(v).replace("'", "''") + "'"


def q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def file_multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def connect(memory: str, threads: int, tmp: Path):
    con = duckdb.connect()
    con.execute(f"SET memory_limit={lit(memory)}")
    con.execute(f"SET threads={threads}")
    tmp.mkdir(parents=True, exist_ok=True)
    con.execute(f"SET temp_directory={lit(str(tmp))}")
    con.execute("SET preserve_insertion_order=false")
    con.execute("INSTALL spatial; LOAD spatial")
    con.execute("SET geometry_always_xy = true")
    return con


def gpkg_path(work: Path, region: str) -> Path:
    return work / "gpkg" / f"3dhp_all_{hydro.REGION_FILE[region]}_{hydro.STAMP}_GPKG.gpkg"


def feature_count(gpkg: Path, layer: str) -> int:
    out = subprocess.run(["ogrinfo", "-so", "-ro", str(gpkg), layer], capture_output=True,
                         text=True, check=True).stdout
    m = re.search(r"^Feature Count: (\d+)$", out, re.M)
    check(m, f"no feature count for {layer} in {gpkg}")
    return int(m.group(1))


def stage(con, work: Path, region: str, layer: str) -> tuple[Path, int]:
    gpkg = gpkg_path(work, region)
    check(gpkg.exists(), f"missing {gpkg}; run tools/fetch.py")
    n_src = feature_count(gpkg, layer)
    raw = work / "raw" / f"{hydro.REGION_FILE[region]}_{layer.removeprefix('hydro_3dhp_all_')}.parquet"
    if not raw.exists() or raw.stat().st_mtime < gpkg.stat().st_mtime:
        log(f"stage {raw.name}")
        tmp = raw.with_suffix(".parquet.tmp")
        con.execute(f"""COPY (SELECT * FROM ST_Read({lit(str(gpkg))}, layer={lit(layer)}))
                        TO {lit(str(tmp))} (FORMAT parquet, COMPRESSION zstd)""")
        tmp.rename(raw)
    n_raw = con.execute(f"SELECT count(*) FROM read_parquet({lit(str(raw))})").fetchone()[0]
    check(n_raw == n_src, f"{raw.name}: {n_raw} rows staged, the GeoPackage layer has {n_src}")
    return raw, n_src


def projjson(epsg: int) -> dict:
    return pyproj.CRS.from_epsg(epsg).to_json_dict()


def geo_metadata(types: list[str], bbox: list[float], epsg: int) -> str:
    return json.dumps({
        "version": "1.1.0", "primary_column": "geometry",
        "columns": {"geometry": {
            "encoding": "WKB", "geometry_types": sorted(types), "bbox": bbox,
            "crs": projjson(epsg),
            "covering": {"bbox": {k: ["bbox", k] for k in ("xmin", "ymin", "xmax", "ymax")}}}}})


def gpio_check(path: Path) -> None:
    res = subprocess.run(["gpio", "check", "all", str(path)], capture_output=True, text=True)
    check(res.returncode == 0, f"gpio check failed on {path}:\n{res.stdout[-3000:]}{res.stderr[-2000:]}")


def load_hu12(con, work: Path, region: str, epsg: int) -> None:
    src = work / "raw" / "wbd_hu12.parquet"
    check(src.exists(), f"missing {src}; run tools/fetch.py")
    prefixes = " OR ".join(f"huc12 LIKE '{p}%'" for p in HUC12_PREFIX[region])
    con.execute(f"""CREATE OR REPLACE TABLE hu12 AS
        SELECT huc12, ST_Transform(ST_GeomFromWKB(geometry), 'EPSG:4269', 'EPSG:{epsg}') AS g
        FROM read_parquet({lit(str(src))}) WHERE {prefixes}""")
    con.execute("CREATE OR REPLACE TABLE hu12_pt AS SELECT huc12, ST_PointOnSurface(g) AS p FROM hu12")


def source_columns(con, raw: Path) -> list[tuple[str, str]]:
    return [(r[0], r[1]) for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet({lit(str(raw))})").fetchall()
            if r[0] not in ("fid", "shape")]


def shape_sql(con, raw: Path, alias: str = "") -> str:
    """The staged geometry: WKB for XYZM layers (DuckDB stores no M type), else GEOMETRY."""
    t = dict((r[0], r[1]) for r in con.execute(
        f"DESCRIBE SELECT shape FROM read_parquet({lit(str(raw))})").fetchall())["shape"]
    return f"ST_GeomFromWKB({alias}shape)" if t == "BLOB" else f"{alias}shape::GEOMETRY"


def assign_hucs(con, raw: Path) -> dict:
    """Table asg(id3dhp, huc12, huc2) and the counts of the fallback cases."""
    con.execute(f"""CREATE OR REPLACE TABLE pts AS
        SELECT id3dhp, ST_PointOnSurface(ST_Force2D({shape_sql(con, raw)})) AS p
        FROM read_parquet({lit(str(raw))})""")
    # An inner join, so DuckDB uses its indexed spatial join; the points it
    # misses are found by an anti join on the id.
    con.execute("""CREATE OR REPLACE TABLE hit AS
        SELECT pts.id3dhp, min(hu12.huc12) AS huc12, count(*) AS hits
        FROM pts JOIN hu12 ON ST_Intersects(hu12.g, pts.p) GROUP BY pts.id3dhp""")
    multi = con.execute("SELECT count(*) FROM hit WHERE hits > 1").fetchone()[0]
    con.execute("""CREATE OR REPLACE TABLE asg0 AS
        SELECT pts.id3dhp, hit.huc12 FROM pts LEFT JOIN hit USING (id3dhp)""")
    con.execute("""CREATE OR REPLACE TABLE miss AS
        SELECT pts.id3dhp, pts.p FROM pts ANTI JOIN hit USING (id3dhp)""")
    missing = con.execute("SELECT count(*) FROM miss").fetchone()[0]
    # Nearest HUC12 polygon within 25 km (an indexed spatial join), then, for
    # anything farther out, the HUC12 with the nearest interior point.
    con.execute("""CREATE OR REPLACE TABLE near AS
        SELECT m.id3dhp, arg_min(h.huc12, ST_Distance(m.p, h.g)) AS huc12
        FROM miss m JOIN hu12 h ON ST_DWithin(m.p, h.g, 25000) GROUP BY m.id3dhp""")
    con.execute("""INSERT INTO near
        SELECT m.id3dhp, arg_min(h.huc12, ST_Distance(m.p, h.p))
        FROM (SELECT * FROM miss ANTI JOIN near USING (id3dhp)) m CROSS JOIN hu12_pt h
        GROUP BY m.id3dhp""")
    con.execute("""CREATE OR REPLACE TABLE asg AS
        SELECT a.id3dhp, a.huc12, left(coalesce(a.huc12, n.huc12), 2) AS huc2
        FROM asg0 a LEFT JOIN near n USING (id3dhp)""")
    nulls = con.execute("SELECT count(*) FROM asg WHERE huc2 IS NULL").fetchone()[0]
    check(nulls == 0, f"{nulls} features got no huc2")
    for t in ("pts", "hit", "asg0", "miss", "near"):
        con.execute(f"DROP TABLE {t}")
    return {"points_in_several_huc12": multi, "points_in_no_huc12": missing}


def select_sql(con, cols: list[tuple[str, str]], raw: Path, slug: str) -> str:
    parts = [f"r.{q(c)}" for c, _ in cols]
    g = shape_sql(con, raw, "r.")
    if slug == "flowlines":
        parts += [f"ST_M(ST_StartPoint(ST_Dump({g})[1].geom)) AS m_start",
                  f"ST_M(ST_EndPoint(ST_Dump({g})[-1].geom)) AS m_end"]
    parts += ["a.huc2", "a.huc12", f"ST_Force3DZ({g}, 0) AS geometry"]
    return (f"SELECT {', '.join(parts)} FROM read_parquet({lit(str(raw))}) r "
            "JOIN asg a USING (id3dhp)")


BBOX_SQL = """struct_pack(
    xmin := ST_XMin(geometry)::DOUBLE, ymin := ST_YMin(geometry)::DOUBLE,
    xmax := ST_XMax(geometry)::DOUBLE, ymax := ST_YMax(geometry)::DOUBLE)"""


def write_part(con, rel: str, where: str, dest: Path, epsg: int) -> dict:
    """COPY rows of the sorted temp table to one GeoParquet 1.1 file."""
    view = f"SELECT * FROM {rel} WHERE {where}"
    types = [GEOJSON_TYPES[r[0]] + " Z" for r in con.execute(
        f"SELECT DISTINCT ST_GeometryType(geometry)::VARCHAR FROM ({view})").fetchall()]
    rows, x0, y0, x1, y1 = con.execute(f"""SELECT count(*), min(ST_XMin(geometry)),
        min(ST_YMin(geometry)), max(ST_XMax(geometry)), max(ST_YMax(geometry)) FROM ({view})""").fetchone()
    bbox = [float(x0), float(y0), float(x1), float(y1)]
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".parquet.tmp")
    con.execute(f"""
        COPY (SELECT * EXCLUDE (geometry, hil), ST_AsWKB(geometry) AS geometry, {BBOX_SQL} AS bbox
              FROM ({view}) ORDER BY hil)
        TO {lit(str(tmp))} (FORMAT parquet, COMPRESSION zstd, COMPRESSION_LEVEL 6,
                            ROW_GROUP_SIZE {ROW_GROUP}, GEOPARQUET_VERSION 'NONE',
                            KV_METADATA {{geo: {lit(geo_metadata(types, bbox, epsg))}}})""")
    tmp.rename(dest)
    gpio_check(dest)
    out = con.execute(f"SELECT count(*) FROM read_parquet({lit(str(dest))})").fetchone()[0]
    check(out == rows, f"{dest}: wrote {out} rows, expected {rows}")
    ll = lonlat_bbox(con, f"read_parquet({lit(str(dest))})", epsg)
    return {"rows": rows, "file:size": dest.stat().st_size, "file:checksum": file_multihash(dest),
            "bbox_native": [round(v, 3) for v in bbox], "bbox": [round(float(v), 6) for v in ll],
            "geometry_types": sorted(types)}


def lonlat_bbox(con, rel: str, epsg: int) -> list[float]:
    """The EPSG:4326 bbox of a file, from the corners of each row's bbox. A
    set that crosses the antimeridian (Alaska's Aleutians) gets west > east,
    as STAC asks."""
    w0, w1, e0, e1, s_, n_ = con.execute(f"""
        WITH c AS (SELECT ST_Transform(ST_MakeEnvelope(bbox.xmin, bbox.ymin, bbox.xmax, bbox.ymax),
                                       'EPSG:{epsg}', 'EPSG:4326') AS g FROM {rel})
        SELECT min(ST_XMin(g)) FILTER (ST_XMax(g) <= 0), max(ST_XMax(g)) FILTER (ST_XMax(g) <= 0),
               min(ST_XMin(g)) FILTER (ST_XMin(g) > 0), max(ST_XMax(g)) FILTER (ST_XMin(g) > 0),
               min(ST_YMin(g)), max(ST_YMax(g)) FROM c""").fetchone()
    straddle = con.execute(f"""SELECT count(*) FROM (SELECT ST_Transform(ST_MakeEnvelope(bbox.xmin,
        bbox.ymin, bbox.xmax, bbox.ymax), 'EPSG:{epsg}', 'EPSG:4326') AS g FROM {rel})
        WHERE ST_XMin(g) <= 0 AND ST_XMax(g) > 0""").fetchone()[0]
    check(straddle == 0, f"{straddle} rows straddle the antimeridian or the prime meridian")
    if e0 is None:  # all west of 0
        return [round(float(v), 6) for v in (w0, s_, w1, n_)]
    check(w0 is not None, "data only east of 0")
    return [round(float(v), 6) for v in (e0, s_, w1, n_)]  # west edge in the east: crossing


def profile(con, rel: str, slug: str) -> dict:
    """Value counts that the docs and styles rely on."""
    p: dict = {}
    if "featuretype" in [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {rel}").fetchall()]:
        p["featuretype"] = {str(k): n for k, n in con.execute(
            f"SELECT featuretype, count(*) FROM {rel} GROUP BY 1 ORDER BY 1").fetchall()}
    p["workunitid_nhd"] = con.execute(f"SELECT count(*) FROM {rel} WHERE workunitid = 'NHD'").fetchone()[0]
    p["workunits"] = sorted(r[0] for r in con.execute(f"SELECT DISTINCT workunitid FROM {rel}").fetchall())
    if slug == "flowlines":
        p["with_hydrosequence"] = con.execute(
            f"SELECT count(*) FROM {rel} WHERE hydrosequence IS NOT NULL").fetchone()[0]
    p["featuredate"] = [str(v) for v in con.execute(
        f"SELECT min(featuredate)::DATE, max(featuredate)::DATE FROM {rel}").fetchone()]
    return p


def build_layer(con, work: Path, region: str, slug: str, report: dict) -> None:
    layer, _title, partitioned = hydro.LAYERS[slug]
    partitioned = partitioned and region == "conus"
    epsg = hydro.REGIONS[region]["epsg"]
    raw, n_src = stage(con, work, region, layer)
    cols = source_columns(con, raw)
    n, ids = con.execute(f"SELECT count(*), count(DISTINCT id3dhp) FROM read_parquet({lit(str(raw))})").fetchone()
    check(n == ids, f"{raw.name}: id3dhp is not unique ({n} rows, {ids} ids)")
    log(f"{region}/{slug}: {n} rows, HUC assignment")
    load_hu12(con, work, region, epsg)
    huc = assign_hucs(con, raw)
    x0, y0, x1, y1 = BOUNDS[region]
    log(f"{region}/{slug}: sort")
    sorted_path = work / "tmp" / f"{region}-{slug}.sorted.parquet"
    con.execute(f"""COPY (SELECT *, ST_Hilbert(geometry, ST_MakeBox2D(ST_Point({x0}, {y0}),
                          ST_Point({x1}, {y1}))) AS hil FROM ({select_sql(con, cols, raw, slug)})
                          ORDER BY huc2, hil)
                    TO {lit(str(sorted_path))} (FORMAT parquet, COMPRESSION zstd,
                                                ROW_GROUP_SIZE {ROW_GROUP})""")
    rel = f"read_parquet({lit(str(sorted_path))})"
    n_sorted = con.execute(f"SELECT count(*) FROM {rel}").fetchone()[0]
    check(n_sorted == n_src, f"{region}/{slug}: {n_sorted} rows after the join, source has {n_src}")
    pub = work / "publish"
    entry = {"layer": layer, "source_rows": n_src, "columns": [c for c, _ in cols], "huc": huc,
             "profile": profile(con, rel, slug)}
    if partitioned:
        parts = {}
        for (h2,) in con.execute(f"SELECT DISTINCT huc2 FROM {rel} ORDER BY 1").fetchall():
            pid = f"huc2-{h2}"
            log(f"{region}/{slug}: write {pid}")
            parts[pid] = write_part(con, rel, f"huc2 = {lit(h2)}", pub / hydro.data_path(slug, region, pid), epsg)
        check(sum(p["rows"] for p in parts.values()) == n_src, f"{region}/{slug}: partition rows")
        entry["partitions"] = parts
        entry["rows"] = n_src
        boxes = [p["bbox"] for p in parts.values()]
        check(all(b[0] < b[2] for b in boxes), "a CONUS partition crosses the antimeridian")
        entry["bbox"] = [min(b[0] for b in boxes), min(b[1] for b in boxes),
                         max(b[2] for b in boxes), max(b[3] for b in boxes)]
    else:
        log(f"{region}/{slug}: write")
        entry["file"] = write_part(con, rel, "true", pub / hydro.data_path(slug, region), epsg)
        entry["rows"] = entry["file"]["rows"]
        entry["bbox"] = entry["file"]["bbox"]
    sorted_path.unlink()
    report.setdefault(region, {})[slug] = entry


# ------------------------------------------------------------------ tiles

FLOWLINE_MINZOOM = """CASE WHEN coalesce(m.km, f.lengthkm) >= 1000 THEN 2
    WHEN coalesce(m.km, f.lengthkm) >= 300 THEN 5 WHEN coalesce(m.km, f.lengthkm) >= 100 THEN 6
    WHEN coalesce(m.km, f.lengthkm) >= 30 THEN 7 WHEN coalesce(m.km, f.lengthkm) >= 10 THEN 8
    WHEN coalesce(m.km, f.lengthkm) >= 3 THEN 9 ELSE 10 END"""
WATERBODY_MINZOOM = """CASE WHEN featuretype = 4 OR areasqkm >= 100 THEN 2 WHEN areasqkm >= 10 THEN 5
    WHEN areasqkm >= 1 THEN 7 WHEN areasqkm >= 0.1 THEN 9 ELSE 10 END"""


def data_files(work: Path, slug: str, report: dict) -> list[tuple[str, str]]:
    """(region, path) of every built file of a layer, from the report."""
    out = []
    for region in hydro.REGIONS:
        e = report.get(region, {}).get(slug)
        check(e, f"{region}/{slug} is not built yet")
        parts = list(e["partitions"]) if "partitions" in e else [None]
        out += [(region, str(work / "publish" / hydro.data_path(slug, region, p))) for p in parts]
    return out


TILE_OPTIONS = {
    "flowlines": ["--drop-smallest-as-needed", "--simplify-only-low-zooms"],
    "waterbodies": ["--drop-smallest-as-needed", "--simplify-only-low-zooms",
                    "--detect-shared-borders"],
    "catchments": ["--simplify-only-low-zooms", "--detect-shared-borders",
                   "--coalesce-densest-as-needed"],
}


def tiles(con, work: Path, slug: str, report: dict) -> None:
    """One PMTiles for both regions: <work>/publish/<slug>/<slug>.pmtiles."""
    files = data_files(work, slug, report)
    fgbs = []
    if slug == "flowlines":
        # Mainstem length over both regions (a mainstem never crosses between them).
        every = ", ".join(lit(f) for _, f in files)
        con.execute(f"""CREATE OR REPLACE TABLE ms AS
            SELECT mainstemid, sum(lengthkm) AS km FROM read_parquet([{every}]) GROUP BY 1""")
    for region in hydro.REGIONS:
        epsg = hydro.REGIONS[region]["epsg"]
        mine = ", ".join(lit(f) for r, f in files if r == region)
        src = f"read_parquet([{mine}])"
        geom = f"ST_Transform(ST_Force2D(geometry), 'EPSG:{epsg}', 'EPSG:4326') AS geometry"
        if slug == "flowlines":
            sel = f"""SELECT f.id3dhp, f.featuretype, f.gnisidlabel, f.streamorder, f.workunitid,
                             f.onsurface, round(coalesce(m.km, f.lengthkm), 1) AS mainstem_km, {FLOWLINE_MINZOOM} AS minzoom,
                             {geom.replace('(geometry)', '(f.geometry)')}
                      FROM {src} f LEFT JOIN ms m USING (mainstemid)"""
        elif slug == "waterbodies":
            sel = f"""SELECT id3dhp, featuretype, featuretypelabel, gnisidlabel,
                             round(areasqkm, 4) AS areasqkm, workunitid,
                             {WATERBODY_MINZOOM} AS minzoom, {geom} FROM {src}"""
        elif slug == "catchments":
            sel = f"""SELECT id3dhp, round(areasqkm, 4) AS areasqkm,
                             round(totestdrainareasqkm, 2) AS totestdrainareasqkm, workunitid,
                             {TILE_MINZOOM} AS minzoom, {geom} FROM {src}"""
        else:  # hydrolocation points
            sel = f"""SELECT id3dhp, featuretype, featuretypelabel, gnisidlabel, workunitid,
                             {TILE_MINZOOM} AS minzoom, {geom} FROM {src}"""
        fgb = work / "tmp" / f"{slug}-{region}.fgb"
        log(f"tiles {slug}: FlatGeobuf {region}")
        fgb.unlink(missing_ok=True)
        con.execute(f"""COPY ({sel}) TO {lit(str(fgb))}
                        (FORMAT gdal, DRIVER 'FlatGeobuf', SRS 'EPSG:4326',
                         LAYER_CREATION_OPTIONS 'SPATIAL_INDEX=NO')""")
        n_in = con.execute(f"SELECT count(*) FROM {src}").fetchone()[0]
        n_fgb = con.execute(f"SELECT count(*) FROM ST_Read({lit(str(fgb))})").fetchone()[0]
        check(n_fgb == n_in, f"tiles {slug} {region}: {n_fgb} features to tile, {n_in} built")
        fgbs.append(fgb)
    dest = work / "publish" / slug / f"{slug}.pmtiles"
    log(f"tiles {slug}: tippecanoe")
    flt = json.dumps({"*": ["any", [">=", "$zoom", 10],
                            *[["all", [">=", "$zoom", z], ["<=", "minzoom", z]]
                              for z in range(TILE_MINZOOM, 10)]]})
    # tippecanoe picks the output format from the extension: keep .pmtiles last.
    tmp = dest.with_name(f"{slug}.tmp.pmtiles")
    subprocess.run(["tippecanoe", "-o", str(tmp), "--force", "-q", "-l", slug,
                    f"-Z{TILE_MINZOOM}", f"-z{TILE_MAXZOOM}", "-j", flt,
                    *TILE_OPTIONS.get(slug, ["--drop-densest-as-needed", "-r1"]),
                    "--maximum-tile-bytes", "1000000", "--temporary-directory", str(work / "tmp"),
                    *map(str, fgbs)], check=True)
    with open(tmp, "rb") as fh:
        check(fh.read(7) == b"PMTiles", f"tippecanoe wrote {tmp} in another format")
    tmp.rename(dest)
    for f in fgbs:
        f.unlink()
    report.setdefault("tiles", {})[slug] = {
        "file:size": dest.stat().st_size, "file:checksum": file_multihash(dest),
        "minzoom": TILE_MINZOOM, "maxzoom": TILE_MAXZOOM}


def save_report(report: dict, keys: list[tuple[str, str]]) -> None:
    """Merge this run's entries into the report on disk (two builds may run at once)."""
    import fcntl
    with open(REPORT.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        disk = json.loads(REPORT.read_text()) if REPORT.exists() else {}
        disk["edition"] = report["edition"]
        for region, slug in keys:
            if region == "tiles" and slug in report.get("tiles", {}):
                disk.setdefault("tiles", {})[slug] = report["tiles"][slug]
            elif slug in report.get(region, {}):
                disk.setdefault(region, {})[slug] = report[region][slug]
        tmp = REPORT.with_suffix(".tmp")
        tmp.write_text(json.dumps(disk, indent=1, sort_keys=True) + "\n")
        tmp.rename(REPORT)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--only", nargs="*", help="region/layer pairs to build, e.g. conus/flowlines")
    ap.add_argument("--tiles", nargs="*", choices=list(hydro.LAYERS),
                    help="layers to tile (default: all, after a full build)")
    ap.add_argument("--memory", default="30GB")
    ap.add_argument("--threads", type=int, default=min(32, os.cpu_count() or 4))
    args = ap.parse_args()
    work = args.work.resolve()
    con = connect(args.memory, args.threads, work / "tmp")
    report = json.loads(REPORT.read_text()) if REPORT.exists() else {}
    report["edition"] = {"fiscal_year": hydro.FISCAL_YEAR, "stamp": hydro.STAMP, "doi": hydro.DOI,
                         "synced": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for e in hydro.EMPTY_LAYERS:
        for region in hydro.REGIONS:
            n = feature_count(gpkg_path(work, region), e)
            check(n == 0, f"{e} in {region} now has {n} features: add it to hydro.LAYERS")
    everything = args.only is None and args.tiles is None
    if everything:
        jobs = [(r, s) for r in hydro.REGIONS for s in hydro.LAYERS]
    else:
        jobs = [tuple(j.split("/")) for j in args.only or []]
    tile = list(hydro.LAYERS) if everything else (args.tiles or [])
    for region, slug in jobs:
        check(region in hydro.REGIONS and slug in hydro.LAYERS, f"unknown {region}/{slug}")
    # One per run, present while it replaces published files one by one;
    # tools/upload_data.py refuses a publish dir that carries it. A full
    # build also clears the markers of runs that are no longer alive.
    marker = work / "publish" / f".promotion-incomplete-{os.getpid()}"
    if jobs or tile:
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.touch()
    for region, slug in jobs:
        build_layer(con, work, region, slug, report)
        save_report(report, [(region, slug)])
    edition = report["edition"]
    report = json.loads(REPORT.read_text()) if REPORT.exists() else report
    report["edition"] = edition
    for slug in tile:
        tiles(con, work, slug, report)
        save_report(report, [("tiles", slug)])
    marker.unlink(missing_ok=True)
    if everything:
        for stale in marker.parent.glob(".promotion-incomplete-*"):
            pid = stale.name.rsplit("-", 1)[-1]
            if not (pid.isdigit() and Path(f"/proc/{pid}").exists()):
                log(f"removing {stale.name}: that build is no longer running")
                stale.unlink(missing_ok=True)
    log("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
