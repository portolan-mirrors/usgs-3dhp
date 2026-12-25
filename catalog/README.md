# USGS 3D Hydrography Program (3DHP), FY26 annual release

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/catalog.json) · [Source repository](https://github.com/portolan-mirrors/usgs-3dhp) · [Report a problem](https://github.com/portolan-mirrors/usgs-3dhp/issues) · [Hosting repository](https://source.coop/portolan-mirrors/usgs-3dhp)

Mirror of the USGS [3D Hydrography Program (3DHP)](https://www.usgs.gov/3d-hydrography-program) annual staged product, FY26 release ([doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)): the national network of streams and their network attributes, waterbodies, catchments and hydrologic locations for the conterminous United States and Alaska, one collection per GeoPackage layer, as GeoParquet with PMTiles and map styles. 3DHP replaces the National Hydrography Dataset; where elevation-derived hydrography is not yet loaded it carries NHD features. Start with the [agent guide](AGENTS.md).

## Collections

| Collection | Features | Docs |
|---|---|---|
| [3DHP flowlines, conterminous US and Alaska (FY26)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/collection.json) | 27,854,149 | [README](flowlines/README.md) · [AGENTS.md](flowlines/AGENTS.md) |
| [3DHP waterbodies, conterminous US and Alaska (FY26)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/waterbodies/collection.json) | 6,695,962 | [README](waterbodies/README.md) · [AGENTS.md](waterbodies/AGENTS.md) |
| [3DHP catchments, conterminous US and Alaska (FY26)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/catchments/collection.json) | 104,865 | [README](catchments/README.md) · [AGENTS.md](catchments/AGENTS.md) |
| [3DHP network hydrolocations, conterminous US and Alaska (FY26)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/network-locations/collection.json) | 140,158 | [README](network-locations/README.md) · [AGENTS.md](network-locations/AGENTS.md) |
| [3DHP landscape hydrolocations, conterminous US and Alaska (FY26)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/landscape-locations/collection.json) | 166,960 | [README](landscape-locations/README.md) · [AGENTS.md](landscape-locations/AGENTS.md) |
| [3DHP reach code and external connection hydrolocations, conterminous US and Alaska (FY26)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/reachcode-locations/collection.json) | 34,800,012 | [README](reachcode-locations/README.md) · [AGENTS.md](reachcode-locations/AGENTS.md) |

Feature counts come from `table:row_count` and are regenerated at every build.

## The release

- Edition: 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release), FGDC edition "2025 Annual", published 2026-01-21; it "represents the 3DHP dataset and the schema as of September 30, 2025". DOI: [10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK).
- Source: the GeoPackage folder of the annual staged products, `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/` ([HTTPS listing](https://prd-tnm.s3.amazonaws.com/?prefix=StagedProducts/Hydrography/3DHP/Annual/GPKG/&list-type=2)).
- Not mirrored: the `hydro_3dhp_all_drainagearea` layer, which has no features in either GeoPackage; the earlier FY25 release; NHDPlus HR, which USGS no longer updates ([NHDPlus HR](https://www.usgs.gov/national-hydrography/nhdplus-high-resolution)).

The USGS describes 3DHP as "an integrated, National, 3D-enabled hydrologic dataset derived from the USGS 3D Elevation Program (3DEP) data. For areas where Elevation-derived Hydrography (EDH) has not yet been collected, 3DHP data is supplemented by hydrographic vector data from the (retired) USGS National Hydrography Dataset (NHD)" ([ReadMe](https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/3DHP/Annual/GPKG/3dhp_all_GPKG_FY26_CONUS_20260112/Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf)).

## Known limitations

- `id3dhp` "is not persistent": it identifies a feature within this release only.
- The two regions use different CRSs (CONUS EPSG:6350, Alaska EPSG:3338). Transform before you combine geometry.
- Network attributes, catchments and network points exist only in a few EDH work units; see the [catalog agent guide](AGENTS.md#quirks-that-produce-silently-wrong-answers).
- USGS: "Attributes are not systematically verified. Attribute errors may be present." and "Topological tests have not been completed, some disconnected features are possible." (FGDC metadata, data quality section).

## How this mirror stays current

A weekly GitHub Actions job (`.github/workflows/sync.yml`, `tools/sync.py`) lists the USGS GeoPackage folder and compares it with the listing recorded at the last build. A new fiscal-year folder, or a changed ETag or size on any object of the mirrored release, opens an issue in the [repository](https://github.com/portolan-mirrors/usgs-3dhp/issues). The rebuild runs by hand, because the sources need more disk than a hosted runner has.

## Related catalogs

- [USGS base rasters: 3DEP elevation and Annual NLCD](https://parquetry.geomermaids.com/usgs-rasters/catalog/catalog.json): the elevation that 3DHP is derived from.
- [Geoconnex Spatial Data Catalog](https://storage.googleapis.com/harvest-geoconnex-us/stac/catalog.json): reference mainstems; every 3DHP `mainstemid` is a geoconnex.us mainstem URI.

## License

U.S. public domain ([USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)). The FGDC use constraint reads: "All data are open and non-proprietary. Users should be aware that temporal changes may have occurred since this data set was collected and that some parts of this data may no longer represent actual surface conditions. Users should not use this data for critical applications without a full awareness of its limitations. Acknowledgment of the U.S. Geological Survey would be appreciated for products derived from these data." Cite: U.S. Geological Survey, 2026, 3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release): U.S. Geological Survey, https://doi.org/10.5066/P137YZUK.

Start with the [agent guide](AGENTS.md).
