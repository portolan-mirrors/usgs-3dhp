# AGENTS.md: 3DHP landscape hydrolocations

Points where water leaves a waterbody, emerges from the ground or disappears into it, from GeoPackage layer `hydro_3dhp_all_landscape`. Same schema as the other hydrolocation layers (USGS [ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf), table 1).

## Feature types

| `featuretype` | Label | ReadMe definition |
|---|---|---|
| 3 | Waterbody Outlet | "The location where water flows out of a waterbody." |
| 7 | Spring | "A place where water emerges naturally from the ground." |
| 8 | Sink | "The location where a stream enters an underground conduit, terminates in an isolated sink or depression. Represents the low point to which water flows within a closed basin." |

<!-- claim: the landscape layer holds only codes 3, 7 and 8. SELECT featuretype FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/conus/conus.parquet') WHERE featuretype NOT IN (3, 7, 8) -->

Unlike the network points, this layer is national: springs and sinks come from NHD where no EDH exists. Coverage is uneven. The arid West holds most springs, and the Florida springs are not points here (Silver Springs, Florida, is absent; the `Silver Springs` points are in the West). Springs per HUC2 region:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT huc2, count(*) FILTER (featuretypelabel = 'Spring') AS springs,
       count(*) FILTER (featuretypelabel = 'Sink') AS sinks,
       count(*) FILTER (workunitid = 'NHD') AS from_nhd
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/conus/conus.parquet')
GROUP BY ALL ORDER BY huc2;
```

## Recipes

Named springs within 25 km of a point (here Ash Meadows, Nevada), in the CONUS CRS:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;
SELECT gnisidlabel, round(ST_Distance(geometry, ST_Transform(ST_Point(-116.33, 36.42), 'EPSG:4326', 'EPSG:6350')) / 1000, 1) AS km
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/conus/conus.parquet')
WHERE featuretypelabel = 'Spring' AND gnisidlabel IS NOT NULL
  AND ST_DWithin(geometry, ST_Transform(ST_Point(-116.33, 36.42), 'EPSG:4326', 'EPSG:6350'), 25000)
ORDER BY km;
```

## Quirks

- **Waterbody outlets carry no waterbody id.** Find the waterbody by geometry: the outlet lies on its edge, so test `ST_DWithin(outlet, waterbody, 1)` in one CRS.
- **Z is 0** on the NHD-sourced points (`workunitid = 'NHD'`) and is the elevation on the EDH points.
- Two files: item `conus` (EPSG:6350) and item `alaska` (EPSG:3338).

Alaska points whose Z contradicts their source, NHD points with a Z or EDH points without one (this returns 0):

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT count(*) FILTER ((workunitid = 'NHD') = (ST_Z(geometry) <> 0)) AS contradicting,
       count(*) FILTER (workunitid = 'NHD') AS nhd_points, count(*) FILTER (workunitid <> 'NHD') AS edh_points
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/alaska/alaska.parquet');
```

## Related collections

- [waterbodies](../waterbodies/AGENTS.md) for the outlets' waterbodies.
- [flowlines](../flowlines/AGENTS.md): the network around these points, joined by geometry.
