# AGENTS.md: 3DHP catchments

The land area that drains to each flowline, from GeoPackage layer `hydro_3dhp_all_catchment`, with its own area and the estimated area of everything upstream. Column meanings are in `table:columns` of [collection.json](collection.json), quoted from the USGS [ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf) (table 5).

## Coverage: elevation-derived areas only

Catchments exist only where Elevation-Derived Hydrography (EDH) has been loaded: "3DHP data ingested from EDH sources includes catchments and flowline network derivative attributes" (ReadMe). Most of the country has no catchment in this release. The work units that have them:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT 'conus' AS region, workunitid, count(*) AS catchments, round(sum(areasqkm)) AS km2
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/catchments/conus/conus.parquet') GROUP BY ALL
UNION ALL
SELECT 'alaska', workunitid, count(*), round(sum(areasqkm))
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/catchments/alaska/alaska.parquet') GROUP BY ALL
ORDER BY 1, 2;
```

Two files: item `conus` (EPSG:6350) and item `alaska` (EPSG:3338).

## Join to the network

`catchments.id3dhp` is the key. Flowlines point at it twice ([ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf), table 3):

- `flowlines.catchmentid3dhp`: "All flowlines within an aggregate catchment will be identified in catchmentid3dhp."
- `flowlines.flowpathid3dhp`: "Only flowlines along the main path through an aggregate catchment will be identified in flowpathid3dhp."

So one catchment has many flowlines, and one main path. In this release `flowpathid3dhp` is null on every flowline, so only `catchmentid3dhp` joins. The Alaska catchments that drain the most flowline length:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT c.id3dhp, round(c.areasqkm, 3) AS km2, round(c.totestdrainareasqkm, 1) AS upstream_km2,
       count(*) AS flowlines, round(sum(f.lengthkm), 2) AS flowline_km
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/catchments/alaska/alaska.parquet') c
JOIN read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet') f
  ON f.catchmentid3dhp = c.id3dhp
GROUP BY ALL ORDER BY flowline_km DESC LIMIT 5;
```

<!-- claim: every catchment id that a CONUS flowline names exists in the CONUS catchments. SELECT DISTINCT f.catchmentid3dhp FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet') f WHERE f.catchmentid3dhp IS NOT NULL AND f.catchmentid3dhp NOT IN (SELECT id3dhp FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/catchments/conus/conus.parquet')) -->

<!-- claim: flowpathid3dhp is null on every flowline of the files that hold the EDH work units. SELECT id3dhp FROM read_parquet(['https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet', 'https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet', 'https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-06/conus-huc2-06.parquet']) WHERE flowpathid3dhp IS NOT NULL -->

## Quirks

- **`totestdrainareasqkm`** is "Total estimated drainage area of all upstream catchments". A sum of `areasqkm` counts only the catchments that are in this release, so at a gage it can come out lower than `totestdrainareasqkm`. The [flowlines guide](../flowlines/AGENTS.md#upstream-trace-from-a-gage) compares the two for one gage.
- **Raster edges.** The catchments come from a raster ("hydro-enforced DEM for generation of the catchment raster and feature class", FGDC lineage), so their edges follow grid cells.
- **Z.** The geometry is XYZ, as in the GeoPackage.

## Related collections

- [flowlines](../flowlines/AGENTS.md) via `catchmentid3dhp`.
- [network-locations](../network-locations/AGENTS.md): `Catchment Outlet` points mark where water leaves each catchment.
