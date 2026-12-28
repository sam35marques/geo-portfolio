"""P02 — passo 5: aglomerados de detonações e conferência com a mineração (SIGMINE).

Pergunta: de onde vêm as detonações registradas em Montes Claros?

  1. usa só as detonações COM coordenadas (boletins mensais de janeiro a agosto de 2022);
  2. agrupa com DBSCAN: pontos com pelo menos `min_samples` vizinhos a até `eps_m`
     formam um aglomerado; pontos isolados ficam de fora ("noise");
  3. repete com outros valores para ver se o resultado depende da escolha;
  4. confere quantos pontos caem dentro de concessões de lavra da ANM.

Cuidado ao ler: o NES localiza os eventos com duas estações e escreve que os epicentros
"coincidem com a localização das mineradoras". Não se sabe se a posição das pedreiras
ajudou a localizar os eventos; por isso a conferência com o SIGMINE mostra coerência,
não é uma validação independente. O titular do processo não é publicado.

Saídas:
  projects/02-.../outputs/tables/blast_clusters.csv               resumo por aglomerado
  projects/02-.../outputs/tables/blast_clusters_sensitivity.csv   efeito de eps e min_samples
  projects/02-.../outputs/tables/blast_mining_check.csv           pontos por processo minerário
  data/processed/p02/blast_clusters.gpkg                          camadas points, clusters, mining

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/05_blast_clusters.py
"""

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import yaml
from sklearn.cluster import DBSCAN

ROOT = Path(__file__).resolve().parents[3]
TABLES = ROOT / "projects" / "02-seismicity-montes-claros" / "outputs" / "tables"


def main() -> None:
    with open(ROOT / "config" / "seismicity.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    crs, cl, mn = cfg["crs_metric"], cfg["clusters"], cfg["mining"]

    cat = pd.read_csv(ROOT / "data/processed/p02/nes_catalogue.csv")
    cat = cat[(cat.type == "artificial") & cat.lat.notna()]
    pts = gpd.GeoDataFrame(cat, geometry=gpd.points_from_xy(cat.lon, cat.lat), crs=4326).to_crs(crs)
    xy = np.c_[pts.geometry.x, pts.geometry.y]

    # sensibilidade: quantos aglomerados e quantos pontos isolados para cada escolha
    sens = []
    for eps in cl["eps_m_sensitivity"]:
        for ms in cl["min_samples_sensitivity"]:
            lab = DBSCAN(eps=eps, min_samples=ms).fit_predict(xy)
            sizes = sorted(np.bincount(lab[lab >= 0]).tolist(), reverse=True)
            sens.append({"eps_m": eps, "min_samples": ms, "clusters": len(sizes),
                         "cluster_sizes": " / ".join(map(str, sizes)), "noise_points": int((lab < 0).sum())})
    sens = pd.DataFrame(sens)

    # resultado principal; A = maior aglomerado
    lab = pd.Series(DBSCAN(eps=cl["eps_m"], min_samples=cl["min_samples"]).fit_predict(xy), index=pts.index)
    order = lab[lab >= 0].value_counts().index
    pts["cluster"] = lab.map({k: chr(65 + i) for i, k in enumerate(order)}).fillna("noise")

    mining = gpd.read_file(ROOT / mn["raw_dir"] / mn["sigmine_file"]).to_crs(crs)
    mining = mining[["PROCESSO", "FASE", "SUBS", "AREA_HA", "geometry"]]     # sem o nome do titular
    lease = mining[mining.FASE == mn["active_phase"]]
    pts["in_mining_concession"] = pts.within(lease.union_all())

    good = pts[pts.cluster != "noise"]
    summary = []
    for name, g in good.groupby("cluster"):
        centre = g.union_all().centroid
        c4326 = gpd.GeoSeries([centre], crs=crs).to_crs(4326).iloc[0]
        summary.append({"cluster": name, "events": len(g), "first_date": g.date.min(), "last_date": g.date.max(),
                        "centre_lat": round(c4326.y, 5), "centre_lon": round(c4326.x, 5),
                        "median_dist_to_centre_m": round(g.distance(centre).median()),
                        "max_dist_to_centre_m": round(g.distance(centre).max()),
                        "median_magnitude": g.magnitude.median(),
                        "in_mining_concession": int(g.in_mining_concession.sum())})
    summary = pd.DataFrame(summary)

    # processos que contêm pontos (polígonos podem se sobrepor: a soma pode passar do total)
    check = []
    for m in mining.itertuples():
        inside = pts[pts.within(m.geometry)]
        if len(inside):
            check.append({"process": m.PROCESSO, "phase": m.FASE, "substance": m.SUBS, "area_ha": m.AREA_HA,
                          "events_inside": len(inside),
                          **{f"cluster_{k}": int((inside.cluster == k).sum()) for k in summary.cluster}})
    check = pd.DataFrame(check).sort_values("events_inside", ascending=False)

    summary.to_csv(TABLES / "blast_clusters.csv", index=False)
    sens.to_csv(TABLES / "blast_clusters_sensitivity.csv", index=False)
    check.to_csv(TABLES / "blast_mining_check.csv", index=False)
    out = ROOT / "data" / "processed" / "p02" / "blast_clusters.gpkg"
    out.parent.mkdir(parents=True, exist_ok=True)
    pts.to_file(out, layer="points", driver="GPKG")
    hulls = good[["cluster", "geometry"]].dissolve("cluster").convex_hull
    gpd.GeoDataFrame(summary.set_index("cluster"), geometry=hulls, crs=crs).reset_index().to_file(
        out, layer="clusters", driver="GPKG")
    mining.to_file(out, layer="mining", driver="GPKG")

    print(f"detonações com coordenadas: {len(pts)} | em concessão de lavra: {pts.in_mining_concession.sum()} | "
          f"isoladas: {(pts.cluster == 'noise').sum()}")
    print(summary.to_string(index=False), sens.to_string(index=False), check.to_string(index=False), sep="\n\n")


if __name__ == "__main__":
    main()
