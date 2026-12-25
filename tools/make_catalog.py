#!/usr/bin/env python3
"""Generate the STAC metadata, styles, item index and READMEs under catalog/.

    python3 tools/make_catalog.py [--data-dir ../usgs-3dhp-work/publish]
                                  [--src-dir ../usgs-3dhp-work/src]

Inputs: tools/hydro.py (release, columns, codes, URLs), tools/build_report.json
(counts, extents, profiles and checksums from tools/build_data.py) and
tools/upstream.json (the USGS object listing from tools/sync.py).

Writes catalog/catalog.json and catalog/README.md, and per collection
collection.json, README.md, styles/*.json and one item per data file
(<item>/<item>.json). With --data-dir it also writes
<data-dir>/<collection>/items.parquet (the stac-geoparquet mirror of the
items) and refreshes the column types; with --src-dir it hashes the USGS
zips. Values it cannot recompute are kept from tools/build_report.json. The
AGENTS.md files are hand-written and never touched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hydro  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
REPORT = ROOT / "tools" / "build_report.json"
UPSTREAM = ROOT / "tools" / "upstream.json"

STAC = "1.1.0"
EXT = {
    "portolan": "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json",
    "file": "https://stac-extensions.github.io/file/v2.1.0/schema.json",
    "table": "https://stac-extensions.github.io/table/v1.2.0/schema.json",
    "proj": "https://stac-extensions.github.io/projection/v2.0.0/schema.json",
    "sci": "https://stac-extensions.github.io/scientific/v1.0.0/schema.json",
    "version": "https://stac-extensions.github.io/version/v1.2.0/schema.json",
    "wml": "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json",
}
PARQUET = "application/vnd.apache.parquet"
PMTILES = "application/vnd.pmtiles"
STYLE = "application/vnd.mapbox.style+json"
ROOT_TITLE = f"USGS 3D Hydrography Program (3DHP), {hydro.FISCAL_YEAR} annual release"
TYPE_NAMES = {"INTEGER": "int32", "BIGINT": "int64", "SMALLINT": "int16", "DOUBLE": "float64",
              "VARCHAR": "string", "BOOLEAN": "boolean", "DATE": "date",
              "TIMESTAMP WITH TIME ZONE": "datetime", "TIMESTAMP": "datetime", "BLOB": "binary"}
CITATION = (f"U.S. Geological Survey, {hydro.PUBLISHED[:4]}, {hydro.EDITION_TITLE}: U.S. Geological Survey, "
            f"{hydro.DOI_URL}")
TILE_ATTRIBUTION = "USGS 3D Hydrography Program (3DHP)"


def multihash(data: bytes) -> str:
    return "1220" + hashlib.sha256(data).hexdigest()


def file_multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def link(rel: str, href: str, typ: str, title: str, **extra) -> dict:
    return {"rel": rel, "href": href, "type": typ, "title": title, **extra}


def nav_links(json_path: str, title: str) -> list[dict]:
    """The four links of the catalog-navigation contract."""
    return [
        link("alternate", f"{hydro.BROWSER}/{json_path}", "text/html",
             f"{title} in the Portolan data browser"),
        link("vcs", hydro.REPO, "text/html", "Source repository"),
        link("issues", f"{hydro.REPO}/issues", "text/html", "Issue tracker"),
        link("about", hydro.HOSTING, "text/html", "Hosting page on Source Cooperative"),
    ]


def nav_markdown(json_path: str) -> str:
    return (f"[Open in data browser]({hydro.BROWSER}/{json_path}) · "
            f"[Source repository]({hydro.REPO}) · [Report a problem]({hydro.REPO}/issues) · "
            f"[Hosting repository]({hydro.HOSTING})")


def license_link() -> dict:
    return link("license", hydro.COPYRIGHT_PAGE, "text/html",
                "USGS copyrights and credits: USGS-authored information is in the U.S. "
                "public domain")


def provenance_links() -> list[dict]:
    return [
        link("via", hydro.DOI_URL, "text/html", f"{hydro.EDITION_TITLE} (USGS data release, "
             f"doi:{hydro.DOI})"),
        link("via", hydro.ACCESS_PAGE, "text/html", "USGS: Access 3DHP data products"),
        link("cite-as", hydro.DOI_URL, "text/html", f"doi:{hydro.DOI}"),
    ]


def providers() -> list[dict]:
    return [
        {"name": "U.S. Geological Survey, National Geospatial Program",
         "description": "Produces the 3D Hydrography Program (3DHP) data and publishes the "
                        "annual staged product on The National Map.",
         "roles": ["producer", "licensor"], "url": hydro.PROGRAM_PAGE},
        {"name": "Portolan Mirrors",
         "description": "Converts each GeoPackage layer to Hilbert-sorted GeoParquet (CONUS "
                        "flowlines, waterbodies and reach code points split by HUC2), adds "
                        "PMTiles, styles, a stac-geoparquet item index and documentation, "
                        "and hosts the mirror on Source Cooperative.",
         "roles": ["processor", "host"], "url": hydro.REPO, "email": hydro.CONTACT},
    ]


# ------------------------------------------------------------------ inputs

def load_report() -> dict:
    rep = json.loads(REPORT.read_text())
    for slug in hydro.LAYERS:
        for region in hydro.REGIONS:
            if slug not in rep.get(region, {}):
                raise SystemExit(f"tools/build_report.json has no {region}/{slug}: build it")
    return rep


def parts_of(entry: dict) -> list[str | None]:
    return list(entry["partitions"]) if "partitions" in entry else [None]


def part_entry(entry: dict, part: str | None) -> dict:
    return entry["partitions"][part] if part else entry["file"]


def refresh_schema(rep: dict, data_dir: Path) -> None:
    import duckdb
    rep.setdefault("schema", {})
    for slug in hydro.LAYERS:
        e = rep["conus"][slug]
        f = data_dir / hydro.data_path(slug, "conus", parts_of(e)[0])
        rows = duckdb.sql(f"DESCRIBE SELECT * FROM read_parquet('{f}')").fetchall()
        rep["schema"][slug] = [[r[0], r[1]] for r in rows]


def hash_sources(rep: dict, src_dir: Path) -> None:
    rep.setdefault("sources", {})
    for region in hydro.REGIONS:
        key = hydro.release_zip(region)
        path = src_dir / key[len(hydro.GPKG_PREFIX):]
        old = rep["sources"].get(key)
        if path.exists() and (not old or old["file:size"] != path.stat().st_size):
            rep["sources"][key] = {"file:size": path.stat().st_size,
                                   "file:checksum": file_multihash(path)}


def source_asset(key: str, up: dict, rep: dict, title: str, roles: list[str], typ: str,
                 description: str) -> dict:
    obj = up["objects"][key]
    a = {"href": f"{hydro.HTTPS}/{key}", "type": typ, "title": title, "description": description,
         "roles": roles, "file:size": obj["size"]}
    if "-" not in obj["etag"]:  # a single-part upload's ETag is the MD5 of the object
        a["file:checksum"] = "d50110" + obj["etag"]
    elif key in rep.get("sources", {}):
        a["file:checksum"] = rep["sources"][key]["file:checksum"]
    return a


def source_assets(up: dict, rep: dict) -> dict:
    out = {}
    for region, rt in ((r, hydro.REGIONS[r]["title"]) for r in hydro.REGIONS):
        out[f"source-{region}"] = source_asset(
            hydro.release_zip(region), up, rep,
            f"USGS 3DHP {hydro.FISCAL_YEAR} GeoPackage, {rt} (zip, original source)",
            ["source"], "application/zip",
            "The zipped GeoPackage this collection was converted from. It holds all seven "
            "3DHP layers of the region.")
        out[f"fgdc-{region}"] = source_asset(
            hydro.release_file(region, "xml"), up, rep,
            f"FGDC metadata of the {rt} GeoPackage (USGS)", ["metadata"], "application/xml",
            "The USGS FGDC-CSDGM record of the GeoPackage: citation, DOI, use constraint, "
            "lineage and spatial reference.")
    readme_key = f"{hydro.release_dir('conus')}{hydro.README_OBJECT}"
    out["usgs-readme"] = source_asset(
        readme_key, up, rep, f"USGS ReadMe of the {hydro.FISCAL_YEAR} staged product (PDF)",
        ["metadata"], "application/pdf",
        "The USGS ReadMe: layer list, attribute definitions (tables 1 to 8) and code lists. "
        "The column descriptions in this catalog quote it.")
    return out


# ------------------------------------------------------------------ styles

# Default palette per collection differs from its siblings.
FLOWLINE_TYPE_COLOURS = {1: "#1f78b4", 2: "#e31a1c", 3: "#a6cee3", 4: "#6a3d9a", 5: "#33a02c",
                         6: "#ff7f00", 7: "#b15928"}
WATERBODY_TYPE_COLOURS = {"River": "#4f8fd6", "Canal": "#c4458a", "Lake": "#1d4e89",
                          "Ocean or Great Lake": "#9ecae1"}
HYDROLOCATION_COLOURS = {
    "Catchment Outlet": "#7570b3", "Confluence": "#1b9e77", "Divergence": "#d95f02",
    "Terminus": "#e7298a", "Headwater": "#66a61e",
    "Waterbody Outlet": "#2166ac", "Spring": "#35978f", "Sink": "#8c510a",
    "External Connection": "#d73027", "Reachcode Start": "#4575b4", "Reachcode End": "#fdae61",
}
SOURCE_COLOURS = ("#9e9e9e", "#d6604d")  # NHD-sourced, EDH-sourced


def style_doc(slug: str, title: str, description: str, layers: list[dict]) -> dict:
    return {
        "version": 8,
        "name": f"3DHP {hydro.LAYERS[slug][1].lower()}: {title}",
        "metadata": {"portolan:collection": slug, "description": description},
        "sources": {slug: {"type": "vector", "url": f"pmtiles://../{slug}.pmtiles",
                           "attribution": TILE_ATTRIBUTION}},
        "layers": [{"source": slug, "source-layer": slug, **lyr} for lyr in layers],
    }


def width_by_mainstem() -> list:
    return ["interpolate", ["linear"], ["zoom"],
            4, ["step", ["get", "mainstem_km"], 0.3, 300, 0.8, 1000, 1.6],
            10, ["step", ["get", "mainstem_km"], 0.6, 30, 1.2, 300, 2.2, 1000, 3.5],
            14, ["step", ["get", "mainstem_km"], 1.2, 30, 2.0, 300, 3.5, 1000, 5]]


def present(rep: dict, slug: str, key: str = "featuretype") -> set[int]:
    return {int(k) for region in hydro.REGIONS for k in rep[region][slug]["profile"][key]}


def styles_for(slug: str, rep: dict) -> list[tuple[str, str, str, bool, dict]]:
    """(id, title, description, default, style document) per style."""
    out = []
    src_desc = ("Grey: imported from the retired National Hydrography Dataset (workunitid "
                "'NHD'). Red: loaded from Elevation-Derived Hydrography (EDH), which carries "
                "3DEP elevations and, on flowlines, the network attributes.")
    src_expr = ["match", ["get", "workunitid"], "NHD", SOURCE_COLOURS[0], SOURCE_COLOURS[1]]
    if slug == "flowlines":
        codes = sorted(present(rep, slug))
        expr = ["match", ["get", "featuretype"]]
        for c in codes:
            expr += [c, FLOWLINE_TYPE_COLOURS[c]]
        expr.append("#555555")
        names = ", ".join(f"{hydro.FLOWLINE_TYPES[c][0]} {FLOWLINE_TYPE_COLOURS[c]}" for c in codes)
        out.append(("flowline-type", "Flowline type", "Colour by featuretype (" + names + "); "
                    "width grows with the length of the river (mainstem) the flowline belongs to.",
                    True, style_doc(slug, "flowline type", "Colour by featuretype.", [
                        {"id": "flowlines-type", "type": "line",
                         "paint": {"line-color": expr, "line-width": width_by_mainstem()},
                         "layout": {"line-cap": "round", "line-join": "round"}}])))
        out.append(("source", "Source: NHD or elevation-derived", src_desc, False,
                    style_doc(slug, "source", src_desc, [
                        {"id": "flowlines-source", "type": "line",
                         "paint": {"line-color": src_expr, "line-width": width_by_mainstem()}}])))
    elif slug == "waterbodies":
        labels = [hydro.WATERBODY_TYPES[c][0] for c in sorted(present(rep, slug))]
        expr = ["match", ["get", "featuretypelabel"]]
        for lab in labels:
            expr += [lab, WATERBODY_TYPE_COLOURS[lab]]
        expr.append("#cccccc")
        out.append(("waterbody-type", "Waterbody type", "Fill by featuretypelabel: "
                    + ", ".join(labels) + ".", True,
                    style_doc(slug, "waterbody type", "Fill by featuretypelabel.", [
                        {"id": "waterbodies-type", "type": "fill",
                         "paint": {"fill-color": expr, "fill-opacity": 0.85}},
                        {"id": "waterbodies-outline", "type": "line", "minzoom": 10,
                         "paint": {"line-color": "#0b2c4d", "line-width": 0.4}}])))
        size = ["step", ["get", "areasqkm"], "#c7e9b4", 0.01, "#7fcdbb", 0.1, "#41b6c4",
                1, "#1d91c0", 10, "#225ea8", 100, "#0c2c84"]
        out.append(("waterbody-size", "Waterbody area (km²)",
                    "Fill by areasqkm, in steps at 0.01, 0.1, 1, 10 and 100 square kilometres.",
                    False, style_doc(slug, "area", "Fill by areasqkm.", [
                        {"id": "waterbodies-size", "type": "fill",
                         "paint": {"fill-color": size, "fill-opacity": 0.9}}])))
    elif slug == "catchments":
        drain = ["step", ["get", "totestdrainareasqkm"], "#fff7bc", 1, "#fee391", 10, "#fec44f",
                 100, "#fe9929", 1000, "#d95f0e", 10000, "#993404"]
        out.append(("drainage-area", "Total upstream drainage area (km²)",
                    "Fill by totestdrainareasqkm, in steps at 1, 10, 100, 1,000 and 10,000 "
                    "square kilometres: the main stems stand out as the catchments with the "
                    "largest upstream area.", True,
                    style_doc(slug, "upstream drainage area", "Fill by totestdrainareasqkm.", [
                        {"id": "catchments-drainage", "type": "fill",
                         "paint": {"fill-color": drain, "fill-opacity": 0.85}},
                        {"id": "catchments-outline", "type": "line", "minzoom": 9,
                         "paint": {"line-color": "#7f2704", "line-width": 0.3}}])))
        area = ["step", ["get", "areasqkm"], "#edf8fb", 0.05, "#b3cde3", 0.2, "#8c96c6",
                0.5, "#8856a7", 1, "#810f7c"]
        out.append(("catchment-area", "Catchment area (km²)",
                    "Fill by areasqkm, in steps at 0.05, 0.2, 0.5 and 1 square kilometre.", False,
                    style_doc(slug, "catchment area", "Fill by areasqkm.", [
                        {"id": "catchments-area", "type": "fill",
                         "paint": {"fill-color": area, "fill-opacity": 0.85}}])))
    else:
        labels = [hydro.HYDROLOCATION_TYPES[c][0] for c in sorted(present(rep, slug))]
        expr = ["match", ["get", "featuretypelabel"]]
        for lab in labels:
            expr += [lab, HYDROLOCATION_COLOURS[lab]]
        expr.append("#888888")
        radius = ["interpolate", ["linear"], ["zoom"], 4, 1.5, 10, 3, 14, 5]
        out.append(("location-type", "Hydrolocation type", "Colour by featuretypelabel: "
                    + ", ".join(f"{lab} {HYDROLOCATION_COLOURS[lab]}" for lab in labels) + ".",
                    True, style_doc(slug, "type", "Colour by featuretypelabel.", [
                        {"id": f"{slug}-type", "type": "circle",
                         "paint": {"circle-color": expr, "circle-radius": radius,
                                   "circle-stroke-color": "#ffffff", "circle-stroke-width": 0.4}}])))
        out.append(("source", "Source: NHD or elevation-derived", src_desc, False,
                    style_doc(slug, "source", src_desc, [
                        {"id": f"{slug}-source", "type": "circle",
                         "paint": {"circle-color": src_expr, "circle-radius": radius}}])))
    return out


def style_asset(path: Path, title: str, description: str, default: bool) -> dict:
    data = path.read_bytes()
    return {"href": f"./styles/{path.name}", "type": STYLE, "title": title,
            "description": description,
            "roles": ["style", "default"] if default else ["style"],
            "file:size": len(data), "file:checksum": multihash(data)}


def thumbnail_asset(cdir: Path, title: str) -> dict | None:
    thumb = cdir / "thumbnail.png"
    if not thumb.exists():
        return None
    data = thumb.read_bytes()
    return {"href": "./thumbnail.png", "type": "image/png", "title": title,
            "description": "Render of the default style over a light basemap, framed on "
                           + (f"EDH work unit {hydro.THUMBNAIL_WORKUNIT[cdir.name]} in Pennsylvania."
                              if cdir.name in hydro.THUMBNAIL_WORKUNIT
                              else "the conterminous United States."),
            "roles": ["thumbnail"], "file:size": len(data), "file:checksum": multihash(data)}


# ------------------------------------------------------------------ geometry helpers

def bbox_geometry(b: list[float]) -> dict:
    w, s, e, n = b
    if w > e:  # crosses the antimeridian: split in two
        return {"type": "MultiPolygon", "coordinates": [
            [[[w, s], [180, s], [180, n], [w, n], [w, s]]],
            [[[-180, s], [e, s], [e, n], [-180, n], [-180, s]]]]}
    return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}


def union_bbox(conus: list[float], alaska: list[float]) -> list[float]:
    """Alaska crosses the antimeridian (west > east), CONUS does not."""
    return [alaska[0], min(conus[1], alaska[1]), conus[2], max(conus[3], alaska[3])]


def iso_day(day: str, end: bool = False) -> str:
    return f"{day}T23:59:59Z" if end else f"{day}T00:00:00Z"


# ------------------------------------------------------------------ items

def item_doc(slug: str, region: str, part: str | None, rep: dict, synced: str) -> dict:
    entry = rep[region][slug]
    pe = part_entry(entry, part)
    iid = hydro.item_id(region, part)
    epsg = hydro.REGIONS[region]["epsg"]
    layer_title = hydro.LAYERS[slug][1]
    rtitle = hydro.REGIONS[region]["title"]
    if part:
        h2 = part.split("-")[1]
        title = f"{layer_title}, HUC2 {h2} {hydro.HUC2_NAMES[h2]} ({rtitle})"
        where = (f"whose point on surface falls in hydrologic region {h2} "
                 f"({hydro.HUC2_NAMES[h2]}), or nearest to it")
    else:
        title = f"{layer_title}, {rtitle}"
        where = f"of the {rtitle} GeoPackage"
    d0, d1 = entry["profile"]["featuredate"]
    props = {
        "title": title,
        "description": f"Every 3DHP {layer_title.lower()} feature {where}, from the "
                       f"{hydro.FISCAL_YEAR} release, in {hydro.REGIONS[region]['crs_name']} "
                       f"(EPSG:{epsg}).",
        "datetime": None, "start_datetime": iso_day(d0), "end_datetime": iso_day(d1, True),
        "proj:code": f"EPSG:{epsg}",
        "table:row_count": pe["rows"],
        "version": hydro.FISCAL_YEAR,
        "updated": synced,
    }
    if part:
        props["usgs3dhp:huc2"] = part.split("-")[1]
    return {
        "type": "Feature", "stac_version": STAC,
        "stac_extensions": [EXT["file"], EXT["table"], EXT["proj"], EXT["version"]],
        "id": iid, "collection": slug,
        "geometry": bbox_geometry(pe["bbox"]), "bbox": pe["bbox"],
        "properties": props,
        "assets": {"data": {
            "href": f"./{iid}.parquet", "type": PARQUET,
            "title": f"{title}, GeoParquet",
            "description": "Every source attribute plus the added huc2, huc12"
                           + (", m_start and m_end" if slug == "flowlines" else "")
                           + " columns; Hilbert-sorted, with a bbox covering column. Columns "
                             "are described in `table:columns` of the collection.",
            "roles": ["data"], "file:size": pe["file:size"],
            "file:checksum": pe["file:checksum"], "table:row_count": pe["rows"],
            "table:primary_geometry": "geometry", "proj:code": f"EPSG:{epsg}",
            "proj:bbox": pe["bbox_native"]}},
        "links": [
            link("root", "../../catalog.json", "application/json", ROOT_TITLE),
            link("parent", "../collection.json", "application/json", coll_title(slug)),
            link("collection", "../collection.json", "application/json", coll_title(slug)),
            link("self", f"{hydro.PUBLIC}/{slug}/{iid}/{iid}.json", "application/json", title),
            link("via", hydro.DOI_URL, "text/html", f"{hydro.EDITION_TITLE} (original source)"),
        ],
    }


def write_items_parquet(items: list[dict], dest: Path) -> dict:
    import rustac

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.parquet")
    rustac.write_sync(str(tmp), sorted(items, key=lambda i: i["id"]))
    back = rustac.read_sync(str(tmp))["features"]
    if sorted(i["id"] for i in back) != sorted(i["id"] for i in items):
        raise SystemExit("items.parquet does not round-trip the items")
    tmp.replace(dest)
    return {"file:size": dest.stat().st_size, "file:checksum": file_multihash(dest)}


# ------------------------------------------------------------------ collections

def coll_title(slug: str) -> str:
    return f"3DHP {hydro.LAYERS[slug][1].lower()}, conterminous US and Alaska ({hydro.FISCAL_YEAR})"


def columns_meta(slug: str, rep: dict) -> list[dict]:
    out = []
    for name, typ in rep["schema"][slug]:
        if name not in hydro.C:
            raise SystemExit(f"tools/hydro.py has no description for column {name}")
        t = "struct" if name == "bbox" else ("binary" if name == "geometry" else TYPE_NAMES[typ])
        desc = hydro.C[name]
        if name == "featuretype":
            table = (hydro.FLOWLINE_TYPES if slug == "flowlines" else hydro.WATERBODY_TYPES
                     if slug == "waterbodies" else hydro.HYDROLOCATION_TYPES)
            keep = hydro.HYDROLOCATION_CODES.get(slug)
            desc = "Feature type code (USGS ReadMe): " + hydro.codes(table, keep) + "."
        elif name == "featuretypelabel":
            desc = "Text of the featuretype code."
        elif name == "id3dhp" and slug == "catchments":
            desc += " Flowlines refer to it in catchmentid3dhp."
        elif name == "id3dhp" and slug == "waterbodies":
            desc += " Waterbody connector flowlines refer to it in waterbodyid3dhp."
        out.append({"name": name, "type": t, "description": desc})
    return out


RELATED = {
    "flowlines": ["catchments", "waterbodies", "network-locations"],
    "waterbodies": ["flowlines", "landscape-locations"],
    "catchments": ["flowlines"],
    "network-locations": ["flowlines"],
    "landscape-locations": ["waterbodies", "flowlines"],
    "reachcode-locations": ["flowlines"],
}


def collection_doc(slug: str, rep: dict, up: dict, synced: str, items: list[dict],
                   mirror: dict, styles: list[tuple]) -> dict:
    cdir = CATALOG / slug
    layer, ltitle, _ = hydro.LAYERS[slug]
    c, a = rep["conus"][slug], rep["alaska"][slug]
    rows = c["rows"] + a["rows"]
    d0 = min(c["profile"]["featuredate"][0], a["profile"]["featuredate"][0])
    d1 = max(c["profile"]["featuredate"][1], a["profile"]["featuredate"][1])
    split = ("CONUS is split into one GeoParquet per HUC2 hydrologic region; Alaska is one file. "
             if "partitions" in c else "One GeoParquet per region. ")
    description = (
        f"{hydro.LAYER_DESCRIPTIONS[slug]} From the USGS "
        f"[{hydro.EDITION_TITLE}]({hydro.PROGRAM_PAGE}) ([doi:{hydro.DOI}]({hydro.DOI_URL})), "
        f"GeoPackage layer `{layer}`, converted to GeoParquet with every attribute kept. "
        f"{split}Each region stays in its source CRS (CONUS EPSG:6350, Alaska EPSG:3338), so "
        "read one region at a time or transform before you combine them. Read the "
        "[agent guide](AGENTS.md) before you query.")
    tiles = rep["tiles"][slug]
    assets = {
        "items": {"href": "./items.parquet", "type": PARQUET,
                  "title": "Item index (stac-geoparquet)",
                  "description": "One row per item (one per GeoParquet file), with its assets and "
                                 "extents: the stac-geoparquet mirror of the item JSON.",
                  "roles": ["collection-mirror"], **mirror},
        "pmtiles": {"href": f"./{slug}.pmtiles", "type": PMTILES,
                    "title": f"{ltitle}, PMTiles (layer: {slug})",
                    "description": f"Vector tiles of both regions, zoom {tiles['minzoom']} to "
                                   f"{tiles['maxzoom']}. " + TILE_NOTES[slug],
                    "roles": ["visual", "overview"], "file:size": tiles["file:size"],
                    "file:checksum": tiles["file:checksum"], "pmtiles:layers": [slug]},
    }
    for sid, title, desc, default, _doc in styles:
        assets[f"style-{sid}"] = style_asset(cdir / "styles" / f"{sid}.json", title, desc, default)
    thumb = thumbnail_asset(cdir, f"{styles[0][1]}, over a light basemap")
    if thumb:
        assets["thumbnail"] = thumb
    assets.update(source_assets(up, rep))
    links = [
        link("root", "../catalog.json", "application/json", ROOT_TITLE),
        link("parent", "../catalog.json", "application/json", ROOT_TITLE),
        link("self", f"{hydro.PUBLIC}/{slug}/collection.json", "application/json", coll_title(slug)),
        link("describedby", "./README.md", "text/markdown", "Collection README"),
        link("agents", "./AGENTS.md", "text/markdown", "Collection agent guide"),
        *provenance_links(),
        license_link(),
        link("pmtiles", f"./{slug}.pmtiles", PMTILES, f"{ltitle}, PMTiles (layer: {slug})",
             **{"pmtiles:layers": [slug]}),
        *[link("related", f"../{r}/collection.json", "application/json", coll_title(r))
          for r in RELATED[slug]],
        *[link("item", f"./{i['id']}/{i['id']}.json", "application/geo+json",
               i["properties"]["title"]) for i in items],
        *nav_links(f"{slug}/collection.json", coll_title(slug)),
    ]
    huc = {r: rep[r][slug]["huc"] for r in hydro.REGIONS}
    nearest = sum(h["points_in_no_huc12"] for h in huc.values())
    return {
        "type": "Collection", "stac_version": STAC,
        "stac_extensions": [EXT["portolan"], EXT["file"], EXT["table"], EXT["proj"], EXT["sci"],
                            EXT["version"], EXT["wml"]],
        "id": slug, "title": coll_title(slug), "description": description,
        "license": "other",
        "keywords": ["hydrography", "3DHP", "3D Hydrography Program", "USGS",
                     "The National Map", "elevation-derived hydrography", "NHD",
                     *KEYWORDS[slug]],
        "providers": providers(),
        "attribution": hydro.ATTRIBUTION,
        "extent": {"spatial": {"bbox": [union_bbox(c["bbox"], a["bbox"]), c["bbox"], a["bbox"]]},
                   "temporal": {"interval": [[iso_day(d0), iso_day(d1, True)]]}},
        "updated": synced,
        "version": hydro.FISCAL_YEAR,
        "sci:doi": hydro.DOI,
        "sci:citation": CITATION,
        "usgs3dhp:edition": hydro.EDITION,
        "usgs3dhp:schema_date": hydro.SCHEMA_DATE,
        "usgs3dhp:published": hydro.PUBLISHED,
        "processing_notes": (
            f"tools/fetch.py downloads `3dhp_all_<Region>_{hydro.STAMP}_GPKG.zip` for CONUS and "
            f"Alaska from `s3://{hydro.BUCKET}/{hydro.GPKG_PREFIX}` (anonymous HTTPS) and the WBD "
            "national GeoPackage. tools/build_data.py copies layer "
            f"`{layer}` with DuckDB ST_Read, checks the row count against the GeoPackage and "
            "that id3dhp is unique, drops the GeoPackage `fid`, keeps every other attribute "
            "unchanged, writes the geometry as XYZ in the source CRS"
            + (" (the M value of the first and last vertex goes to m_start and m_end)"
               if slug == "flowlines" else "")
            + ", adds huc2 and huc12 from a point on each feature joined to the WBD HUC12 "
              f"polygons ({nearest} features in no HUC12 polygon took the region of the "
              "nearest one), sorts rows on a Hilbert curve and writes GeoParquet 1.1 (zstd, "
              "bbox covering). PMTiles: tippecanoe in EPSG:3857 from both regions. The release "
              f"represents the 3DHP database as of {hydro.SCHEMA_DATE}."),
        "assets": assets,
        "item_assets": {"data": {"type": PARQUET, "roles": ["data"],
                                 "title": "GeoParquet of one region or HUC2 partition"}},
        "table:columns": columns_meta(slug, rep),
        "table:row_count": rows,
        "links": links,
    }


KEYWORDS = {
    "flowlines": ["streams", "rivers", "flow network", "hydrosequence", "stream order"],
    "waterbodies": ["lakes", "reservoirs", "rivers", "waterbodies"],
    "catchments": ["catchments", "drainage area", "watersheds"],
    "network-locations": ["confluences", "headwaters", "divergences", "hydrolocations"],
    "landscape-locations": ["springs", "sinks", "waterbody outlets", "hydrolocations"],
    "reachcode-locations": ["reach codes", "NHD", "hydrolocations"],
}
TILE_NOTES = {
    "flowlines": "Carries id3dhp, featuretype, gnisidlabel, streamorder, workunitid, onsurface, "
                 "mainstem_km (total length of the flowline's mainstem, computed for the tiles) "
                 "and minzoom. A flowline first appears at a zoom set by mainstem_km, so long "
                 "rivers show first; every flowline is in from zoom 10.",
    "waterbodies": "Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, areasqkm, "
                   "workunitid and minzoom. A waterbody first appears at a zoom set by its "
                   "area; every waterbody is in from zoom 10.",
    "catchments": "Carries id3dhp, areasqkm, totestdrainareasqkm, workunitid and minzoom.",
    "network-locations": "Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, "
                         "workunitid and minzoom; the densest points are dropped at low zooms.",
    "landscape-locations": "Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, "
                           "workunitid and minzoom; the densest points are dropped at low zooms.",
    "reachcode-locations": "Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, "
                           "workunitid and minzoom; the densest points are dropped at low zooms.",
}


# ------------------------------------------------------------------ READMEs

def fmt_size(n: int) -> str:
    return f"{n / 1e9:.2f} GB" if n >= 1e9 else f"{n / 1e6:.1f} MB"


def collection_readme(slug: str, coll: dict, rep: dict, items: list[dict], styles: list) -> str:
    layer, ltitle, _ = hydro.LAYERS[slug]
    rows = "\n".join(
        f"| [`{i['id']}`]({hydro.PUBLIC}/{slug}/{i['id']}/{i['id']}.parquet) | "
        f"{i['properties']['title']} | {i['properties']['table:row_count']:,} | "
        f"{i['properties']['proj:code']} | {fmt_size(i['assets']['data']['file:size'])} |"
        for i in sorted(items, key=lambda i: i["id"]))
    style_rows = "\n".join(f"| {t}{' (default)' if d else ''} | {desc} |"
                           for _, t, desc, d, _ in styles)
    counts = []
    for region in hydro.REGIONS:
        p = rep[region][slug]["profile"]
        counts.append(f"{p['workunitid_nhd']:,} of the {hydro.REGIONS[region]['title']} features")
    types = ""
    if "featuretype" in rep["conus"][slug]["profile"]:
        table = (hydro.FLOWLINE_TYPES if slug == "flowlines" else hydro.WATERBODY_TYPES
                 if slug == "waterbodies" else hydro.HYDROLOCATION_TYPES)
        lines = []
        for code in sorted(present(rep, slug)):
            n = sum(rep[r][slug]["profile"]["featuretype"].get(str(code), 0) for r in hydro.REGIONS)
            lines.append(f"| {code} | {table[code][0]} | {table[code][1]} | {n:,} |")
        types = ("\n## Feature types\n\nCodes and definitions from the USGS ReadMe; counts over "
                 "both regions, from this build.\n\n| `featuretype` | Label | Definition | "
                 "Features |\n|---|---|---|---|\n" + "\n".join(lines) + "\n")
    first = sorted(items, key=lambda i: i["id"])[0]["id"]
    url = f"{hydro.PUBLIC}/{slug}/{first}/{first}.parquet"
    extra = ""
    if slug == "flowlines":
        n = sum(rep[r][slug]["profile"]["with_hydrosequence"] for r in hydro.REGIONS)
        extra = (f"\n- Only {n:,} of the {coll['table:row_count']:,} flowlines carry the network "
                 "attributes (hydrosequence, levelpath, streamorder, pathlength, arbolatesum and "
                 "the rest): part of the flowlines loaded from Elevation-Derived Hydrography, "
                 "plus a few NHD connectors inside those areas. Filter on `hydrosequence IS NOT "
                 "NULL`, not on `workunitid`. See [AGENTS.md](AGENTS.md#network-topology).")
    return f"""# {coll['title']}

{nav_markdown(f'{slug}/collection.json')}

{coll['description']}

## Sources within the layer

3DHP joins Elevation-Derived Hydrography (EDH) with the retired NHD where no EDH exists ([the release](../README.md#the-release)). Imported from NHD (`workunitid = 'NHD'`): {counts[0]} and {counts[1]}.{extra}

## Files

| Item | Content | Features | CRS | Size |
|---|---|---|---|---|
{rows}

[items.parquet]({hydro.PUBLIC}/{slug}/items.parquet) indexes them (stac-geoparquet). The table is regenerated from tools/build_report.json at every build.
{types}
## Quick start

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS features
FROM read_parquet('{url}')
GROUP BY ALL ORDER BY 1;
```

More recipes, the join keys and the quirks are in [AGENTS.md](AGENTS.md).

## Columns

Every column is described in `table:columns` of [collection.json](collection.json); the descriptions quote the USGS ReadMe. The mirror adds `huc2` and `huc12`{', and `m_start` and `m_end`' if slug == 'flowlines' else ''}, and drops the GeoPackage row number `fid`.

## Map styles

All styles read [{slug}.pmtiles]({hydro.PUBLIC}/{slug}/{slug}.pmtiles). {TILE_NOTES[slug]}

| Style | What it shows |
|---|---|
{style_rows}

## Known limitations

- `huc2` and `huc12` are computed by this mirror from one point per feature; a feature that crosses a HUC12 boundary gets one of them.
- The catalog-wide limits (non-persistent `id3dhp`, two CRSs, the USGS data quality statement) are in the [catalog README](../README.md#known-limitations).

## License and attribution

U.S. public domain ([USGS copyrights and credits]({hydro.COPYRIGHT_PAGE})); the FGDC use constraint, quoted in the [catalog README](../README.md#license), asks for acknowledgment of the USGS. Cite: {CITATION}.

## Provenance

{coll['processing_notes']}
"""


def root_readme(cat: dict, colls: list[dict]) -> str:
    rows = "\n".join(
        f"| [{c['title']}]({hydro.BROWSER}/{c['id']}/collection.json) | "
        f"{c['table:row_count']:,} | [README]({c['id']}/README.md) · [AGENTS.md]({c['id']}/AGENTS.md) |"
        for c in colls)
    return f"""# {cat['title']}

{nav_markdown('catalog.json')}

{cat['description']}

## Collections

| Collection | Features | Docs |
|---|---|---|
{rows}

Feature counts come from `table:row_count` and are regenerated at every build.

## The release

- Edition: {hydro.EDITION_TITLE}, FGDC edition "{hydro.EDITION}", published {hydro.PUBLISHED}; it "represents the 3DHP dataset and the schema as of {hydro.SCHEMA_DATE_TEXT}". DOI: [{hydro.DOI}]({hydro.DOI_URL}).
- Source: the GeoPackage folder of the annual staged products, `s3://{hydro.BUCKET}/{hydro.GPKG_PREFIX}` ([HTTPS listing]({hydro.HTTPS}/?prefix={hydro.GPKG_PREFIX}&list-type=2)).
- Not mirrored: the `hydro_3dhp_all_drainagearea` layer, which has no features in either GeoPackage; the earlier {hydro.PREVIOUS_RELEASE} release; NHDPlus HR, which USGS no longer updates ([NHDPlus HR]({hydro.NHDPLUS_HR_PAGE})).

The USGS describes 3DHP as "an integrated, National, 3D-enabled hydrologic dataset derived from the USGS 3D Elevation Program (3DEP) data. For areas where Elevation-derived Hydrography (EDH) has not yet been collected, 3DHP data is supplemented by hydrographic vector data from the (retired) USGS National Hydrography Dataset (NHD)" ([ReadMe]({hydro.README_URL})).

## Known limitations

- `id3dhp` "is not persistent": it identifies a feature within this release only.
- The two regions use different CRSs (CONUS EPSG:6350, Alaska EPSG:3338). Transform before you combine geometry.
- Network attributes, catchments and network points exist only in a few EDH work units; see the [catalog agent guide](AGENTS.md#quirks-that-produce-silently-wrong-answers).
- USGS: "Attributes are not systematically verified. Attribute errors may be present." and "Topological tests have not been completed, some disconnected features are possible." (FGDC metadata, data quality section).

## How this mirror stays current

A weekly GitHub Actions job (`.github/workflows/sync.yml`, `tools/sync.py`) lists the USGS GeoPackage folder and compares it with the listing recorded at the last build. A new fiscal-year folder, or a changed ETag or size on any object of the mirrored release, opens an issue in the [repository]({hydro.REPO}/issues). The rebuild runs by hand, because the sources need more disk than a hosted runner has.

## Related catalogs

- [USGS base rasters: 3DEP elevation and Annual NLCD](https://parquetry.geomermaids.com/usgs-rasters/catalog/catalog.json): the elevation that 3DHP is derived from.
- [Geoconnex Spatial Data Catalog](https://storage.googleapis.com/harvest-geoconnex-us/stac/catalog.json): reference mainstems; every 3DHP `mainstemid` is a geoconnex.us mainstem URI.

## License

U.S. public domain ([USGS copyrights and credits]({hydro.COPYRIGHT_PAGE})). The FGDC use constraint reads: "{hydro.USE_CONSTRAINT}." Cite: {CITATION}.

Start with the [agent guide](AGENTS.md).
"""


def root_doc(colls: list[dict], synced: str) -> dict:
    return {
        "type": "Catalog", "stac_version": STAC, "stac_extensions": [EXT["portolan"]],
        "id": "usgs-3dhp", "title": ROOT_TITLE,
        "description": (
            "Mirror of the USGS [3D Hydrography Program (3DHP)]"
            f"({hydro.PROGRAM_PAGE}) annual staged product, {hydro.FISCAL_YEAR} release "
            f"([doi:{hydro.DOI}]({hydro.DOI_URL})): the national network of streams and their "
            "network attributes, waterbodies, catchments and hydrologic locations for the "
            "conterminous United States and Alaska, one collection per GeoPackage layer, as "
            "GeoParquet with PMTiles and map styles. 3DHP replaces the National Hydrography "
            "Dataset; where elevation-derived hydrography is not yet loaded it carries NHD "
            "features. Start with the [agent guide](AGENTS.md)."),
        "updated": synced,
        "links": [
            link("root", "./catalog.json", "application/json", ROOT_TITLE),
            link("self", f"{hydro.PUBLIC}/catalog.json", "application/json", ROOT_TITLE),
            link("describedby", "./README.md", "text/markdown", "Catalog README"),
            link("agents", "./AGENTS.md", "text/markdown", "Catalog agent guide"),
            link("icon", "./_assets/icon.png", "image/png",
                 "A blue branching stream network (drawn for this mirror, not a USGS logo)"),
            *provenance_links(),
            license_link(),
            *[link("child", f"./{c['id']}/collection.json", "application/json", c["title"])
              for c in colls],
            link("related", "https://parquetry.geomermaids.com/usgs-rasters/catalog/catalog.json",
                 "application/json", "USGS base rasters: 3DEP elevation and Annual NLCD"),
            link("related", "https://storage.googleapis.com/harvest-geoconnex-us/stac/catalog.json",
                 "application/json", "Geoconnex Spatial Data Catalog (reference mainstems)"),
            *nav_links("catalog.json", ROOT_TITLE),
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--src-dir", type=Path)
    args = ap.parse_args()
    rep = load_report()
    up = json.loads(UPSTREAM.read_text())
    if args.data_dir:
        refresh_schema(rep, args.data_dir)
    if args.src_dir:
        hash_sources(rep, args.src_dir)
    if args.data_dir or args.src_dir:
        REPORT.write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    synced = rep["edition"]["synced"]
    colls = []
    for slug in hydro.LAYERS:
        cdir = CATALOG / slug
        items = [item_doc(slug, r, p, rep, synced) for r in hydro.REGIONS
                 for p in parts_of(rep[r][slug])]
        for i in items:
            dump(cdir / i["id"] / f"{i['id']}.json", i)
        if args.data_dir:
            mirror = write_items_parquet(items, args.data_dir / slug / "items.parquet")
            rep.setdefault("items_parquet", {})[slug] = mirror
            REPORT.write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
        mirror = rep["items_parquet"][slug]
        styles = styles_for(slug, rep)
        for sid, *_rest, doc in styles:
            dump(cdir / "styles" / f"{sid}.json", doc)
        coll = collection_doc(slug, rep, up, synced, items, mirror, styles)
        dump(cdir / "collection.json", coll)
        (cdir / "README.md").write_text(collection_readme(slug, coll, rep, items, styles))
        colls.append(coll)
    cat = root_doc(colls, synced)
    dump(CATALOG / "catalog.json", cat)
    (CATALOG / "README.md").write_text(root_readme(cat, colls))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
