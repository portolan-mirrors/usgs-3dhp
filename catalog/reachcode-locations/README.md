# 3DHP reach code and external connection hydrolocations, conterminous US and Alaska (FY26)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/collection.json) · [Source repository](https://github.com/portolan-mirrors/usgs-3dhp) · [Report a problem](https://github.com/portolan-mirrors/usgs-3dhp/issues) · [Hosting repository](https://source.coop/portolan-mirrors/usgs-3dhp)

Points where a legacy National Hydrography Dataset (NHD) reach code starts or ends, and where a stream enters a non-USGS authoritative source. From the USGS [3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release)](https://www.usgs.gov/3d-hydrography-program) ([doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), GeoPackage layer `hydro_3dhp_all_rc_team`, converted to GeoParquet with every attribute kept. CONUS is split into one GeoParquet per HUC2 hydrologic region; Alaska is one file. Each region stays in its source CRS (CONUS EPSG:6350, Alaska EPSG:3338), so read one region at a time or transform before you combine them. Read the [agent guide](AGENTS.md) before you query.

## Sources within the layer

3DHP joins Elevation-Derived Hydrography (EDH) with the retired NHD where no EDH exists ([the release](../README.md#the-release)). Imported from NHD (`workunitid = 'NHD'`): 29,575,531 of the Conterminous United States features and 5,174,534 of the Alaska features.

## Files

| Item | Content | Features | CRS | Size |
|---|---|---|---|---|
| [`alaska`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/alaska/alaska.parquet) | Reach code and external connection hydrolocations, Alaska | 5,215,815 | EPSG:3338 | 144.7 MB |
| [`conus-huc2-01`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-01/conus-huc2-01.parquet) | Reach code and external connection hydrolocations, HUC2 01 New England Region (Conterminous United States) | 471,458 | EPSG:6350 | 14.6 MB |
| [`conus-huc2-02`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-02/conus-huc2-02.parquet) | Reach code and external connection hydrolocations, HUC2 02 Mid Atlantic Region (Conterminous United States) | 999,276 | EPSG:6350 | 31.3 MB |
| [`conus-huc2-03`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-03/conus-huc2-03.parquet) | Reach code and external connection hydrolocations, HUC2 03 South Atlantic-Gulf Region (Conterminous United States) | 3,023,334 | EPSG:6350 | 95.4 MB |
| [`conus-huc2-04`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-04/conus-huc2-04.parquet) | Reach code and external connection hydrolocations, HUC2 04 Great Lakes Region (Conterminous United States) | 935,996 | EPSG:6350 | 28.5 MB |
| [`conus-huc2-05`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-05/conus-huc2-05.parquet) | Reach code and external connection hydrolocations, HUC2 05 Ohio Region (Conterminous United States) | 3,715,163 | EPSG:6350 | 114.7 MB |
| [`conus-huc2-06`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-06/conus-huc2-06.parquet) | Reach code and external connection hydrolocations, HUC2 06 Tennessee Region (Conterminous United States) | 557,120 | EPSG:6350 | 18.8 MB |
| [`conus-huc2-07`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-07/conus-huc2-07.parquet) | Reach code and external connection hydrolocations, HUC2 07 Upper Mississippi Region (Conterminous United States) | 1,184,453 | EPSG:6350 | 37.4 MB |
| [`conus-huc2-08`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-08/conus-huc2-08.parquet) | Reach code and external connection hydrolocations, HUC2 08 Lower Mississippi Region (Conterminous United States) | 1,527,215 | EPSG:6350 | 49.2 MB |
| [`conus-huc2-09`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-09/conus-huc2-09.parquet) | Reach code and external connection hydrolocations, HUC2 09 Souris-Red-Rainy Region (Conterminous United States) | 118,110 | EPSG:6350 | 3.6 MB |
| [`conus-huc2-10`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-10/conus-huc2-10.parquet) | Reach code and external connection hydrolocations, HUC2 10 Missouri Region (Conterminous United States) | 3,340,756 | EPSG:6350 | 110.2 MB |
| [`conus-huc2-11`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-11/conus-huc2-11.parquet) | Reach code and external connection hydrolocations, HUC2 11 Arkansas-White-Red Region (Conterminous United States) | 1,545,138 | EPSG:6350 | 50.6 MB |
| [`conus-huc2-12`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-12/conus-huc2-12.parquet) | Reach code and external connection hydrolocations, HUC2 12 Texas-Gulf Region (Conterminous United States) | 994,579 | EPSG:6350 | 31.3 MB |
| [`conus-huc2-13`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-13/conus-huc2-13.parquet) | Reach code and external connection hydrolocations, HUC2 13 Rio Grande Region (Conterminous United States) | 802,575 | EPSG:6350 | 26.8 MB |
| [`conus-huc2-14`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-14/conus-huc2-14.parquet) | Reach code and external connection hydrolocations, HUC2 14 Upper Colorado Region (Conterminous United States) | 928,260 | EPSG:6350 | 31.2 MB |
| [`conus-huc2-15`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-15/conus-huc2-15.parquet) | Reach code and external connection hydrolocations, HUC2 15 Lower Colorado Region (Conterminous United States) | 1,192,938 | EPSG:6350 | 38.4 MB |
| [`conus-huc2-16`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-16/conus-huc2-16.parquet) | Reach code and external connection hydrolocations, HUC2 16 Great Basin Region (Conterminous United States) | 966,465 | EPSG:6350 | 29.9 MB |
| [`conus-huc2-17`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-17/conus-huc2-17.parquet) | Reach code and external connection hydrolocations, HUC2 17 Pacific Northwest Region (Conterminous United States) | 4,178,577 | EPSG:6350 | 139.6 MB |
| [`conus-huc2-18`](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/conus-huc2-18/conus-huc2-18.parquet) | Reach code and external connection hydrolocations, HUC2 18 California Region (Conterminous United States) | 3,102,784 | EPSG:6350 | 105.7 MB |

[items.parquet](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/items.parquet) indexes them (stac-geoparquet). The table is regenerated from tools/build_report.json at every build.

## Feature types

Codes and definitions from the USGS ReadMe; counts over both regions, from this build.

| `featuretype` | Label | Definition | Features |
|---|---|---|---|
| 9 | External Connection | The location where a stream enters a non-USGS authoritative source managed by another entity. | 8 |
| 10 | Reachcode Start | The location where a legacy National Hydrography Dataset (NHD) reachcode starts. Only available on legacy NHD features stored within 3DHP. | 17,399,970 |
| 11 | Reachcode End | The location where a legacy National Hydrography Dataset (NHD) reachcode ends. Only available on legacy NHD features stored within 3DHP. | 17,400,034 |

## Quick start

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS features
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/alaska/alaska.parquet')
GROUP BY ALL ORDER BY 1;
```

More recipes, the join keys and the quirks are in [AGENTS.md](AGENTS.md).

## Columns

Every column is described in `table:columns` of [collection.json](collection.json); the descriptions quote the USGS ReadMe. The mirror adds `huc2` and `huc12`, and drops the GeoPackage row number `fid`.

## Map styles

All styles read [reachcode-locations.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/reachcode-locations.pmtiles). Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, workunitid and minzoom; the densest points are dropped at low zooms.

| Style | What it shows |
|---|---|
| Hydrolocation type (default) | Colour by featuretypelabel: External Connection #d73027, Reachcode Start #4575b4, Reachcode End #fdae61. |
| Source: NHD or elevation-derived | Grey: imported from the retired National Hydrography Dataset (workunitid 'NHD'). Red: loaded from Elevation-Derived Hydrography (EDH), which carries 3DEP elevations and, on flowlines, the network attributes. |

## Known limitations

- `huc2` and `huc12` are computed by this mirror from one point per feature; a feature that crosses a HUC12 boundary gets one of them.
- The catalog-wide limits (non-persistent `id3dhp`, two CRSs, the USGS data quality statement) are in the [catalog README](../README.md#known-limitations).

## License and attribution

U.S. public domain ([USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)); the FGDC use constraint, quoted in the [catalog README](../README.md#license), asks for acknowledgment of the USGS. Cite: U.S. Geological Survey, 2026, 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release): U.S. Geological Survey, https://doi.org/10.5066/P137YZUK.

## Provenance

tools/fetch.py downloads `3dhp_all_<Region>_20260112_GPKG.zip` for CONUS and Alaska from `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/` (anonymous HTTPS) and the WBD national GeoPackage. tools/build_data.py copies layer `hydro_3dhp_all_rc_team` with DuckDB ST_Read, checks the row count against the GeoPackage and that id3dhp is unique, drops the GeoPackage `fid`, keeps every other attribute unchanged, writes the geometry as XYZ in the source CRS, adds huc2 and huc12 from a point on each feature joined to the WBD HUC12 polygons (0 features in no HUC12 polygon took the region of the nearest one), sorts rows on a Hilbert curve and writes GeoParquet 1.1 (zstd, bbox covering). PMTiles: tippecanoe in EPSG:3857 from both regions. The release represents the 3DHP database as of 2025-09-30.
