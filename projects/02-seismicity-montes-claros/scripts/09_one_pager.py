"""P02 — passo 9: one-pager (1 página A4): mapa, 3 números, método em 4 linhas e link.

Usa as camadas e os números de 08_hero_map.py (função load_context), então nenhum
resultado é digitado à mão.

Saídas:
  outputs/one-pager.pdf   A4 retrato
  outputs/one-pager.png   prévia (150 dpi)

Rodar da raiz do repositório (depois de 08_hero_map.py):
    python projects/02-seismicity-montes-claros/scripts/09_one_pager.py
"""

import importlib.util
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

from geoportfolio import dashboard as dash
from geoportfolio import i18n
from geoportfolio.carto import OKABE_ITO
from geoportfolio.io import load_config

# o nome do arquivo começa com dígito, então é carregado pelo caminho
_spec = importlib.util.spec_from_file_location("hero08", Path(__file__).resolve().parent / "08_hero_map.py")
hero = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hero)

A4 = (8.27, 11.69)   # polegadas
URL = "https://sam35marques.github.io/geo-portfolio/projects/seismicity-montes-claros.html"
INK, INK2, MUTED = dash.DASH["ink"], dash.DASH["ink2"], dash.DASH["muted"]
fmt = dash.fmt_int


def card(fig, x, y, w, h):
    """Cartão branco com borda fina (coordenadas da figura)."""
    fig.add_artist(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.008",
                                  transform=fig.transFigure, fc="white", ec=dash.DASH["line"], lw=0.8,
                                  zorder=1, mutation_aspect=A4[0] / A4[1]))


def main() -> None:
    L = hero.load_context()
    city = load_config("montes_claros")
    years = pd.read_csv(hero.OUT / "tables/events_by_year.csv")
    n_city = years.in_montes_claros.sum()          # naturais + detonações publicados para a cidade
    b, n_build, px, db = L.blasts, L.n_build, L.px, L.db

    plt.rcParams["font.family"] = dash.FONT
    fig = plt.figure(figsize=A4, facecolor=dash.DASH["bg"])

    # --- cabeçalho ---
    fig.text(0.06, 0.962, "PROJECT 02 · SEISMICITY · MONTES CLAROS, MINAS GERAIS, BRAZIL", fontsize=7.5, color=INK2,
             weight="bold")
    fig.text(0.06, 0.940, "Quarry blasts next to the city", fontsize=21, color=INK, va="top", weight="semibold")
    fig.text(0.06, 0.902, i18n.fill(
        f"Of the {fmt(n_city)} seismic events published for Montes Claros in 2014–2026, {fmt(b.events)} are quarry "
        f"blasts. Those located in 2022 form two clusters at the city's edge.", 92),
        fontsize=10, color=INK2, va="top", linespacing=1.4)

    # --- mapa, localizador e legenda ---
    card(fig, 0.04, 0.395, 0.92, 0.465)
    ax = fig.add_axes([0.05, 0.405, 0.66, 0.445])
    ax.set_zorder(2)
    hero.draw_map(ax, L, card=(3900, 1050), b_dx=None)
    lon, lat = gpd.GeoSeries([L.edge.centroid], crs=L.crs).to_crs(4326).iloc[0].coords[0]
    dash.locator(fig, [0.725, 0.70, 0.19, 0.14], gpd.read_file(f"zip://{city['paths']['world_countries'].as_posix()}"),
                 gpd.read_file(city["paths"]["brazil_states"]), city["city"]["state_ibge_code"], (lon, lat),
                 city["city"]["name"])
    y = hero.legend_rows(fig, 0.752, 0.668, 0.029, size=8, dx=0.024, box=(0.022, 0.012), wrap=25)
    fig.text(0.740, y + 0.004, "SIRGAS 2000 / UTM 23S", fontsize=7, color=MUTED, va="top", zorder=3)

    # --- três números ---
    kpis = [(fmt(b.events), "quarry blasts recorded", f"of {fmt(n_city)} events published for the city, 2014–2026 "
             "(no 2018 data)"),
            (f"{b.pct_in_blast_hours:.0f}%", "of blasts in five hours of the day",
             f"11:00–13:00 and 15:00–18:00; {b.pct_in_blast_hours_if_uniform:.0f}% if spread evenly"),
            (fmt(n_build[2000]), "buildings within 2 km", f"of the 2022 blast clusters; {fmt(n_build[1000])} within 1 km "
             f"and {fmt(n_build[5000])} within 5 km")]
    for i, (val, lab, note) in enumerate(kpis):
        x = 0.04 + i * 0.31
        card(fig, x, 0.245, 0.30, 0.13)
        fig.text(x + 0.02, 0.355, val, fontsize=24, color=INK, family=dash.FONT_LIGHT, va="top")
        fig.text(x + 0.02, 0.310, lab, fontsize=8.8, color=INK, weight="semibold", va="top")
        fig.text(x + 0.02, 0.290, i18n.fill(note, 42), fontsize=7.3, color=INK2, va="top", linespacing=1.3)

    # --- método e limites ---
    card(fig, 0.04, 0.075, 0.92, 0.152)
    fig.text(0.06, 0.212, "Method", fontsize=10, color=INK, weight="semibold", va="top")
    fig.text(0.06, 0.190, "\n".join([
        f"1. Event tables read from {L.n_bulletins} public NES/Unimontes PDF bulletins and checked against their printed counts.",
        "2. Monthly and annual editions merged into one catalogue; doubtful records flagged, not deleted.",
        f"3. Located blasts grouped with DBSCAN ({db['eps_m']} m, {db['min_samples']} events) and compared with ANM mining "
        "concessions.",
        f"4. Google Open Buildings v3 (confidence ≥ {px['confidence_main']}) counted by distance to the cluster edge."]),
        fontsize=8.2, color=INK2, va="top", linespacing=1.55)
    fig.text(0.06, 0.120, i18n.fill(
        "Seismic, mining and building data are public. Limits: proximity only; no vibration, damage or risk was measured. Blasts have coordinates only for "
        "January–August 2022. Natural events keep the class published by NES. Building counts change with the "
        "detection confidence.", 125), fontsize=7.5, color=MUTED, va="top", linespacing=1.4)

    # --- rodapé ---
    fig.text(0.06, 0.050, "Full case study, code and data sources:", fontsize=8, color=INK2)
    fig.text(0.06, 0.033, URL, fontsize=8.5, color=OKABE_ITO["blue"], weight="semibold", url=URL)
    fig.text(0.06, 0.014, "Samuel Marques · 2026 · Text and figures CC BY 4.0 · Code MIT · Data: NES/Unimontes seismic "
             "bulletins, ANM SIGMINE, Google Open Buildings, Leite (2006)", fontsize=6.3, color=MUTED)

    fig.savefig(i18n.localized(hero.OUT / "one-pager.pdf"), facecolor=dash.DASH["bg"], dpi=200)
    fig.savefig(i18n.localized(hero.OUT / "one-pager.png"), dpi=150, facecolor=dash.DASH["bg"])
    plt.close(fig)
    print("one-pager:", hero.OUT / "one-pager.pdf")


if __name__ == "__main__":
    main()
