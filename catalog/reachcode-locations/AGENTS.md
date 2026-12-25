# AGENTS.md: 3DHP reach code and external connection hydrolocations

Points from GeoPackage layer `hydro_3dhp_all_rc_team`: the two ends of the reach codes kept in 3DHP, and the places where a stream leaves USGS stewardship. Same schema as the other hydrolocation layers (USGS [ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf), table 1).

## Feature types

| `featuretype` | Label | ReadMe definition |
|---|---|---|
| 9 | External Connection | "The location where a stream enters a non-USGS authoritative source managed by another entity." |
| 10 | Reachcode Start | "The location where a legacy National Hydrography Dataset (NHD) reachcode starts. Only available on legacy NHD features stored within 3DHP." |
| 11 | Reachcode End | "The location where a legacy National Hydrography Dataset (NHD) reachcode ends. Only available on legacy NHD features stored within 3DHP." |

<!-- claim: the rc_team layer holds only codes 9, 10 and 11. SELECT featuretype FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/alaska/alaska.parquet') WHERE featuretype NOT IN (9, 10, 11) -->

## Where the reach code is

The 14-digit NHD reach code itself is not a column. Neither the flowlines nor these points carry it; `universalreferenceid` is the persistent id that 3DHP gives the point. What the point tells you is where an NHD reach began or ended:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT featuretypelabel, count(*) AS points, count(universalreferenceid) AS with_reference_id,
       count(DISTINCT mainstemid) AS mainstems
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-01/conus-huc2-01.parquet')
GROUP BY ALL ORDER BY points DESC;
```

The flowline M values (`m_start`, `m_end` in [flowlines](../flowlines/AGENTS.md)) are the legacy NHD reach measures between these points.

## Files

The largest point layer: CONUS is split by HUC2 (items `conus-huc2-01` to `conus-huc2-18`, EPSG:6350), Alaska is item `alaska` (EPSG:3338). Read one region's points in a box with the `bbox` covering column, which skips most row groups:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT featuretypelabel, count(*) AS points
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-02/conus-huc2-02.parquet')
WHERE bbox.xmin BETWEEN 1600000 AND 1650000 AND bbox.ymin BETWEEN 1950000 AND 2000000
GROUP BY ALL;
```

The box is in EPSG:6350 metres, around Washington, DC.

## Quirks

- **Not only NHD.** Most points are NHD (`workunitid = 'NHD'`), but Reachcode Start and End points also occur in the EDH work units, although the ReadMe says they are "Only available on legacy NHD features", and External Connections occur in both. The Z query in the [catalog guide](../AGENTS.md#two-regions-two-crss) counts them by source in Alaska.
- **Z** is mostly 0 on NHD points, but in Alaska many NHD points carry Z; test `ST_Z(geometry) <> 0` before you read it.
- **Tiles.** [reachcode-locations.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/reachcode-locations.pmtiles) drops the densest points at low zooms; every point is present at zoom 12.

## Related collections

- [flowlines](../flowlines/AGENTS.md): the NHD flowlines these reaches were made of.
