# AGENTS.md: 3DHP waterbodies

Rivers, canals, lakes, and oceans or Great Lakes as polygons, from GeoPackage layer `hydro_3dhp_all_waterbody`. Column meanings are in `table:columns` of [collection.json](collection.json), quoted from the USGS [ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf) (tables 7 and 8). The [catalog guide](../AGENTS.md) covers the two CRSs and how to read several files.

## Files

CONUS is split by HUC2 (items `conus-huc2-01` to `conus-huc2-18`, EPSG:6350); Alaska is item `alaska` (EPSG:3338). A large lake or a coastal ocean polygon sits in the one file whose HUC2 holds its point on surface.

## Feature types

`featuretype` codes (ReadMe table 8): 1 River ("A body of flowing water"), 2 Canal, 3 Lake ("Includes natural and manmade lakes, ponds and reservoirs"), 4 Ocean or Great Lake ("Serves as the terminus of network features and as the land/water boundary at oceans or great lakes"). The ReadMe defines only these four, so a reservoir is a Lake, and NHD types such as swamp/marsh have no code here.

<!-- claim: featuretype holds only the four ReadMe codes. SELECT featuretype FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/alaska/alaska.parquet') WHERE featuretype NOT IN (1, 2, 3, 4) -->

## Recipes

The largest named lakes of one HUC2 region (HUC2 04, Great Lakes, so the Great Lakes themselves are type 4 and drop out):

```sql
INSTALL httpfs; LOAD httpfs;
SELECT gnisidlabel, round(areasqkm, 1) AS km2, huc12
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-04/conus-huc2-04.parquet')
WHERE featuretype = 3 AND gnisidlabel IS NOT NULL
ORDER BY areasqkm DESC
LIMIT 10;
```

The flowlines that pass through one lake join on `waterbodyid3dhp`. Here, Alaska's largest lake by area:

```sql
INSTALL httpfs; LOAD httpfs;
WITH lake AS (
  SELECT id3dhp, gnisidlabel FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/alaska/alaska.parquet')
  WHERE featuretype = 3 ORDER BY areasqkm DESC LIMIT 1)
SELECT lake.gnisidlabel, f.featuretypelabel, count(*) AS flowlines, round(sum(f.lengthkm), 1) AS km
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet') f
JOIN lake ON f.waterbodyid3dhp = lake.id3dhp
GROUP BY ALL;
```

## Quirks

- **Area.** `areasqkm` is the USGS value; `shape_Area` is the source geodatabase's area in square metres of the source CRS. Both CRSs are equal-area, so `ST_Area(geometry) / 1e6` agrees with `areasqkm` to within 1% (plus 0.001 km²); the first query after this list counts the Alaska waterbodies outside that.
- **Z.** The geometry is XYZ. Z is 0 on the NHD-sourced polygons (`workunitid = 'NHD'`) of HUC2 01; in Alaska some NHD polygons carry Z, so count before you rely on it (the second query after this list, and the third for HUC2 01).
- **Rivers as polygons.** Type 1 polygons are the banks of wide rivers. The flow network runs through them as waterbody connector flowlines; use [flowlines](../flowlines/AGENTS.md) for lengths and topology.
- **Tiles.** [waterbodies.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/waterbodies.pmtiles) brings each polygon in at a zoom set by its area, so the smallest ponds appear only from zoom 10.

Alaska waterbodies whose `ST_Area` and `areasqkm` differ by more than 1% plus 0.001 km² (this returns 0):

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT count(*) FILTER (abs(ST_Area(geometry) / 1e6 - areasqkm) > 0.01 * areasqkm + 0.001) AS outside_1_pct, count(*) AS waterbodies
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/alaska/alaska.parquet');
```

Count the Alaska waterbodies that carry Z, by source (`ST_ZMax`, since `ST_Z` takes only points):

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS waterbodies,
       count(*) FILTER (ST_ZMax(geometry) <> 0) AS with_z
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/alaska/alaska.parquet')
GROUP BY ALL ORDER BY ALL;
```

The same count for HUC2 01, where every NHD polygon has Z 0:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS waterbodies,
       count(*) FILTER (ST_ZMax(geometry) <> 0) AS with_z
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-01/conus-huc2-01.parquet')
GROUP BY ALL ORDER BY ALL;
```

## Related collections

- [flowlines](../flowlines/AGENTS.md): `flowlines.waterbodyid3dhp = waterbodies.id3dhp`.
- [landscape-locations](../landscape-locations/AGENTS.md): the waterbody outlets, located by geometry.
