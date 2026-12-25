# AGENTS.md: USGS 3D Hydrography Program (3DHP), FY26 annual release

Guidance for agents and scripts reading this catalog. Every claim here is quoted from a USGS source (linked) or measured from the data with a query you can rerun. The root is `https://data.source.coop/portolan-mirrors/usgs-3dhp/catalog.json`.

## What this catalog holds

One collection per layer of the USGS 3DHP GeoPackages ([ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf), "Product Details"), each holding both regions, the conterminous United States (CONUS) and Alaska:

| Collection | GeoPackage layer | What a row is |
|---|---|---|
| [flowlines](flowlines/AGENTS.md) | `hydro_3dhp_all_flowline` | One stretch of the flow network, with the network attributes |
| [waterbodies](waterbodies/AGENTS.md) | `hydro_3dhp_all_waterbody` | One river, canal, lake, or ocean or Great Lake polygon |
| [catchments](catchments/AGENTS.md) | `hydro_3dhp_all_catchment` | The area draining to one flowline (elevation-derived areas only) |
| [network-locations](network-locations/AGENTS.md) | `hydro_3dhp_all_network` | A confluence, divergence, headwater, terminus or catchment outlet |
| [landscape-locations](landscape-locations/AGENTS.md) | `hydro_3dhp_all_landscape` | A waterbody outlet, spring or sink |
| [reachcode-locations](reachcode-locations/AGENTS.md) | `hydro_3dhp_all_rc_team` | The start or end of a legacy NHD reach code, or an external connection |

The seventh layer, `hydro_3dhp_all_drainagearea`, has no features in either GeoPackage, so it is not mirrored. `tools/build_data.py` stops if that changes.

Each collection has one STAC item per GeoParquet file: `conus-huc2-NN` (one per HUC2 hydrologic region) for the large CONUS layers, `conus` for the small ones, and `alaska`. The file of item `<id>` is `https://data.source.coop/portolan-mirrors/usgs-3dhp/<collection>/<id>/<id>.parquet`, and `<collection>/items.parquet` lists the items.

## Two regions, two CRSs

The GeoParquet keeps the source CRS of each GeoPackage: CONUS is EPSG:6350 (NAD83(2011) / Conus Albers), Alaska is EPSG:3338 (NAD83 / Alaska Albers). Both are equal-area projections in metres, so `ST_Area` and `ST_Length` on the geometry give square metres and metres. Do not mix the two regions in one geometry operation; transform first:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;
SELECT id3dhp, featuretypelabel,
       ST_AsText(ST_Transform(geometry, 'EPSG:3338', 'EPSG:4326')) AS wgs84
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/alaska/alaska.parquet')
WHERE featuretypelabel = 'Spring'
LIMIT 3;
```

The geometry is XYZ. The Z values are metres (NAVD88, FGDC metadata). On EDH features Z is the 3DEP-derived elevation. On features imported from NHD it is mostly 0, but not always; count before you read elevations:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, featuretypelabel, count(*) AS points,
       count(*) FILTER (ST_Z(geometry) <> 0) AS with_z
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/alaska/alaska.parquet')
GROUP BY ALL ORDER BY ALL;
```

The PMTiles are in Web Mercator, as every tileset is.

## Reading several partitions

DuckDB cannot glob over HTTPS, so list the files. The item index gives the list:

```sql
INSTALL httpfs; LOAD httpfs;
SET VARIABLE files = (
  SELECT list('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/' || id || '/' || id || '.parquet')
  FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/items.parquet')
  WHERE id LIKE 'conus-huc2-%');
SELECT huc2, featuretypelabel, count(*) AS waterbodies, round(sum(areasqkm)) AS km2
FROM read_parquet(getvariable('files'))
GROUP BY ALL ORDER BY huc2, featuretypelabel;
```

Every file has a `bbox` covering column, and rows are sorted on a Hilbert curve, so a filter on `bbox.xmin` / `bbox.ymin` (in the file's CRS) reads only the matching row groups.

## Join keys

| From | Column | To | Column | Notes |
|---|---|---|---|---|
| flowlines | `catchmentid3dhp` | catchments | `id3dhp` | Many flowlines to one catchment. Null where no catchment is loaded |
| flowlines | `flowpathid3dhp` | catchments | `id3dhp` | Defined for the main path through the catchment, but null on every flowline in this release |
| flowlines | `waterbodyid3dhp` | waterbodies | `id3dhp` | Waterbody connectors only |
| flowlines | `dnhydrosequence` | flowlines | `hydrosequence` | The next flowline downstream; unique only within one network (one EDH `workunitid` plus its NHD connectors), so keep EDH work units apart but do not require equal `workunitid` |
| any | `mainstemid` | any | `mainstemid` | A geoconnex.us mainstem URI, shared by every feature of one river |
| any | `huc12` | WBD HUC12 | `huc12` | Added by this mirror from a point on each feature |

`id3dhp` is unique within each collection and region in this release (`tools/build_data.py` checks it), but the USGS calls it "a base-36 7-digit alphanumeric unique identifier that is not persistent". Do not join it to another release.

## Quirks that produce silently wrong answers

- **Most flowlines have no network attributes.** `hydrosequence`, `levelpath`, `streamorder`, `pathlength`, `arbolatesum` and the other derivatives are filled on part of the flowlines loaded from Elevation-Derived Hydrography (EDH, `workunitid` other than `NHD`) and on 10 NHD connectors inside those networks; everywhere else they are null in this release. Filter on `hydrosequence IS NOT NULL`. See [flowlines/AGENTS.md](flowlines/AGENTS.md#network-topology).
- **`hydrosequence` repeats across work units.** The ReadMe calls it "Nationally unique", but in this release it is unique only within one network (one EDH `workunitid` and its NHD connectors). Never join two networks on it.
  <!-- claim: the Pennsylvania work unit and the Alaska work units reuse hydrosequence values (the query returns a row only if they share none). SELECT 'no repeat' FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet') a JOIN read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet') b USING (hydrosequence)) WHERE n = 0 -->
- **`mainstemid` has two URI prefixes**: `https://geoconnex.us/ref/mainstems/` and `https://geoconnex.us/usgs/mainstems/`. Compare whole values, not the numeric tail.
  <!-- claim: mainstemid uses only these two prefixes. SELECT mainstemid FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet') WHERE mainstemid NOT LIKE 'https://geoconnex.us/ref/mainstems/%' AND mainstemid NOT LIKE 'https://geoconnex.us/usgs/mainstems/%' -->
- **`featuretype` codes mean different things in different layers.** Flowline code 3 is Drainageway, waterbody code 3 is Lake, and hydrolocation code 3 is Waterbody Outlet. Use `featuretypelabel` or the code list in each collection's `table:columns`.
- **Z of 0 means no elevation**, not sea level. It is the usual value on NHD features; drop zeros before you read elevations.
- **Flowline M values** are not in the GeoParquet geometry (GeoParquet has no M); the first and last vertex M are in `m_start` and `m_end`.

## Provenance and currency

Converted from `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/` by the scripts in the [source repository](https://github.com/portolan-mirrors/usgs-3dhp). Each collection records the edition (`version`, `usgs3dhp:edition`), the DOI (`sci:doi`) and the citation (`sci:citation`). A weekly check opens an issue in the repository when USGS posts a new fiscal-year release or changes an object of this one.

## Related catalogs

- [USGS base rasters](https://parquetry.geomermaids.com/usgs-rasters/catalog/catalog.json): 3DEP elevation, from which the EDH flowlines are derived.
- [Geoconnex](https://storage.googleapis.com/harvest-geoconnex-us/stac/catalog.json): reference mainstems, the targets of `mainstemid`.
