"""Facts about the USGS 3D Hydrography Program (3DHP) annual staged product.

Every column description below is quoted or condensed from the USGS ReadMe that
ships with the release ("3D Hydrography Program (3DHP) 2025 Staged Product (FY26
Release) 'Read Me'", January 2026, README_URL), tables 1 to 8. Columns this
mirror adds are marked "Added by this mirror" and say how they are computed.
"""
from __future__ import annotations

# ------------------------------------------------------------------ the release

# The fiscal-year edition this build mirrors. tools/sync.py looks for a newer
# FY prefix under GPKG_PREFIX and for ETag changes on the objects of this one.
FISCAL_YEAR = "FY26"
EDITION = "2025 Annual"  # FGDC <edition> of both GeoPackages
EDITION_TITLE = "3D Hydrography Program (3DHP) 2025 Staged Product (FY26 Release)"
DOI = "10.5066/P137YZUK"
DOI_URL = f"https://doi.org/{DOI}"
SCHEMA_DATE = "2025-09-30"  # "the 3DHP dataset and the schema as of September 30, 2025"
# The ReadMe's wording of SCHEMA_DATE ("as of September 30, 2025").
SCHEMA_DATE_TEXT = "September 30, 2025"
PREVIOUS_RELEASE = "FY25"  # the release before FISCAL_YEAR, still served by USGS
PUBLISHED = "2026-01-21"  # FGDC <pubdate> of both GeoPackages
STAMP = "20260112"  # the date in the object names

BUCKET = "prd-tnm"
BUCKET_REGION = "us-west-2"
GPKG_PREFIX = "StagedProducts/Hydrography/3DHP/Annual/GPKG/"
HTTPS = "https://prd-tnm.s3.amazonaws.com"
TNM_DOWNLOAD = "https://www.usgs.gov/the-national-map-data-delivery/gis-data-download"
PROGRAM_PAGE = "https://www.usgs.gov/3d-hydrography-program"
ACCESS_PAGE = "https://www.usgs.gov/3d-hydrography-program/access-3dhp-data-products"
SPEC_PAGE = ("https://www.usgs.gov/ngp-standards-and-specifications/"
             "hydrography-standards-and-specifications")
LOADING_DOI_URL = "https://doi.org/10.5066/p94h0dag"
COPYRIGHT_PAGE = ("https://www.usgs.gov/information-policies-and-instructions/"
                  "copyrights-and-credits")
NHDPLUS_HR_PAGE = "https://www.usgs.gov/national-hydrography/nhdplus-high-resolution"
GEOCONNEX_MAINSTEMS = "https://reference.geoconnex.us/collections/mainstems"
WBD_PREFIX = "StagedProducts/Hydrography/WBD/National/GPKG/"
WBD_ZIP = WBD_PREFIX + "WBD_National_GPKG.zip"
WBD_PAGE = "https://www.usgs.gov/national-hydrography/watershed-boundary-dataset"

USE_CONSTRAINT = (
    "All data are open and non-proprietary. Users should be aware that temporal changes may "
    "have occurred since this data set was collected and that some parts of this data may no "
    "longer represent actual surface conditions. Users should not use this data for critical "
    "applications without a full awareness of its limitations. Acknowledgment of the U.S. "
    "Geological Survey would be appreciated for products derived from these data")
ATTRIBUTION = f"U.S. Geological Survey, {EDITION_TITLE}, {DOI_URL}"

REPO = "https://github.com/portolan-mirrors/usgs-3dhp"
HOSTING = "https://source.coop/portolan-mirrors/usgs-3dhp"
PUBLIC = "https://data.source.coop/portolan-mirrors/usgs-3dhp"
BROWSER = "https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/usgs-3dhp"
CONTACT = "nissim@radiant.earth"
ISSUE = "https://github.com/portolan-sdi/portolan-data/issues/123"


def release_dir(region: str) -> str:
    """The object prefix of one region of this release."""
    return f"{GPKG_PREFIX}3dhp_all_GPKG_{FISCAL_YEAR}_{REGION_FILE[region]}_{STAMP}/"


def release_zip(region: str) -> str:
    return f"{release_dir(region)}3dhp_all_{REGION_FILE[region]}_{STAMP}_GPKG.zip"


def release_file(region: str, suffix: str) -> str:
    return f"{release_dir(region)}3dhp_all_{REGION_FILE[region]}_{STAMP}_GPKG.{suffix}"


README_OBJECT = "Read_Me_3DHP_Staged_Product_GDB_FY26_Q1_20260112.pdf"

# ------------------------------------------------------------------ regions

REGION_FILE = {"conus": "CONUS", "alaska": "Alaska"}
README_URL = f"{HTTPS}/{release_dir('conus')}{README_OBJECT}"
REGIONS = {
    "conus": {
        "title": "Conterminous United States",
        "epsg": 6350,
        "crs_name": "NAD83(2011) / Conus Albers",
    },
    "alaska": {
        "title": "Alaska",
        "epsg": 3338,
        "crs_name": "NAD83 / Alaska Albers",
    },
}

# ------------------------------------------------------------------ layers

# slug -> (GeoPackage layer, title, partitioned in CONUS by HUC2)
LAYERS = {
    "flowlines": ("hydro_3dhp_all_flowline", "Flowlines", True),
    "waterbodies": ("hydro_3dhp_all_waterbody", "Waterbodies", True),
    "catchments": ("hydro_3dhp_all_catchment", "Catchments", False),
    "network-locations": ("hydro_3dhp_all_network", "Network hydrolocations", False),
    "landscape-locations": ("hydro_3dhp_all_landscape", "Landscape hydrolocations", False),
    "reachcode-locations": ("hydro_3dhp_all_rc_team",
                            "Reach code and external connection hydrolocations", True),
}
# hydro_3dhp_all_drainagearea is in both GeoPackages with 0 features; it is not
# mirrored (tools/build_data.py checks that it is still empty).
EMPTY_LAYERS = ["hydro_3dhp_all_drainagearea"]

LAYER_DESCRIPTIONS = {
    "flowlines": (
        "The 3DHP flow network: channel lines, canals, drainageways and the connectors that "
        "join them, with the network derivative attributes (hydrosequence, level path, stream "
        "order, path length, arbolate sum) that let a query walk the network upstream or "
        "downstream."),
    "waterbodies": (
        "Rivers, canals, lakes, and oceans or Great Lakes as polygons."),
    "catchments": (
        "The land area that drains to each flowline, with its total estimated upstream "
        "drainage area. Catchments exist only where Elevation-Derived Hydrography (EDH) has "
        "been loaded: '3DHP data ingested from EDH sources includes catchments and flowline "
        "network derivative attributes.'"),
    "network-locations": (
        "Points on the flow network: catchment outlets, confluences, divergences, termini "
        "and headwaters."),
    "landscape-locations": (
        "Points where water leaves a waterbody, emerges from the ground (springs) or enters "
        "it (sinks)."),
    "reachcode-locations": (
        "Points where a legacy National Hydrography Dataset (NHD) reach code starts or ends, "
        "and where a stream enters a non-USGS authoritative source."),
}

# featuretype codes and labels, ReadMe tables 2, 4 and 8.
FLOWLINE_TYPES = {
    1: ("Channel Line", "Flowing body of water that receives inflow from upstream and "
                        "surrounding catchment."),
    2: ("Canal", "Flowing body of water that receives inflow from upstream but not the "
                 "surrounding catchment."),
    3: ("Drainageway", "Drainage pathway in a low drainage area setting (headwater) upstream "
                       "of the onset of discernable channelization."),
    4: ("Surface Connector", "Abstract surface or near surface path used to connect upstream "
                             "channelized features with downstream channelized features."),
    5: ("Waterbody Connector", "Abstract connector over a portion of the landscape covered by "
                               "water."),
    6: ("Elevation Breaching Connector", "A known or inferred connection that is used to "
                                         "breach values in the elevation surface that are "
                                         "blocking the natural downstream flow of a "
                                         "hydrologic feature."),
    7: ("Hydro Unenforced Connector", "Specific or abstract connector representing flow that "
                                      "is not determined by the surface-water hydrologic "
                                      "network."),
}
WATERBODY_TYPES = {
    1: ("River", "A body of flowing water."),
    2: ("Canal", "A body of flowing water that receives inflow from upstream but not the "
                 "surrounding catchment."),
    3: ("Lake", "A body of standing water surrounded by land. Includes natural and manmade "
                "lakes, ponds and reservoirs."),
    4: ("Ocean or Great Lake", "A body of salt or fresh water that covers much of the earth. "
                               "Serves as the terminus of network features and as the "
                               "land/water boundary at oceans or great lakes."),
}
HYDROLOCATION_TYPES = {
    1: ("Catchment Outlet", "The location where water flows out of a catchment."),
    2: ("Confluence", "The location where two flowlines converge."),
    3: ("Waterbody Outlet", "The location where water flows out of a waterbody."),
    4: ("Divergence", "The location where flow splits into two or more downstream "
                      "flowlines."),
    5: ("Terminus", "The location where a network ends at the ocean or large lake."),
    6: ("Headwater", "The location where a river is thought to begin."),
    7: ("Spring", "A place where water emerges naturally from the ground."),
    8: ("Sink", "The location where a stream enters an underground conduit, terminates in an "
                "isolated sink or depression."),
    9: ("External Connection", "The location where a stream enters a non-USGS authoritative "
                               "source managed by another entity."),
    10: ("Reachcode Start", "The location where a legacy National Hydrography Dataset (NHD) "
                            "reachcode starts. Only available on legacy NHD features stored "
                            "within 3DHP."),
    11: ("Reachcode End", "The location where a legacy National Hydrography Dataset (NHD) "
                          "reachcode ends. Only available on legacy NHD features stored within "
                          "3DHP."),
}
HYDROLOCATION_CODES = {"network-locations": [1, 2, 4, 5, 6],
                       "landscape-locations": [3, 7, 8],
                       "reachcode-locations": [9, 10, 11]}


def codes(table: dict[int, tuple[str, str]], keep: list[int] | None = None) -> str:
    return "; ".join(f"{k} {v[0]}" for k, v in table.items() if keep is None or k in keep)


# ------------------------------------------------------------------ columns

C = {
    "id3dhp": "Unique identifier for 3DHP features: 'a base-36, 7-digit alphanumeric unique "
              "identifier that is not persistent.' Do not use it to join across releases.",
    "featuredate": "Date the feature was loaded into the 3DHP core database.",
    "mainstemid": "'A cross-dataset identifier for all flowlines that represent the headwater "
                  "to outlet path of a river.' A geoconnex.us mainstem URI, equivalent to a "
                  "level path in NHDPlus HR.",
    "universalreferenceid": "Persistent identifier appropriate for the hydrologic location "
                            "type.",
    "gnisid": "Geographic Names Information System (GNIS) identifier of the feature's name; "
              "null if the feature has no name.",
    "gnisidlabel": "Official name of the feature corresponding to the gnisid.",
    "workunitid": "The Elevation-Derived Hydrography (EDH) contract ID for this area; 'NHD' "
                  "for data imported from the National Hydrography Dataset.",
    "areasqkm": "Area of the feature in square kilometres, computed in an equal-area "
                "projection.",
    "shape_Length": "Length of the geometry in the units of the source CRS (metres), as "
                    "written by the source geodatabase.",
    "shape_Area": "Area of the geometry in the units of the source CRS (square metres), as "
                  "written by the source geodatabase.",
    # flowline network attributes, ReadMe table 3
    "lengthkm": "Length of the flowline in kilometres, computed in an equal-area projection.",
    "waterbodyid3dhp": "The id3dhp of the waterbody that a waterbody connector flows "
                       "through.",
    "flowdirection": "Flow direction relative to the digitized direction. 0 unable to be "
                     "determined from the elevation surface; 1 in digitized direction, z "
                     "values on vertices flow downslope; 2 in digitized direction, z values "
                     "flow upslope.",
    "flowdirectionlabel": "Text of the flowdirection code.",
    "onsurface": "Vertical relationship: 0 above another hydrography feature, elevated above "
                 "the surface; 1 on the land surface; 2 below the land surface.",
    "onsurfacelabel": "Text of the onsurface code.",
    "catchmentid3dhp": "id3dhp of the aggregate catchment this flowline drains to (join to "
                       "catchments.id3dhp). Null where no catchment has been loaded.",
    "flowpathid3dhp": "id3dhp of the aggregate catchment, set only on flowlines along the "
                      "main path through that catchment. Null on every flowline in this "
                      "release (checked in catalog/catchments/AGENTS.md).",
    "streamlevel": "Numeric code that traces main paths of water flow upstream through the "
                   "drainage network.",
    "startflag": "1 if the flowline is a headwater according to the flow network table, "
                 "else 0.",
    "terminalflag": "1 if the flowline is a terminal feature (flows into the ocean, the Great "
                    "Lakes, Canada, Mexico or the ground), else 0.",
    "streamorder": "Strahler stream order. Does not increment when a path from a diversion "
                   "joins a main path.",
    "streamcalculator": "Stream order modified to track divergences; 0 along diverted paths.",
    "hydrosequence": "Nationally unique sequence number that places the flowline in "
                     "hydrologic sequence: where a path exists between two flowlines, the "
                     "upstream one has the larger value (a topological sort of the dendritic "
                     "network).",
    "dnhydrosequence": "Hydrosequence of the next flowline downstream on the main path. 0 at "
                       "a terminal flowline.",
    "uphydrosequence": "Hydrosequence of the next flowline upstream on the main path.",
    "dnlevelpath": "Level path of the next flowline downstream on the main path.",
    "uplevelpath": "Level path of the next flowline upstream on the main path.",
    "pathlength": "Distance in kilometres from this flowline to the terminal flowline "
                  "downstream along the main path.",
    "arbolatesum": "Sum of the lengths (km) of every flowline upstream in the network plus "
                   "this one.",
    "divergence": "0 no divergence; 1 main path through a divergence; 2 minor path through "
                  "a divergence.",
    "divergencelabel": "Text of the divergence code.",
    "rtrndivergence": "1 if one or more paths into this flowline start at a divergence that "
                      "rejoins the main path here, else 0.",
    "levelpath": "Hydrosequence of the most downstream flowline on the same level path "
                 "(the same river from headwater to mouth) as this flowline.",
    "terminalpath": "Hydrosequence of the terminal flowline of the basin this flowline is "
                    "in. Every flowline that drains to the same outlet shares it.",
    # catchment
    "totestdrainareasqkm": "Total estimated drainage area of all upstream catchments in "
                           "square kilometres.",
    # added by this mirror
    "m_start": "Added by this mirror. The M (measure) value of the first vertex of the "
               "source geometry. The source flowlines are XYZM; GeoParquet has no M, so the "
               "geometry keeps X, Y and Z and the measure at each end is kept here. On "
               "NHD-sourced flowlines (workunitid 'NHD') it is the legacy NHD reach measure "
               "(0 to 100, decreasing downstream); on EDH flowlines it is 0.",
    "m_end": "Added by this mirror. The M value of the last vertex of the source geometry. "
             "See m_start.",
    "huc2": "Added by this mirror. The two-digit hydrologic region (WBD HUC2) that contains "
            "a point on the feature (ST_PointOnSurface), from the Watershed Boundary Dataset "
            "national GeoPackage. Also the partition key of the partitioned collections.",
    "huc12": "Added by this mirror. The twelve-digit WBD subwatershed (HUC12) that contains "
             "a point on the feature (ST_PointOnSurface). Null when the point falls in no "
             "HUC12 polygon; huc2 then comes from the nearest one.",
    # featuretype descriptions are built per layer from the code lists below
    "featuretype": "Feature type code; see the code list of the layer.",
    "featuretypelabel": "Text of the featuretype code.",
    "geometry": "Geometry in the source CRS (see proj:code), with the source Z values in "
                "metres (NAVD88). On EDH features Z is the 3DEP-derived elevation; on "
                "NHD-sourced features it is mostly 0, but some Alaska NHD features carry Z.",
    "bbox": "Bounding box of the geometry in the source CRS (GeoParquet 1.1 covering), for "
            "bbox-filtered reads.",
}


# ------------------------------------------------------------------ layout

def item_id(region: str, part: str | None = None) -> str:
    """conus-huc2-05 for a CONUS HUC2 partition, else the region."""
    return f"{region}-{part}" if part else region


def data_path(slug: str, region: str, part: str | None = None) -> str:
    """Path of a GeoParquet file under the catalog root (and the bucket prefix)."""
    i = item_id(region, part)
    return f"{slug}/{i}/{i}.parquet"

# WBD HU2 names (WBDHU2.name in the WBD national GeoPackage).
HUC2_NAMES = {
    "01": "New England Region", "02": "Mid Atlantic Region", "03": "South Atlantic-Gulf Region",
    "04": "Great Lakes Region", "05": "Ohio Region", "06": "Tennessee Region",
    "07": "Upper Mississippi Region", "08": "Lower Mississippi Region",
    "09": "Souris-Red-Rainy Region", "10": "Missouri Region", "11": "Arkansas-White-Red Region",
    "12": "Texas-Gulf Region", "13": "Rio Grande Region", "14": "Upper Colorado Region",
    "15": "Lower Colorado Region", "16": "Great Basin Region", "17": "Pacific Northwest Region",
    "18": "California Region", "19": "Alaska Region",
}


# Collections that exist only in a few EDH work units: their thumbnail frames
# this work unit (Pennsylvania, the largest in CONUS) instead of all of CONUS.
THUMBNAIL_WORKUNIT = {"catchments": "300269", "network-locations": "300269"}
