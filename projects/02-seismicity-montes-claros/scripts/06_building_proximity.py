"""P02 — passo 6: edificações perto dos aglomerados de detonação.

Conta edificações (Google Open Buildings v3) a até 1, 2 e 5 km dos aglomerados do passo 5.
É uma medida de PROXIMIDADE. Não diz nada sobre dano, vibração ou risco: isso depende
de carga, geologia e tipo de construção, que não estão nos dados.

  - distância = do ponto central da edificação até a borda do aglomerado mais próximo
    (envoltória convexa dos epicentros); dentro da envoltória a distância é zero;
  - para testar a escolha, repete a conta a partir do centro do aglomerado;
  - edificações: export próprio (gee_open_buildings_5km.js). Se ele ainda não existe, usa
    o do Projeto 1, que não cobre todo o raio maior. `area_covered_pct` diz quanto da
    área tem dado; abaixo de 100 %, a contagem é um valor mínimo.

Saída: projects/02-.../outputs/tables/building_proximity.csv

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/06_building_proximity.py
"""

import geopandas as gpd
import pandas as pd
import yaml
from shapely.geometry import box

from geoportfolio.exposure import read_open_buildings_csv
from geoportfolio.io import load_config, repo_root

ROOT = repo_root()
TABLES = ROOT / "projects" / "02-seismicity-montes-claros" / "outputs" / "tables"


def load_buildings(px, city, crs):
    """Edificações e retângulo coberto por elas: export do P02 ou, na falta dele, o do P01."""
    def rectangle(bbox):
        return gpd.GeoSeries([box(*bbox)], crs=4326).to_crs(crs).iloc[0]

    p01 = read_open_buildings_csv(city["paths"]["open_buildings"], crs)
    p01_extent = rectangle(city["open_buildings_export_bbox_4326"])
    path = ROOT / px["open_buildings"]
    if not path.exists():
        print(f"AVISO: {path.name} não existe; usando o export do Projeto 1 (cobertura parcial)")
        return p01, p01_extent
    p02, p02_extent = read_open_buildings_csv(path, crs), rectangle(px["open_buildings_bbox_4326"])
    # controle: onde os dois exports se sobrepõem, as contagens têm de ser iguais
    # (recuo de 100 m para não depender de edificações cortadas na borda)
    common = p01_extent.intersection(p02_extent).buffer(-100)
    n1, n2 = (int(d.centroid.within(common).sum()) for d in (p01, p02))
    print(f"edificações no export do P02: {len(p02):,} | na área comum: P01 {n1:,} × P02 {n2:,}")
    if n1 != n2:
        raise ValueError("os dois exports não coincidem na área comum: o CSV pode estar incompleto")
    return p02, p02_extent


def main() -> None:
    with open(ROOT / "config" / "seismicity.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    city, crs, px = load_config("montes_claros"), cfg["crs_metric"], cfg["proximity"]

    hulls = gpd.read_file(ROOT / "data/processed/p02/blast_clusters.gpkg", layer="clusters").set_index("cluster")
    pts = gpd.read_file(ROOT / "data/processed/p02/blast_clusters.gpkg", layer="points")
    centres = pts[pts.cluster != "noise"].dissolve("cluster").centroid
    b, extent = load_buildings(px, city, crs)
    centroids = b.geometry.centroid

    rows = []
    for ref, geoms in [("cluster edge", hulls.geometry), ("cluster centre", centres)]:
        targets = {f"cluster {k}": g for k, g in geoms.items()}
        targets["any cluster"] = geoms.union_all()
        for name, geom in targets.items():
            dist = centroids.distance(geom)
            for radius in px["radii_m"]:
                zone = geom.buffer(radius)
                covered = zone.intersection(extent).area / zone.area * 100
                for conf in px["confidence"]:
                    n = (dist <= radius) & (b.confidence >= conf)
                    rows.append({"measured_from": ref, "target": name, "radius_m": radius, "confidence_min": conf,
                                 "buildings": int(n.sum()),
                                 "built_area_km2": round(b.area_in_meters[n].sum() / 1e6, 2),
                                 "area_covered_pct": round(covered, 1)})
    t = pd.DataFrame(rows)
    t.to_csv(TABLES / "building_proximity.csv", index=False)
    inside = (centroids.within(hulls.union_all()) & (b.confidence >= px["confidence_main"])).sum()
    print(f"edificações dentro das envoltórias (pedreiras, já incluídas): {inside}")
    print(t[t.confidence_min == px["confidence_main"]].to_string(index=False))
    print(t[(t.target == "any cluster") & (t.measured_from == "cluster edge")].to_string(index=False))


if __name__ == "__main__":
    main()
