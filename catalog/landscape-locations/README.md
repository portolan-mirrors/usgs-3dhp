# 3DHP landscape hydrolocations, conterminous US and Alaska (FY26)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/collection.json) · [Source repository](https://github.com/portolan-mirrors/usgs-3dhp) · [Report a problem](https://github.com/portolan-mirrors/usgs-3dhp/issues) · [Hosting repository](https://source.coop/portolan-mirrors/usgs-3dhp)

Points where water leaves a waterbody, emerges from the ground (springs) or enters it (sinks). From the USGS [3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release)](https://www.usgs.gov/3d-hydrography-program) ([doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)), GeoPackage layer `hydro_3dhp_all_landscape`, converted to GeoParquet with every attribute kept. One GeoParquet per region. Each region stays in its source CRS (CONUS EPSG:6350, Alaska EPSG:3338), so read one region at a time or transform before you combine them. Read the [agent guide](AGENTS.md) before you query.

## Sources within the layer

3DHP joins Elevation-Derived Hydrography (EDH) with the retired NHD where no EDH exists ([the release](../README.md#the-release)). Imported from NHD (`workunitid = 'NHD'`): 163,236 of the Conterminous United States features and 539 of the Alaska features.

## Files

| Item | Content | Features | CRS | Size |
|---|---|---|---|---|
| [`alaska`](https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/alaska/alaska.parquet) | Landscape hydrolocations, Alaska | 2,284 | EPSG:3338 | 0.1 MB |
| [`conus`](https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/conus/conus.parquet) | Landscape hydrolocations, Conterminous United States | 164,676 | EPSG:6350 | 7.0 MB |

[items.parquet](https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/items.parquet) indexes them (stac-geoparquet). The table is regenerated from tools/build_report.json at every build.

## Feature types

Codes and definitions from the USGS ReadMe; counts over both regions, from this build.

| `featuretype` | Label | Definition | Features |
|---|---|---|---|
| 3 | Waterbody Outlet | The location where water flows out of a waterbody. | 2,738 |
| 7 | Spring | A place where water emerges naturally from the ground. | 150,880 |
| 8 | Sink | The location where a stream enters an underground conduit, terminates in an isolated sink or depression. | 13,342 |

## Quick start

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SELECT workunitid = 'NHD' AS from_nhd, count(*) AS features
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/alaska/alaska.parquet')
GROUP BY ALL ORDER BY 1;
```

More recipes, the join keys and the quirks are in [AGENTS.md](AGENTS.md).

## Columns

Every column is described in `table:columns` of [collection.json](collection.json); the descriptions quote the USGS ReadMe. The mirror adds `huc2` and `huc12`, and drops the GeoPackage row number `fid`.

## Map styles

All styles read [landscape-locations.pmtiles](https://data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/landscape-locations.pmtiles). Carries id3dhp, featuretype, featuretypelabel, gnisidlabel, workunitid and minzoom; the densest points are dropped at low zooms.

| Style | What it shows |
|---|---|
| Hydrolocation type (default) | Colour by featuretypelabel: Waterbody Outlet #2166ac, Spring #35978f, Sink #8c510a. |
| Source: NHD or elevation-derived | Grey: imported from the retired National Hydrography Dataset (workunitid 'NHD'). Red: loaded from Elevation-Derived Hydrography (EDH), which carries 3DEP elevations and, on flowlines, the network attributes. |

## Known limitations

- `huc2` and `huc12` are computed by this mirror from one point per feature; a feature that crosses a HUC12 boundary gets one of them.
- The catalog-wide limits (non-persistent `id3dhp`, two CRSs, the USGS data quality statement) are in the [catalog README](../README.md#known-limitations).

## License and attribution

U.S. public domain ([USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)); the FGDC use constraint, quoted in the [catalog README](../README.md#license), asks for acknowledgment of the USGS. Cite: U.S. Geological Survey, 2026, 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release): U.S. Geological Survey, https://doi.org/10.5066/P137YZUK.

## Provenance

tools/fetch.py downloads `3dhp_all_<Region>_20260112_GPKG.zip` for CONUS and Alaska from `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/` (anonymous HTTPS) and the WBD national GeoPackage. tools/build_data.py copies layer `hydro_3dhp_all_landscape` with DuckDB ST_Read, checks the row count against the GeoPackage and that id3dhp is unique, drops the GeoPackage `fid`, keeps every other attribute unchanged, writes the geometry as XYZ in the source CRS, adds huc2 and huc12 from a point on each feature joined to the WBD HUC12 polygons (0 features in no HUC12 polygon took the region of the nearest one), sorts rows on a Hilbert curve and writes GeoParquet 1.1 (zstd, bbox covering). PMTiles: tippecanoe in EPSG:3857 from both regions. The release represents the 3DHP database as of 2025-09-30.
