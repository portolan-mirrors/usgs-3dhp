# 3DHP flowlines, conterminous US and Alaska (FY26)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/collection.json) · [Source repository](https://github.com/portolan-mirrors/usgs-3dhp) · [Report a problem](https://github.com/portolan-mirrors/usgs-3dhp/issues) · [Hosting repository](https://source.coop/portolan-mirrors/usgs-3dhp)

The 3DHP flow network: channel lines, canals, drainageways and the connectors that join them, with the network derivative attributes (hydrosequence, level path, stream order, path length, arbolate sum) that let a query walk the network upstream or downstream. From the USGS [3D Hydrography Program](https://www.usgs.gov/3d-hydrography-program) 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release) ([doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), GeoPackage layer `hydro_3dhp_all_flowline`, converted to GeoParquet with every attribute kept. CONUS is split into one GeoParquet per HUC2 hydrologic region; Alaska is one file. Each region stays in its source CRS (CONUS EPSG:6350, Alaska EPSG:3338), so read one region at a time or transform before you combine them. Read the [agent guide](AGENTS.md) before you query.

## What the data describes

The 3DHP flow network: channel lines, canals, drainageways and the connectors that join them, with the network derivative attributes (hydrosequence, level path, stream order, path length, arbolate sum) that let a query walk the network upstream or downstream.

The USGS describes 3DHP as "an integrated, National, 3D-enabled hydrologic dataset derived from the USGS 3D Elevation Program (3DEP) data. For areas where Elevation-derived Hydrography (EDH) has not yet been collected, 3DHP data is supplemented by hydrographic vector data from the (retired) USGS National Hydrography Dataset (NHD)" ([ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf)). This collection is the FY26 annual staged product (2025 Annual, [doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), which "represents the 3DHP dataset and the schema as of September 30, 2025".

- Conterminous United States: 24,575,558 features, 24,499,506 of them imported from NHD (`workunitid = 'NHD'`).
- Alaska: 3,278,591 features, 3,241,007 of them imported from NHD (`workunitid = 'NHD'`).
- Only 91,006 of the 27,854,149 flowlines carry the network attributes (hydrosequence, levelpath, streamorder, pathlength, arbolatesum and the rest): part of the flowlines loaded from Elevation-Derived Hydrography, plus a few NHD connectors inside those areas. Filter on `hydrosequence IS NOT NULL`, not on `workunitid`. See [AGENTS.md](AGENTS.md#network-topology).

## Files

| Item | Content | Features | CRS | Size |
|---|---|---|---|---|
| [`alaska`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet) | Flowlines, Alaska | 3,278,591 | EPSG:3338 | 1.37 GB |
| [`conus-huc2-01`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-01/conus-huc2-01.parquet) | Flowlines, HUC2 01 New England Region (Conterminous United States) | 492,641 | EPSG:6350 | 157.8 MB |
| [`conus-huc2-02`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-02/conus-huc2-02.parquet) | Flowlines, HUC2 02 Mid Atlantic Region (Conterminous United States) | 982,286 | EPSG:6350 | 377.4 MB |
| [`conus-huc2-03`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-03/conus-huc2-03.parquet) | Flowlines, HUC2 03 South Atlantic-Gulf Region (Conterminous United States) | 2,595,982 | EPSG:6350 | 874.9 MB |
| [`conus-huc2-04`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-04/conus-huc2-04.parquet) | Flowlines, HUC2 04 Great Lakes Region (Conterminous United States) | 723,938 | EPSG:6350 | 280.3 MB |
| [`conus-huc2-05`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-05/conus-huc2-05.parquet) | Flowlines, HUC2 05 Ohio Region (Conterminous United States) | 2,625,801 | EPSG:6350 | 899.2 MB |
| [`conus-huc2-06`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-06/conus-huc2-06.parquet) | Flowlines, HUC2 06 Tennessee Region (Conterminous United States) | 457,702 | EPSG:6350 | 187.9 MB |
| [`conus-huc2-07`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-07/conus-huc2-07.parquet) | Flowlines, HUC2 07 Upper Mississippi Region (Conterminous United States) | 921,986 | EPSG:6350 | 468.7 MB |
| [`conus-huc2-08`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-08/conus-huc2-08.parquet) | Flowlines, HUC2 08 Lower Mississippi Region (Conterminous United States) | 1,224,212 | EPSG:6350 | 465.7 MB |
| [`conus-huc2-09`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-09/conus-huc2-09.parquet) | Flowlines, HUC2 09 Souris-Red-Rainy Region (Conterminous United States) | 107,288 | EPSG:6350 | 63.7 MB |
| [`conus-huc2-10`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-10/conus-huc2-10.parquet) | Flowlines, HUC2 10 Missouri Region (Conterminous United States) | 3,085,159 | EPSG:6350 | 1.40 GB |
| [`conus-huc2-11`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-11/conus-huc2-11.parquet) | Flowlines, HUC2 11 Arkansas-White-Red Region (Conterminous United States) | 1,528,549 | EPSG:6350 | 681.6 MB |
| [`conus-huc2-12`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-12/conus-huc2-12.parquet) | Flowlines, HUC2 12 Texas-Gulf Region (Conterminous United States) | 1,100,209 | EPSG:6350 | 429.6 MB |
| [`conus-huc2-13`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-13/conus-huc2-13.parquet) | Flowlines, HUC2 13 Rio Grande Region (Conterminous United States) | 655,452 | EPSG:6350 | 283.2 MB |
| [`conus-huc2-14`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-14/conus-huc2-14.parquet) | Flowlines, HUC2 14 Upper Colorado Region (Conterminous United States) | 782,270 | EPSG:6350 | 284.0 MB |
| [`conus-huc2-15`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-15/conus-huc2-15.parquet) | Flowlines, HUC2 15 Lower Colorado Region (Conterminous United States) | 912,424 | EPSG:6350 | 361.6 MB |
| [`conus-huc2-16`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-16/conus-huc2-16.parquet) | Flowlines, HUC2 16 Great Basin Region (Conterminous United States) | 680,582 | EPSG:6350 | 315.0 MB |
| [`conus-huc2-17`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-17/conus-huc2-17.parquet) | Flowlines, HUC2 17 Pacific Northwest Region (Conterminous United States) | 3,233,164 | EPSG:6350 | 2.43 GB |
| [`conus-huc2-18`](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-18/conus-huc2-18.parquet) | Flowlines, HUC2 18 California Region (Conterminous United States) | 2,465,913 | EPSG:6350 | 602.5 MB |

[items.parquet](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/items.parquet) indexes them (stac-geoparquet). These numbers are regenerated from tools/build_report.json at every build.

## Feature types

Codes and definitions from the USGS ReadMe; counts over both regions, from this build.

| `featuretype` | Label | Definition | Features |
|---|---|---|---|
| 1 | Channel Line | Flowing body of water that receives inflow from upstream and surrounding catchment. | 20,480,145 |
| 2 | Canal | Flowing body of water that receives inflow from upstream but not the surrounding catchment. | 938,239 |
| 3 | Drainageway | Drainage pathway in a low drainage area setting (headwater) upstream of the onset of discernable channelization. | 916,052 |
| 4 | Surface Connector | Abstract surface or near surface path used to connect upstream channelized features with downstream channelized features. | 659,530 |
| 5 | Waterbody Connector | Abstract connector over a portion of the landscape covered by water. | 4,702,942 |
| 6 | Elevation Breaching Connector | A known or inferred connection that is used to breach values in the elevation surface that are blocking the natural downstream flow of a hydrologic feature. | 18,766 |
| 7 | Hydro Unenforced Connector | Specific or abstract connector representing flow that is not determined by the surface-water hydrologic network. | 138,475 |

## Quick start

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS features
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/alaska/alaska.parquet')
GROUP BY ALL ORDER BY 1;
```

More recipes, the join keys and the quirks are in [AGENTS.md](AGENTS.md).

## Columns

Every column is described in `table:columns` of [collection.json](collection.json); the descriptions quote the USGS ReadMe. The mirror adds `huc2` and `huc12`, and `m_start` and `m_end`, and drops the GeoPackage row number `fid`.

## Map styles

All styles read [flowlines.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/flowlines.pmtiles). Carries id3dhp, featuretype, gnisidlabel, streamorder, workunitid, onsurface, mainstem_km (total length of the flowline's mainstem, computed for the tiles) and minzoom. A flowline first appears at a zoom set by mainstem_km, so long rivers show first; every flowline is in from zoom 10.

| Style | What it shows |
|---|---|
| Flowline type (default) | Colour by featuretype (Channel Line #1f78b4, Canal #e31a1c, Drainageway #a6cee3, Surface Connector #6a3d9a, Waterbody Connector #33a02c, Elevation Breaching Connector #ff7f00, Hydro Unenforced Connector #b15928); width grows with the length of the river (mainstem) the flowline belongs to. |
| Source: NHD or elevation-derived | Grey: imported from the retired National Hydrography Dataset (workunitid 'NHD'). Red: loaded from Elevation-Derived Hydrography (EDH), which carries 3DEP elevations and, on flowlines, the network attributes. |

## Known limitations

- `id3dhp` "is not persistent": it identifies a feature within this release only.
- The two regions use different CRSs (EPSG:6350 and EPSG:3338). Transform before you combine geometry.
- `huc2` and `huc12` are computed by this mirror from one point per feature; a feature that crosses a HUC12 boundary gets one of them.
- USGS: "Attributes are not systematically verified. Attribute errors may be present." and "Topological tests have not been completed, some disconnected features are possible." (FGDC metadata, data quality section).

## License and attribution

U.S. public domain. The FGDC use constraint reads: "All data are open and non-proprietary. Users should be aware that temporal changes may have occurred since this data set was collected and that some parts of this data may no longer represent actual surface conditions. Users should not use this data for critical applications without a full awareness of its limitations. Acknowledgment of the U.S. Geological Survey would be appreciated for products derived from these data." See [USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits).

Cite: U.S. Geological Survey, 2026, 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release): U.S. Geological Survey, https://doi.org/10.5066/P137YZUK.

## Provenance

tools/fetch.py downloads `3dhp_all_<Region>_20260112_GPKG.zip` for CONUS and Alaska from `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/` (anonymous HTTPS) and the WBD national GeoPackage. tools/build_data.py copies layer `hydro_3dhp_all_flowline` with DuckDB ST_Read, checks the row count against the GeoPackage and that id3dhp is unique, drops the GeoPackage `fid`, keeps every other attribute unchanged, writes the geometry as XYZ in the source CRS (the M value of the first and last vertex goes to m_start and m_end), adds huc2 and huc12 from a point on each feature joined to the WBD HUC12 polygons (0 features in no HUC12 polygon took the region of the nearest one), sorts rows on a Hilbert curve and writes GeoParquet 1.1 (zstd, bbox covering). PMTiles: tippecanoe in EPSG:3857 from both regions. The release represents the 3DHP database as of 2025-09-30.
