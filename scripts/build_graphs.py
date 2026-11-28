"""Build the GerryChain graph JSONs (VTDs + COI_POPS + enacted 2021 districts) for Colorado.
usage (repo root): python scripts/build_graphs.py [collection ...]     (default: every collection below)
Writes data/inputs/coi-graphs/co_<level>_<collection>.json.
The *_small variants (feasibility rule) are the src_economic / src_composite Congress graphs with the
Denver Basin community (coi_1, 4.42M people) removed from COI_POPS.
"""
import sys
import geopandas as gpd
import pandas as pd
from gerrychain import Graph
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root, for the coi package
from coi import paths

DIST_LEVELS = ["cog", "ss", "sh"]
CO_COI_MAP_DIR = paths.COI_MAPS
CO_COI_GRAPH_DIR = paths.COI_GRAPHS
ENACTED_SHP = {
    "cog": paths.ENACTED["cog"] / "2021_Approved_Congressional_Plan_with_Final_Adjustments/2021_Approved_Congressional_Plan_w_Final_Adjustments.shp",
    "ss": paths.ENACTED["ss"] / "2021_Approved_Senate_Plan_w_Final_Adjustments/2021_Approved_Senate_Plan_w_Final_Adjustments.shp",
    "sh": paths.ENACTED["sh"] / "2021_Approved_House_Plan_w_Final_Adjustments/2021_Approved_House_Plan_w_Final_Adjustments.shp",
}

# collection name -> geojson in data/inputs/coi-maps
CO_COI_MAPS = {
    # source-based collections (the paper)
    "src_resident": "src_resident.geojson",
    "src_public_services": "src_public_services.geojson",
    "src_equity": "src_equity.geojson",
    "src_economic": "src_economic.geojson",
    "src_composite": "src_composite.geojson",
    # draft collections
    "all_maps": "all_maps.geojson",
    "community": "community.geojson",
    "economy": "economy.geojson",
    "government_based": "government_based.geojson",
    "mixed_fillers": "mixed_fillers.geojson",
    "people_based": "people_based.geojson",
    "representable": "representable_labeled.geojson",
    "superclean": "superclean.geojson",
}


def init_co(coi_map_path, dist_level="cog", coi_map_name="graph"):
    print(f"initializing co ({dist_level}, coi_map: {coi_map_name})...")
    vtds = gpd.read_file(paths.VTDS / "co.shp")
    coi_map_path = Path(coi_map_path)
    if not coi_map_path.exists():
        coi_map_path = CO_COI_MAP_DIR / coi_map_path.name
    cois = gpd.read_file(coi_map_path)

    if cois.crs != vtds.crs:
        cois = cois.to_crs(vtds.crs)

    def get_coi_id(row):
        for col in ["entry_ID", "cluster", "GEOID", "OBJECTID", "id", "NAME"]:
            val = row.get(col)
            if not pd.isna(val) and str(val).strip() not in ("None", "nan", ""):
                return str(val).strip()
        return f"coi_{row.name}"

    cois["community_id"] = cois.apply(get_coi_id, axis=1)
    cois = cois[["community_id", "geometry"]].copy()

    vtds["TOTVOTES20"] = vtds["PRE20D"] + vtds["PRE20R"] + vtds["PRE20O"]
    vtds["vtd_area"] = vtds.geometry.area

    overlaps = gpd.overlay(vtds, cois, how="intersection")
    overlaps["coi_fraction"] = overlaps.geometry.area / overlaps["vtd_area"]
    clean_overlaps = overlaps[overlaps["coi_fraction"] > 0.01].copy()
    clean_overlaps["coi_pop"] = (
        clean_overlaps["TOTPOP"] * clean_overlaps["coi_fraction"]
    )

    coi_dict = {}
    for index, row in clean_overlaps.iterrows():
        vtd_name = row["NAME20"]
        cluster_id = str(row["community_id"])
        population_chunk = row["coi_pop"]

        if vtd_name not in coi_dict:
            coi_dict[vtd_name] = {}

        coi_dict[vtd_name][cluster_id] = {
            "pop": population_chunk,
            "category": "coi",
        }

    vtds["COI_POPS"] = [coi_dict.get(name, {}) for name in vtds["NAME20"]]

    dist_2021 = gpd.read_file(ENACTED_SHP[dist_level])

    dist_2021 = dist_2021.to_crs(vtds.crs)
    vtd_points = vtds.copy()
    vtd_points.geometry = vtd_points.representative_point()
    joined_vtds_2021 = gpd.sjoin(
        vtd_points, dist_2021, how="left", predicate="intersects"
    )
    vtds["district_2021"] = joined_vtds_2021["District"]

    vtds.geometry = vtds.geometry.buffer(0)
    g = Graph.from_geodataframe(vtds)

    CO_COI_GRAPH_DIR.mkdir(parents=True, exist_ok=True)
    out_path = CO_COI_GRAPH_DIR / f"co_{dist_level}_{coi_map_name}.json"
    g.to_json(out_path.as_posix())
    print(f"co initialized and graph saved to {out_path}")


if __name__ == "__main__":
    names = sys.argv[1:] or list(CO_COI_MAPS)
    for level in DIST_LEVELS:
        for map_name in names:
            init_co(coi_map_path=CO_COI_MAP_DIR / CO_COI_MAPS[map_name], dist_level=level, coi_map_name=map_name)
