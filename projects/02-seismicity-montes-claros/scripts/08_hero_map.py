"""P02 — passo 8: mapa principal (1600 × 900 px, PNG e SVG).

Mostra os epicentros por tipo, as concessões de lavra da ANM e as edificações pela
distância ao aglomerado de detonação mais próximo (passo 6). Todos os números escritos
na prancha são lidos de outputs/tables/.

Regra de desenho: cartões e rótulos ficam fora da área mapeada (o raio de 5 km).

Saída: projects/02-.../outputs/maps/hero_blast_proximity.png e .svg

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/08_hero_map.py
"""

from types import SimpleNamespace

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import yaml
from matplotlib.patches import Rectangle

from geoportfolio import i18n
from geoportfolio.carto import OKABE_ITO
from geoportfolio.dashboard import DASH, H, W, Dashboard, callout, fmt_int, north, scalebar, soft_shadow
from geoportfolio.exposure import read_open_buildings_csv
from geoportfolio.io import load_aoi, load_config, repo_root

ROOT = repo_root()
OUT = ROOT / "projects" / "02-seismicity-montes-claros" / "outputs"
BLAST, NATURAL = OKABE_ITO["vermillion"], OKABE_ITO["blue"]
MINING_FILL, MINING_EDGE = "#F6E3B4", "#B98A1C"
# edificações: cinza-azulado, mais escuro = mais perto
BUILDING = {1000: "#23263F", 2000: "#7A80A0", 5000: "#C3C8D9"}


LEGEND = [("o", BLAST, "Located quarry blast (Jan–Aug 2022)"), ("D", NATURAL, "Natural earthquake, as classified by NES"),
          ("fill", MINING_FILL, "Mining concession (ANM)"), ("s", BUILDING[1000], "Building up to 1 km"),
          ("s", BUILDING[2000], "Building 1–2 km"), ("s", BUILDING[5000], "Building 2–5 km"),
          ("dash", DASH["ink"], "1 and 2 km from the clusters"), ("line", "#8A5A9E", "Urban perimeter")]


def load_context() -> SimpleNamespace:
    """Números (só das tabelas) e camadas do mapa. Reusado por 09_one_pager.py."""
    with open(ROOT / "config" / "seismicity.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    crs, px = cfg["crs_metric"], cfg["proximity"]
    gpkg = ROOT / "data/processed/p02/blast_clusters.gpkg"

    # --- números (só de tabelas) ---
    t = pd.read_csv(OUT / "tables/building_proximity.csv")
    t = t[(t.measured_from == "cluster edge") & (t.target == "any cluster") & (t.confidence_min == px["confidence_main"])]
    n_build = t.set_index("radius_m").buildings
    clusters = pd.read_csv(OUT / "tables/blast_clusters.csv").set_index("cluster")
    sig = pd.read_csv(OUT / "tables/time_signature.csv").set_index("group")
    blasts = sig.loc["Quarry blasts, Montes Claros"]
    n_bulletins = pd.read_csv(OUT / "tables/extraction_log.csv").source_file.nunique()
    db = cfg["clusters"]

    # --- camadas ---
    hulls = gpd.read_file(gpkg, layer="clusters").set_index("cluster")
    pts = gpd.read_file(gpkg, layer="points")
    mining = gpd.read_file(gpkg, layer="mining")
    mining = mining[mining.FASE == cfg["mining"]["active_phase"]]
    edge = hulls.union_all()
    zone = edge.buffer(max(px["radii_m"]))
    cat = pd.read_csv(ROOT / "data/processed/p02/nes_catalogue.csv")
    cat = cat[(cat.type == "natural") & (cat.municipality == "Montes Claros")]
    natural = gpd.GeoDataFrame(cat, geometry=gpd.points_from_xy(cat.lon, cat.lat), crs=4326).to_crs(crs).clip(zone)
    b = read_open_buildings_csv(ROOT / px["open_buildings"], crs)
    b = b[b.confidence >= px["confidence_main"]]
    xy = b.geometry.centroid
    dist = xy.distance(edge)
    aoi = load_aoi(load_config("montes_claros"), crs)

    assert (dist <= 5000).sum() == n_build[5000], "o mapa e a tabela não contam as mesmas edificações"
    return SimpleNamespace(**locals())


def draw_map(ax, L, card=(2900, 820), b_dx=3100) -> None:
    """Mapa da zona de 5 km. card = largura e altura dos balões (m); b_dx = deslocamento do balão B."""
    x0, y0, x1, y1 = L.zone.bounds
    extent = (x0 - 1500, y0 - 700, x1 + 1500, y1 + 700)
    soft_shadow(ax, L.zone, extent)
    z = gpd.GeoSeries([L.zone], crs=L.crs)
    z.plot(ax=ax, color="white", zorder=1)
    gpd.clip(L.mining, L.zone).plot(ax=ax, color=MINING_FILL, edgecolor=MINING_EDGE, lw=0.6, zorder=2)
    lower = 0
    for r in L.px["radii_m"]:
        sel = (L.dist <= r) & (L.dist > lower) if lower else L.dist <= r
        # rasterized: milhares de pontos deixariam o SVG pesado demais
        ax.scatter(L.xy[sel].x, L.xy[sel].y, s=0.9 if r == 5000 else 1.6, color=BUILDING[r], lw=0, zorder=3, rasterized=True)
        ring = L.edge.buffer(r)   # pode ter uma ou duas partes (um anel por aglomerado)
        for part in getattr(ring, "geoms", [ring]):
            ax.plot(*part.exterior.xy, color=DASH["ink"], lw=1.0, ls="-" if r == 5000 else (0, (4, 3)), zorder=5)
        lower = r
    gpd.clip(L.aoi, L.zone).boundary.plot(ax=ax, color="#8A5A9E", lw=1.3, zorder=4)
    z.boundary.plot(ax=ax, color=DASH["ink"], lw=1.4, zorder=6)
    ax.scatter(L.pts.geometry.x, L.pts.geometry.y, s=11, color=BLAST, edgecolors="white", lw=0.35, zorder=8)
    ax.scatter(L.natural.geometry.x, L.natural.geometry.y, s=34, marker="D", color=NATURAL, edgecolors="white", lw=0.8,
               zorder=7)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlim(extent[0], extent[2])
    ax.set_ylim(extent[1], extent[3])
    ax.apply_aspect()
    ax.axis("off")
    (mx0, mx1), (my0, my1) = ax.get_xlim(), ax.get_ylim()
    w, h = card
    if i18n.LANG == "pt":
        w *= 1.12                 # "detonações" ocupa mais espaço que "blasts"
    # posições escolhidas para as hastes não passarem por cima de sismos naturais
    b_x = L.hulls.geometry["B"].centroid.x + b_dx if b_dx else mx1 - w / 2 - 60
    for name, (bx, by) in {"A": (mx1 - w / 2 - 60, my1 - h / 2 - 150), "B": (b_x, my0 + h / 2 + 40)}.items():
        c = L.hulls.geometry[name].centroid
        callout(ax, c.x, c.y, f"Cluster {name}, 2022", f"{L.clusters.events[name]} blasts", BLAST,
                dx=bx - c.x, dy=by - c.y, w=w, h=h)
    scalebar(ax, mx0 + 200, my0 + 300)
    north(ax, mx0 + 700, my1 - 800)


def legend_rows(fig, x, y, step, size=9.5, dx=0.020, box=(0.018, 0.018), wrap=99) -> float:
    """Linhas da legenda em coordenadas da figura; devolve o y livre abaixo."""
    for kind, colour, label in LEGEND:
        if kind == "fill":
            fig.add_artist(Rectangle((x - box[0] / 2, y - box[1] / 2), *box, transform=fig.transFigure, fc=colour,
                                     ec=MINING_EDGE, lw=0.8, zorder=4))
        elif kind in ("dash", "line"):
            fig.add_artist(plt.Line2D([x - box[0] / 1.8, x + box[0] / 1.8], [y, y], color=colour, lw=1.4, zorder=4,
                                      ls=(0, (4, 3)) if kind == "dash" else "-"))
        else:
            fig.add_artist(plt.Line2D([x], [y], marker=kind, color=colour, ms=7 if kind == "s" else 7.5,
                                      mec="white", mew=0.6, ls="none", zorder=4))
        fig.text(x + dx, y, i18n.fill(label, wrap), fontsize=size, color=DASH["ink2"], va="center", zorder=4)
        y -= step
    return y


def main() -> None:
    L = load_context()
    px, n_build, blasts, db = L.px, L.n_build, L.blasts, L.db

    # --- prancha ---
    D = Dashboard("SEISMICITY · MONTES CLAROS, BRAZIL", "Project 02 · Quarry blasts and natural earthquakes, 2014–2026",
                  "NES/UNIMONTES BULLETINS", "Proximity, not damage or risk")
    y = D.title(0.03, 0.895, "Quarry blasts\nnext to the city",
                "Most seismic events recorded in Montes Claros are quarry blasts. Those located in 2022 "
                "form two clusters at the city's edge.", size=24)
    y = D.kpi_big(0.03, y, fmt_int(n_build[5000]), "Buildings within 5 km", "OPEN BUILDINGS V3 · FROM THE 2022 CLUSTERS")
    for r, colour in ((2000, "blue"), (1000, "purple")):
        D.kpi_row(0.03, y - 0.01, "house", colour, f"within {r // 1000} km", fmt_int(n_build[r]), "buildings")
        y -= 0.075
    D.kpi_row(0.03, y - 0.01, "wave", "vermillion", "blasts recorded, 2014–2026", fmt_int(blasts.events))
    D.ring(0.03, y - 0.125, blasts.pct_in_blast_hours / 100, "in five hours",
           "of the day: 11:00–13:00 and 15:00–18:00", width=0.105)

    # mapa: a zona de 5 km é a área mapeada; sobra margem nos cantos para os cartões
    ax = D.fig.add_axes([0.225, 0.075, 0.5, 0.845])
    draw_map(ax, L)

    # cartões à direita
    y = D.card(0.735, 0.545, 0.24, 0.365, "Legend")
    legend_rows(D.fig, 0.760, y - 0.008, 0.036)
    y = D.card(0.735, 0.325, 0.24, 0.20, "How it was made")
    D.text(0.749, y, 0.212, f"Events read from {L.n_bulletins} public NES/Unimontes bulletins (PDF). Blasts with coordinates grouped "
           f"with DBSCAN ({db['eps_m']} m, {db['min_samples']} events). Distances run from the cluster edge to each building centre.", size=9)
    y = D.card(0.735, 0.085, 0.24, 0.22, "Read with care")
    D.text(0.749, y, 0.212, "Blasts have coordinates only for January–August 2022. The map shows "
           f"{len(L.natural)} of the city's {len(L.cat)} natural events; many epicentres are rounded to about 1 km. "
           f"Building counts change with the detection confidence ({px['confidence_main']} here). "
           "No vibration or damage was measured.", size=9)
    D.footer("Data: NES/Unimontes seismic bulletins 2014–2026 · Google Open Buildings v3 · ANM SIGMINE (2026-12-23) · "
             "Planning Regions (Leite 2006; Decree 3,393/2016) · CRS: SIRGAS 2000 / UTM 23S (EPSG:31983)",
             "github.com/sam35marques/geo-portfolio")
    D.save(OUT / "maps/hero_blast_proximity")
    print(f"naturais no mapa: {len(L.natural)} de {len(L.cat)} | edificações: {n_build[5000]:,}")


if __name__ == "__main__":
    main()
