# USGS 3D Hydrography Program (3DHP): Portolan mirror

A [Portolan](https://www.portolan-sdi.org/) catalog of the USGS [3D Hydrography Program (3DHP)](https://www.usgs.gov/3d-hydrography-program) annual staged product, FY26 release ([doi:10.5066/P137YZUK](https://doi.org/10.5066/P137YZUK)): the national flow network with its network attributes, waterbodies, catchments and hydrologic locations for the conterminous United States and Alaska. Each GeoPackage layer is one collection of Hilbert-sorted GeoParquet (CONUS split by HUC2 region), with PMTiles, map styles, a stac-geoparquet item index and agent guides.

- Catalog: <https://data.source.coop/portolan-mirrors/usgs-3dhp/catalog.json>
- Hosting page: <https://source.coop/portolan-mirrors/usgs-3dhp>
- Data browser: <https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp/catalog.json>
- Request: [portolan-data#123](https://github.com/portolan-sdi/portolan-data/issues/123)
- Contact: nissim@radiant.earth

| Collection | GeoPackage layer |
|---|---|
| `flowlines` | `hydro_3dhp_all_flowline` |
| `waterbodies` | `hydro_3dhp_all_waterbody` |
| `catchments` | `hydro_3dhp_all_catchment` |
| `network-locations` | `hydro_3dhp_all_network` |
| `landscape-locations` | `hydro_3dhp_all_landscape` |
| `reachcode-locations` | `hydro_3dhp_all_rc_team` |

The source is `s3://prd-tnm/StagedProducts/Hydrography/3DHP/Annual/GPKG/`, the USGS National Map bucket. The empty `hydro_3dhp_all_drainagearea` layer, the earlier FY25 release and NHDPlus HR are not mirrored.

## Quick start

The network topology and an upstream trace from a USGS gage are in [catalog/flowlines/AGENTS.md](catalog/flowlines/AGENTS.md). A first query:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT featuretypelabel, count(*) AS flowlines, round(sum(lengthkm)) AS km
FROM read_parquet('https://data.source.coop/portolan-mirrors/usgs-3dhp/flowlines/conus-huc2-01/conus-huc2-01.parquet')
GROUP BY ALL ORDER BY km DESC;
```

## License

3DHP is a USGS product in the U.S. public domain ([USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)). The FGDC use constraint asks that you acknowledge the U.S. Geological Survey in products derived from the data. The code in this repository is under the license in [LICENSE](LICENSE).

## How this mirror stays current

USGS posts one 3DHP release a year. The [Sync check workflow](.github/workflows/sync.yml) runs every Monday with no person or agent involved:

1. **Probe.** `tools/sync.py` lists the USGS GeoPackage folder and the WBD national GeoPackage (two anonymous S3 listings) and compares them with [`tools/upstream.json`](tools/upstream.json), the listing recorded at the last build. It looks for a new fiscal-year folder, a re-issue of the current one, and any ETag or size change on an object of the mirrored release.
2. **Report.** When something moved, the job opens the issue "Upstream 3DHP release changed" (or comments on the open one) with the list of changes. When the listing matches again, it closes the issue.
3. **Rebuild by hand.** A rebuild needs about 24 GB of zips, 70 GB of unzipped GeoPackage and 40 GB of output, more than the 14 GB of disk on a GitHub-hosted runner, so a maintainer runs it ([AGENTS.md](AGENTS.md#rebuild-by-hand)). The merged metadata then publishes itself through the [Publish workflow](.github/workflows/publish.yml) with the portolan-mirrors org OIDC role.

The [Docs check](.github/workflows/docs-check.yml) runs every documented query and claim check against the bucket each week, runs rashid on the published catalog, checks that the bucket matches `main`, and opens an issue when any of that fails.

## Working on it

See [AGENTS.md](AGENTS.md) for the generators, the rebuild commands and the publish path, and [docs/conformance.md](docs/conformance.md) for the validator gate.
