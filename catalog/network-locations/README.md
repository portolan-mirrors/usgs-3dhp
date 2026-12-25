# 3DHP network hydrolocations, conterminous US and Alaska (FY26)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/collection.json) · [Source repository](https://github.com/portolan-mirrors/usgs-3dhp) · [Report a problem](https://github.com/portolan-mirrors/usgs-3dhp/issues) · [Hosting repository](https://source.coop/portolan-mirrors/usgs-3dhp)

Points on the flow network: catchment outlets, confluences, divergences, termini and headwaters. From the USGS [3D Hydrography Program](https://www.usgs.gov/3d-hydrography-program) 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release) ([doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), GeoPackage layer `hydro_3dhp_all_network`, converted to GeoParquet with every attribute kept. One GeoParquet per region. Each region stays in its source CRS (CONUS EPSG:6350, Alaska EPSG:3338), so read one region at a time or transform before you combine them. Read the [agent guide](AGENTS.md) before you query.

## What the data describes

Points on the flow network: catchment outlets, confluences, divergences, termini and headwaters.

The USGS describes 3DHP as "an integrated, National, 3D-enabled hydrologic dataset derived from the USGS 3D Elevation Program (3DEP) data. For areas where Elevation-derived Hydrography (EDH) has not yet been collected, 3DHP data is supplemented by hydrographic vector data from the (retired) USGS National Hydrography Dataset (NHD)" ([ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf)). This collection is the FY26 annual staged product (2025 Annual, [doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), which "represents the 3DHP dataset and the schema as of September 30, 2025".

- Conterminous United States: 89,774 features, 0 of them imported from NHD (`workunitid = 'NHD'`).
- Alaska: 50,384 features, 0 of them imported from NHD (`workunitid = 'NHD'`).

## Files

| Item | Content | Features | CRS | Size |
|---|---|---|---|---|
| [`alaska`](https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/alaska/alaska.parquet) | Network hydrolocations, Alaska | 50,384 | EPSG:3338 | 1.2 MB |
| [`conus`](https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/conus/conus.parquet) | Network hydrolocations, Conterminous United States | 89,774 | EPSG:6350 | 2.2 MB |

[items.parquet](https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/items.parquet) indexes them (stac-geoparquet). These numbers are regenerated from tools/build_report.json at every build.

## Feature types

Codes and definitions from the USGS ReadMe; counts over both regions, from this build.

| `featuretype` | Label | Definition | Features |
|---|---|---|---|
| 1 | Catchment Outlet | The location where water flows out of a catchment. | 74,523 |
| 2 | Confluence | The location where two flowlines converge. | 32,618 |
| 4 | Divergence | The location where flow splits into two or more downstream flowlines. | 658 |
| 5 | Terminus | The location where a network ends at the ocean or large lake. | 218 |
| 6 | Headwater | The location where a river is thought to begin. | 32,141 |

## Quick start

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS features
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/alaska/alaska.parquet')
GROUP BY ALL ORDER BY 1;
```

More recipes, the join keys and the quirks are in [AGENTS.md](AGENTS.md).

## Columns

Every column is described in `table:columns` of [collection.json](collection.json); the descriptions quote the USGS ReadMe. The mirror adds `huc2` and `huc12`, and drops the GeoPackage row number `fid`.

## Map styles

All styles read [network-locations.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/network-locations.pmtiles). Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, workunitid and minzoom; the densest points are dropped at low zooms.

| Style | What it shows |
|---|---|
| Hydrolocation type (default) | Colour by featuretypelabel: Catchment Outlet #7570b3, Confluence #1b9e77, Divergence #d95f02, Terminus #e7298a, Headwater #66a61e. |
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

tools/fetch.py downloads `3dhp_all_<Region>_20260112_GPKG.zip` for CONUS and Alaska from `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/` (anonymous HTTPS) and the WBD national GeoPackage. tools/build_data.py copies layer `hydro_3dhp_all_network` with DuckDB ST_Read, checks the row count against the GeoPackage and that id3dhp is unique, drops the GeoPackage `fid`, keeps every other attribute unchanged, writes the geometry as XYZ in the source CRS, adds huc2 and huc12 from a point on each feature joined to the WBD HUC12 polygons (0 features in no HUC12 polygon took the region of the nearest one), sorts rows on a Hilbert curve and writes GeoParquet 1.1 (zstd, bbox covering). PMTiles: tippecanoe in EPSG:3857 from both regions. The release represents the 3DHP database as of 2025-09-30.
