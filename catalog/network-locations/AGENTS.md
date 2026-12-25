# AGENTS.md: 3DHP network hydrolocations

Points on the flow network, from GeoPackage layer `hydro_3dhp_all_network`. The layer uses the hydrolocation table of the USGS [ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf) (tables 1 and 2); the same schema serves [landscape-locations](../landscape-locations/AGENTS.md) and [reachcode-locations](../reachcode-locations/AGENTS.md), with different `featuretype` codes.

## Feature types

| `featuretype` | Label | ReadMe definition |
|---|---|---|
| 1 | Catchment Outlet | "The location where water flows out of a catchment." |
| 2 | Confluence | "The location where two flowlines converge." |
| 4 | Divergence | "The location where flow splits into two or more downstream flowlines." |
| 5 | Terminus | "The location where a network ends at the ocean or large lake." |
| 6 | Headwater | "The location where a river is thought to begin." |

<!-- claim: the network layer holds only codes 1, 2, 4, 5 and 6. SELECT featuretype FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/conus/conus.parquet') WHERE featuretype NOT IN (1, 2, 4, 5, 6) -->

Like the catchments, these points come with Elevation-Derived Hydrography, so they cover the EDH work units only:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT workunitid, featuretypelabel, count(*) AS points
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/conus/conus.parquet')
GROUP BY ALL ORDER BY workunitid, points DESC;
```

## Joining to flowlines

The points carry no flowline id. Join by geometry, in the same CRS: a confluence lies on the end of the flowlines that meet there. The flowlines that end within a metre of each confluence of one work unit (flowlines are MultiLineStrings with one part, so `ST_Dump(geometry)[1].geom` is the line):

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
WITH p AS (
  SELECT id3dhp, geometry FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/conus/conus.parquet')
  WHERE featuretypelabel = 'Confluence' AND workunitid = '300287'),
f AS (
  SELECT id3dhp, gnisidlabel, ST_EndPoint(ST_Dump(geometry)[1].geom) AS tail
  FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-06/conus-huc2-06.parquet')
  WHERE workunitid = '300287')
SELECT p.id3dhp AS confluence, count(*) AS inflowing_flowlines
FROM p JOIN f ON ST_DWithin(p.geometry, f.tail, 1.0)
GROUP BY ALL ORDER BY inflowing_flowlines DESC LIMIT 5;
```

`mainstemid` is a shared key: a point and the flowlines of the same river carry the same geoconnex.us URI.

## Quirks

- **`universalreferenceid`** is the USGS "Persistent identifier appropriate for the hydrologic location type". It is the field to store if you need to find the point again in a later release; `id3dhp` is not persistent.
- **Z.** Points are XYZ; Z is the elevation of the point on EDH data.
- Two files: item `conus` (EPSG:6350) and item `alaska` (EPSG:3338).

## Related collections

- [flowlines](../flowlines/AGENTS.md): the network these points sit on.
- [catchments](../catchments/AGENTS.md): each `Catchment Outlet` is where a catchment drains.
