# 3DHP waterbodies, conterminous US and Alaska (FY26)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/collection.json) · [Source repository](https://github.com/portolan-mirrors/usgs-3dhp) · [Report a problem](https://github.com/portolan-mirrors/usgs-3dhp/issues) · [Hosting repository](https://source.coop/portolan-mirrors/usgs-3dhp)

Rivers, canals, lakes, and oceans or Great Lakes as polygons. From the USGS [3D Hydrography Program](https://www.usgs.gov/3d-hydrography-program) 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release) ([doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), GeoPackage layer `hydro_3dhp_all_waterbody`, converted to GeoParquet with every attribute kept. CONUS is split into one GeoParquet per HUC2 hydrologic region; Alaska is one file. Each region stays in its source CRS (CONUS EPSG:6350, Alaska EPSG:3338), so read one region at a time or transform before you combine them. Read the [agent guide](AGENTS.md) before you query.

## What the data describes

Rivers, canals, lakes, and oceans or Great Lakes as polygons.

The USGS describes 3DHP as "an integrated, National, 3D-enabled hydrologic dataset derived from the USGS 3D Elevation Program (3DEP) data. For areas where Elevation-derived Hydrography (EDH) has not yet been collected, 3DHP data is supplemented by hydrographic vector data from the (retired) USGS National Hydrography Dataset (NHD)" ([ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf)). This collection is the FY26 annual staged product (2025 Annual, [doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), which "represents the 3DHP dataset and the schema as of September 30, 2025".

- Conterminous United States: 5,747,966 features, 5,746,051 of them imported from NHD (`workunitid = 'NHD'`).
- Alaska: 947,996 features, 945,587 of them imported from NHD (`workunitid = 'NHD'`).

## Files

| Item | Content | Features | CRS | Size |
|---|---|---|---|---|
| [`alaska`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/alaska/alaska.parquet) | Waterbodies, Alaska | 947,996 | EPSG:3338 | 849.7 MB |
| [`conus-huc2-01`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-01/conus-huc2-01.parquet) | Waterbodies, HUC2 01 New England Region (Conterminous United States) | 114,975 | EPSG:6350 | 81.1 MB |
| [`conus-huc2-02`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-02/conus-huc2-02.parquet) | Waterbodies, HUC2 02 Mid Atlantic Region (Conterminous United States) | 225,941 | EPSG:6350 | 206.5 MB |
| [`conus-huc2-03`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-03/conus-huc2-03.parquet) | Waterbodies, HUC2 03 South Atlantic-Gulf Region (Conterminous United States) | 724,853 | EPSG:6350 | 464.4 MB |
| [`conus-huc2-04`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-04/conus-huc2-04.parquet) | Waterbodies, HUC2 04 Great Lakes Region (Conterminous United States) | 171,581 | EPSG:6350 | 172.0 MB |
| [`conus-huc2-05`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-05/conus-huc2-05.parquet) | Waterbodies, HUC2 05 Ohio Region (Conterminous United States) | 499,740 | EPSG:6350 | 299.6 MB |
| [`conus-huc2-06`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-06/conus-huc2-06.parquet) | Waterbodies, HUC2 06 Tennessee Region (Conterminous United States) | 61,748 | EPSG:6350 | 39.8 MB |
| [`conus-huc2-07`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-07/conus-huc2-07.parquet) | Waterbodies, HUC2 07 Upper Mississippi Region (Conterminous United States) | 393,752 | EPSG:6350 | 200.9 MB |
| [`conus-huc2-08`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-08/conus-huc2-08.parquet) | Waterbodies, HUC2 08 Lower Mississippi Region (Conterminous United States) | 291,356 | EPSG:6350 | 264.5 MB |
| [`conus-huc2-09`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-09/conus-huc2-09.parquet) | Waterbodies, HUC2 09 Souris-Red-Rainy Region (Conterminous United States) | 106,230 | EPSG:6350 | 80.3 MB |
| [`conus-huc2-10`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-10/conus-huc2-10.parquet) | Waterbodies, HUC2 10 Missouri Region (Conterminous United States) | 936,894 | EPSG:6350 | 378.1 MB |
| [`conus-huc2-11`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-11/conus-huc2-11.parquet) | Waterbodies, HUC2 11 Arkansas-White-Red Region (Conterminous United States) | 878,564 | EPSG:6350 | 299.0 MB |
| [`conus-huc2-12`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-12/conus-huc2-12.parquet) | Waterbodies, HUC2 12 Texas-Gulf Region (Conterminous United States) | 805,768 | EPSG:6350 | 290.9 MB |
| [`conus-huc2-13`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-13/conus-huc2-13.parquet) | Waterbodies, HUC2 13 Rio Grande Region (Conterminous United States) | 75,207 | EPSG:6350 | 25.7 MB |
| [`conus-huc2-14`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-14/conus-huc2-14.parquet) | Waterbodies, HUC2 14 Upper Colorado Region (Conterminous United States) | 89,662 | EPSG:6350 | 33.9 MB |
| [`conus-huc2-15`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-15/conus-huc2-15.parquet) | Waterbodies, HUC2 15 Lower Colorado Region (Conterminous United States) | 48,076 | EPSG:6350 | 17.3 MB |
| [`conus-huc2-16`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-16/conus-huc2-16.parquet) | Waterbodies, HUC2 16 Great Basin Region (Conterminous United States) | 38,334 | EPSG:6350 | 20.9 MB |
| [`conus-huc2-17`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-17/conus-huc2-17.parquet) | Waterbodies, HUC2 17 Pacific Northwest Region (Conterminous United States) | 170,257 | EPSG:6350 | 253.2 MB |
| [`conus-huc2-18`](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/conus-huc2-18/conus-huc2-18.parquet) | Waterbodies, HUC2 18 California Region (Conterminous United States) | 115,028 | EPSG:6350 | 60.3 MB |

[items.parquet](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/items.parquet) indexes them (stac-geoparquet). These numbers are regenerated from tools/build_report.json at every build.

## Feature types

Codes and definitions from the USGS ReadMe; counts over both regions, from this build.

| `featuretype` | Label | Definition | Features |
|---|---|---|---|
| 1 | River | A body of flowing water. | 67,444 |
| 2 | Canal | A body of flowing water that receives inflow from upstream but not the surrounding catchment. | 9,022 |
| 3 | Lake | A body of standing water surrounded by land. Includes natural and manmade lakes, ponds and reservoirs. | 6,618,593 |
| 4 | Ocean or Great Lake | A body of salt or fresh water that covers much of the earth. Serves as the terminus of network features and as the land/water boundary at oceans or great lakes. | 903 |

## Quick start

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS features
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/alaska/alaska.parquet')
GROUP BY ALL ORDER BY 1;
```

More recipes, the join keys and the quirks are in [AGENTS.md](AGENTS.md).

## Columns

Every column is described in `table:columns` of [collection.json](collection.json); the descriptions quote the USGS ReadMe. The mirror adds `huc2` and `huc12`, and drops the GeoPackage row number `fid`.

## Map styles

All styles read [waterbodies.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/waterbodies.pmtiles). Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, areasqkm, workunitid and minzoom. A waterbody first appears at a zoom set by its area; every waterbody is in from zoom 10.

| Style | What it shows |
|---|---|
| Waterbody type (default) | Fill by featuretypelabel: River, Canal, Lake, Ocean or Great Lake. |
| Waterbody area (km²) | Fill by areasqkm, in steps at 0.01, 0.1, 1, 10 and 100 square kilometres. |

## Known limitations

- `id3dhp` "is not persistent": it identifies a feature within this release only.
- The two regions use different CRSs (EPSG:6350 and EPSG:3338). Transform before you combine geometry.
- `huc2` and `huc12` are computed by this mirror from one point per feature; a feature that crosses a HUC12 boundary gets one of them.
- USGS: "Attributes are not systematically verified. Attribute errors may be present." and "Topological tests have not been completed, some disconnected features are possible." (FGDC metadata, data quality section).

## License and attribution

U.S. public domain. The FGDC use constraint reads: "All data are open and non-proprietary. Users should be aware that temporal changes may have occurred since this data set was collected and that some parts of this data may no longer represent actual surface conditions. Users should not use this data for critical applications without a full awareness of its limitations. Acknowledgment of the U.S. Geological Survey would be appreciated for products derived from these data." See [USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits).

Cite: U.S. Geological Survey, 2026, 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release): U.S. Geological Survey, https://doi.org/10.5066/P137YZUK.

## Provenance

tools/fetch.py downloads `3dhp_all_<Region>_20260112_GPKG.zip` for CONUS and Alaska from `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/` (anonymous HTTPS) and the WBD national GeoPackage. tools/build_data.py copies layer `hydro_3dhp_all_waterbody` with DuckDB ST_Read, checks the row count against the GeoPackage and that id3dhp is unique, drops the GeoPackage `fid`, keeps every other attribute unchanged, writes the geometry as XYZ in the source CRS, adds huc2 and huc12 from a point on each feature joined to the WBD HUC12 polygons (71 features in no HUC12 polygon took the region of the nearest one), sorts rows on a Hilbert curve and writes GeoParquet 1.1 (zstd, bbox covering). PMTiles: tippecanoe in EPSG:3857 from both regions. The release represents the 3DHP database as of 2025-09-30.
