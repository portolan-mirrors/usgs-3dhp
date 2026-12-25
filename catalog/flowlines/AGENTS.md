# AGENTS.md: 3DHP flowlines

The 3DHP flow network: one row per flowline, from GeoPackage layer `hydro_3dhp_all_flowline`. Column meanings are in `table:columns` of [collection.json](collection.json) and quote the USGS [ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf) (table 3). The [catalog guide](../AGENTS.md) covers the two CRSs and how to read several files.

## Files

- CONUS: one file per HUC2 region, items `conus-huc2-01` to `conus-huc2-18`, EPSG:6350.
- Alaska: item `alaska`, EPSG:3338.
- `huc2` and `huc12` are added by this mirror from a point on each flowline. A flowline that crosses a region boundary sits in the file of the region that holds that point, so a river that crosses regions spans several files.

## Network topology

The network attributes come from the flow network table that 3DHP derives for elevation-derived (EDH) data ("3DHP data ingested from EDH sources includes catchments and flowline network derivative attributes", ReadMe):

| Column | Meaning (ReadMe) | Use |
|---|---|---|
| `hydrosequence` | "places the reach in hydrologic sequence. If a path exists between two flowlines, the upstream flowline will have a larger hydrosequence value" | Node id for traces |
| `dnhydrosequence` | "Downstream mainstem hydrologic sequence number" | Edge to the next flowline downstream; 0 at a terminal flowline |
| `uphydrosequence` | "Hydrologic sequence number of upstream mainstem drain" | Edge to the next flowline upstream on the main path |
| `levelpath` | Hydrosequence of the most downstream flowline on the same level path | Groups one river from source to mouth |
| `dnlevelpath`, `uplevelpath` | Downstream and upstream mainstem level path | Walk from a tributary to the river it joins |
| `terminalpath` | Hydrosequence of the terminal flowline of the basin | Every flowline of one basin shares it |
| `pathlength` | Distance (km) to the terminal flowline along the main path | River kilometre |
| `arbolatesum` | "The sum of the lengths of every upstream feature in the flownetwork, as well as the length of the current feature" | Check a trace: it equals the traced length |
| `startflag`, `terminalflag` | 1 for headwater and terminal flowlines | |
| `divergence` | 0 none, 1 main path, 2 minor path through a divergence | Keep `divergence <> 2` for a dendritic trace |
| `streamorder`, `streamcalculator`, `streamlevel` | Strahler order, order along diverted paths, stream level | Styling and filtering |
| `catchmentid3dhp` | The catchment the flowline drains to | Join to [catchments](../catchments/AGENTS.md) |
| `flowpathid3dhp` | The catchment, "only flowlines along the main path" | Null on every flowline in this release |

Two facts about this release decide whether a network query works:

1. **The attributes exist only on EDH flowlines.** On flowlines imported from NHD (`workunitid = 'NHD'`) the network attributes are null, apart from 10 connector flowlines on the rivers of EDH work units (the Juniata, Holston, Koyukuk and some of its tributaries). Those carry the numbering of the EDH network they sit on; on the Juniata, the connector `288F1S` is that network's terminal flowline (`hydrosequence` 1). Not every EDH work unit has the attributes either: Alaska work unit `19050401` has none. Select network flowlines with `hydrosequence IS NOT NULL`, not with `workunitid`.

<!-- claim: Alaska work unit 19050401 has no network attributes. SELECT id3dhp FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet') WHERE workunitid = '19050401' AND hydrosequence IS NOT NULL -->
<!-- claim: the Juniata connector 288F1S is an NHD flowline and the terminal flowline (hydrosequence 1, dnhydrosequence 0) of its network. SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet') WHERE id3dhp = '288F1S' AND workunitid = 'NHD' AND hydrosequence = 1 AND dnhydrosequence = 0) WHERE n <> 1 -->

The ReadMe says NHDPlus HR value-added attributes were loaded into 3DHP ([publication](https://doi.org/10.5066/p94h0dag)), but this staged product does not carry them. Count what you have before you trace:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT workunitid, count(*) AS flowlines, count(hydrosequence) AS with_network
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet')
GROUP BY ALL ORDER BY with_network DESC;
```

<!-- claim: in HUC2 02 only one NHD-sourced flowline, a Juniata River connector, carries a hydrosequence. SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet') WHERE workunitid = 'NHD' AND hydrosequence IS NOT NULL) WHERE n > 1 -->

2. **`hydrosequence` is unique only within one network.** Two EDH work units can reuse the same numbers, so a trace reads one network: one EDH `workunitid` plus the NHD connectors that carry its numbering. The work units that carry network attributes:

```sql
INSTALL httpfs; LOAD httpfs;
SET VARIABLE files = (
  SELECT list('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/' || id || '/' || id || '.parquet')
  FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/items.parquet')
  WHERE id LIKE 'conus-%');
SELECT workunitid, any_value(huc2) AS huc2, count(*) AS flowlines,
       count(DISTINCT hydrosequence) AS hydrosequences
FROM read_parquet(getvariable('files'))
WHERE hydrosequence IS NOT NULL
GROUP BY ALL ORDER BY workunitid;
```

<!-- claim: within one work unit, hydrosequence is unique. SELECT workunitid, hydrosequence, count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet') WHERE hydrosequence IS NOT NULL GROUP BY ALL HAVING count(*) > 1 -->

## Upstream trace from a gage

[USGS 01559000, Juniata River at Huntingdon, PA](https://waterdata.usgs.gov/monitoring-location/USGS-01559000/) sits in EDH work unit `300269`, in HUC2 02. Its position (-78.018867, 40.484738) is from the [USGS Water Data API](https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-01559000). The query takes the network of work unit `300269` with its one NHD connector in this file (the only NHD flowline of HUC2 02 with a `hydrosequence`, checked above), snaps the gage to the nearest flowline within 300 m, then follows `dnhydrosequence` upstream with a recursive CTE. Its first column, `trace_mismatch`, returns 0 when the traced length equals `arbolatesum`:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;
CREATE OR REPLACE TABLE wu AS
SELECT * FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet')
WHERE hydrosequence IS NOT NULL AND workunitid IN ('300269', 'NHD');
CREATE OR REPLACE TABLE start AS
SELECT id3dhp, gnisidlabel, hydrosequence, arbolatesum
FROM wu
WHERE ST_DWithin(geometry, ST_Transform(ST_Point(-78.018867, 40.484738), 'EPSG:4326', 'EPSG:6350'), 300)
ORDER BY ST_Distance(geometry, ST_Transform(ST_Point(-78.018867, 40.484738), 'EPSG:4326', 'EPSG:6350'))
LIMIT 1;
CREATE OR REPLACE TABLE upstream AS
WITH RECURSIVE up(hs) AS (
  SELECT hydrosequence FROM start
  UNION
  SELECT wu.hydrosequence FROM wu JOIN up ON wu.dnhydrosequence = up.hs
)
SELECT wu.* FROM wu JOIN up ON wu.hydrosequence = up.hs;
SELECT CASE WHEN abs(sum(u.lengthkm) - any_value(s.arbolatesum)) <= 0.1 THEN 0 ELSE 1 END AS trace_mismatch,
       s.id3dhp AS gage_flowline, s.gnisidlabel, count(*) AS upstream_flowlines,
       round(sum(u.lengthkm), 1) AS traced_km, round(any_value(s.arbolatesum), 1) AS arbolatesum_km,
       count(*) FILTER (u.startflag = 1) AS headwaters,
       (SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/catchments/conus/conus.parquet')
        WHERE id3dhp IN (SELECT catchmentid3dhp FROM upstream)) AS catchments,
       (SELECT round(sum(areasqkm), 1) FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/catchments/conus/conus.parquet')
        WHERE id3dhp IN (SELECT catchmentid3dhp FROM upstream)) AS catchment_km2
FROM upstream u, start s
GROUP BY ALL;
```

It returns the gage flowline `2GP20J` (Juniata River) with 44,422 upstream flowlines and a traced length of 5,604.1 km, equal to its `arbolatesum` of 5,604.1 km: the USGS's own sum of every upstream length, which is the check that the trace is complete. The upstream catchments join on `catchmentid3dhp`: 20,371 catchments, 1,669.3 km².

The sum of those catchments is smaller than the drainage area NWIS gives for the gage (816 square miles, [Water Data API](https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-01559000)). `totestdrainareasqkm` of the gage catchment is the USGS estimate of the whole upstream area. This mirror has not found a USGS statement of why the two differ.

A downstream trace follows `dnhydrosequence` the other way (`JOIN down ON wu.hydrosequence = down.dn`) until it reaches 0 or the work unit edge.

## Other quirks

- **Geometry.** The source is XYZM. The geometry keeps X, Y and Z; `m_start` and `m_end` keep the M of the first and last vertex. On NHD flowlines M is the legacy NHD reach measure and Z is mostly 0, though some Alaska NHD flowlines carry Z; on EDH flowlines Z is the 3DEP-derived elevation and M is 0. The ReadMe defines `flowdirection` 1 as "Flow direction is in digitized direction, and z-values on vertices flow downslope".
- **Waterbody connectors** (`featuretype` 5) are abstract paths through a waterbody, not mapped channels. Drop them, and the other connector types 4, 6 and 7, when you measure channel length.
- **`lengthkm` is the USGS length.** `ST_Length(geometry) / 1000` (2D length in the file's CRS) agrees with it within 10 m on all but 13 of the 3,278,591 Alaska flowlines; the largest gap is 2.6 km (the query after this list). CONUS is not measured here.
- **Names.** `gnisidlabel` is null where the flowline has no GNIS name.
- **Tiles.** [flowlines.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/flowlines.pmtiles) carries `mainstem_km`, the summed `lengthkm` of the flowline's mainstem, computed for the tiles only. It is not in the GeoParquet.

Alaska flowlines whose `ST_Length` differs from `lengthkm` by more than 10 m beyond the 13 above, then the count, the largest gap and the total (the first column returns 0):

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT greatest(count(*) FILTER (abs(ST_Length(geometry) / 1000 - lengthkm) > 0.01) - 13, 0) AS beyond_13,
       count(*) FILTER (abs(ST_Length(geometry) / 1000 - lengthkm) > 0.01) AS over_10_m,
       round(max(abs(ST_Length(geometry) / 1000 - lengthkm)), 2) AS max_gap_km, count(*) AS flowlines
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet');
```

## Related collections

- [catchments](../catchments/AGENTS.md) via `catchmentid3dhp`.
- [waterbodies](../waterbodies/AGENTS.md) via `waterbodyid3dhp`.
- [network-locations](../network-locations/AGENTS.md): the confluences, divergences and headwaters of the same network, located by geometry, with no flowline id.
