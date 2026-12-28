"""P02 — passo 7: séries no tempo e assinatura horária.

Perguntas: quantos eventos por ano? A que horas e em que dias ocorrem as detonações,
e em que isso difere dos sismos naturais?

Cuidados:
  - naturais: até 2022 os boletins cobrem o Norte de Minas; de 2023 em diante, Minas inteira.
    O total anual não é comparável, então a série de naturais usa só Montes Claros;
  - anos com estação desligada (time.incomplete_years) são marcados, não corrigidos;
  - hora: eventos com `time_basis_uncertain` ficam fora. A hora de Montes Claros é UTC-3
    e as horas são usadas como publicadas;
  - Gutenberg-Richter não é calculado: são poucos sismos naturais em Montes Claros e a
    cobertura estadual muda no meio da série.

Saídas (projects/02-.../outputs/):
  tables/events_by_month.csv, tables/hour_weekday.csv, tables/time_signature.csv,
  tables/blast_magnitude_by_year.csv
  figures/events_by_year, figures/blast_signature, figures/blast_magnitude (.png e .svg)

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/07_time_patterns.py
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

from geoportfolio import carto
from geoportfolio.io import repo_root

ROOT = repo_root()
OUT = ROOT / "projects" / "02-seismicity-montes-claros" / "outputs"
TABLES, FIGS = OUT / "tables", OUT / "figures"
BLAST, NATURAL = carto.OKABE_ITO["vermillion"], carto.OKABE_ITO["blue"]
SOURCE = "NES/Unimontes seismic bulletins, 2014 to October 2026"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def clean_axes(ax, grid=None):
    """Eixos discretos: só a linha de base e, se pedido, uma grade leve."""
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, labelsize=5.5, colors=carto.INK)
    if grid:
        ax.grid(axis=grid, color="#e6e6e6", lw=0.4)
        ax.set_axisbelow(True)


def footer(fig, note):
    """Rodapé dos gráficos (sem CRS, porque não são mapas)."""
    fig.text(0.03, 0.018, carto.wrap(f"{note}  ·  Data: {SOURCE}  ·  Chart: Samuel Marques", 1128, 4.2),
             fontsize=4.2, color=carto.MUTED, va="bottom", linespacing=1.3)


def fig_years(blasts, natural, cfg):
    """Barras por ano: detonações e sismos naturais em Montes Claros, cada um com seu eixo."""
    years = list(range(2014, 2027))
    fig, (ax,) = carto.new_panels(
        "Blasts every year, few natural earthquakes in the city",
        "Events per year in Montes Claros. Pale bars: incomplete record (stations off, or year not finished).", ncols=1)
    x0, y0, w, h = ax.get_position().bounds
    ax.remove()
    for i, (data, colour, name) in enumerate([(blasts, BLAST, "Quarry blasts"),
                                              (natural, NATURAL, "Natural earthquakes")]):
        a = fig.add_axes([x0 + 0.01, y0 + 0.03 + (0 if i else h * 0.46), w - 0.01, h * (0.29 if i else 0.44)])
        n = data.time.dt.year.value_counts().reindex(years, fill_value=0)
        alpha = [0.4 if y in cfg["incomplete_years"] else 1 for y in years]
        for y, v, al in zip(years, n, alpha):
            if y in cfg["missing_years"]:
                a.text(y, 0, "no\ndata", ha="center", va="bottom", fontsize=5, color=carto.MUTED)
                continue
            a.bar(y, v, width=0.68, color=colour, alpha=al)
            a.text(y, v + n.max() * 0.03, str(v), ha="center", va="bottom", fontsize=5.5)
        a.set_ylim(0, n.max() * 1.25)
        a.set_yticks([])
        a.set_xticks(years, years if i else [""] * len(years))
        a.set_title(name, loc="left", fontsize=6, fontweight="bold", pad=5)
        clean_axes(a)
    footer(fig, "The two panels have different vertical scales. Pale years: station outages reported in the bulletins "
                "(2014, 2015, 2016, 2019) and 2026 up to October")
    carto.save_figure(fig, FIGS / "events_by_year")
    plt.close(fig)


def fig_signature(tables, totals, share):
    """Mapa de calor hora × dia da semana, em % dos eventos de cada tipo."""
    fig, axes = carto.new_panels(
        f"{share:.0f}% of quarry blasts fall at 11:00–13:00 or 15:00–18:00",
        "Share of events by hour and weekday (% of each group, same colour scale). Blasts follow working hours; "
        "natural earthquakes occur at any time.", gap=0.09)
    cmap = LinearSegmentedColormap.from_list("blast", ["#f7f3f0", "#f0b48a", "#d55e00", "#6b2f00"])
    top = max(t.to_numpy().max() for t in tables.values())
    for ax, (name, t) in zip(axes, tables.items()):
        x0, y0, w, h = ax.get_position().bounds
        ax.set_position([x0 + 0.045, y0 + 0.1, w - 0.045, h - 0.145])
        im = ax.pcolormesh(np.arange(8), np.arange(25), t.to_numpy(), cmap=cmap, vmin=0, vmax=top,
                           edgecolors="white", lw=0.5)
        ax.invert_yaxis()
        ax.set_xticks(np.arange(7) + 0.5, DAYS)
        ax.set_yticks(np.arange(0, 25, 3), [f"{h:02d}:00" for h in range(0, 25, 3)])
        ax.set_title(f"{name} ({totals[name]:,})", loc="left", fontsize=5.5, fontweight="bold", pad=3)
        clean_axes(ax)
        ax.spines["bottom"].set_visible(False)
    cax = fig.add_axes([0.36, 0.135, 0.28, 0.014])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0, labelsize=5)
    cb.ax.set_title("% of events in the group", fontsize=5, pad=2)
    footer(fig, "Times as published. Natural events with an uncertain time basis are left out")
    carto.save_figure(fig, FIGS / "blast_signature")
    plt.close(fig)


def fig_magnitude(blasts, stats):
    """Magnitude das detonações por ano: cada evento, faixa interquartil e mediana."""
    fig, (ax,) = carto.new_panels(
        "Published blast magnitudes drop between 2017 and 2019",
        "Each dot is one blast in Montes Claros; the box is the middle half of the year and the line is the median. "
        "The cause of the step is not stated in the bulletins.", ncols=1)
    x0, y0, w, h = ax.get_position().bounds
    ax.set_position([x0 + 0.065, y0 + 0.03, w - 0.065, h - 0.03])
    rng = np.random.default_rng(0)      # espalhamento horizontal só para separar os pontos
    ok = blasts[~blasts["flags"].fillna("").str.contains("magnitude_outlier")]
    ax.scatter(ok.time.dt.year + rng.uniform(-0.28, 0.28, len(ok)), ok.magnitude, s=2.2, color=BLAST, alpha=0.35, lw=0)
    for r in stats.itertuples():
        ax.bar(r.year, r.q75 - r.q25, bottom=r.q25, width=0.7, facecolor="none", edgecolor=carto.INK, lw=0.5)
        ax.plot([r.year - 0.35, r.year + 0.35], [r.median] * 2, color=carto.INK, lw=1.4)
        ax.text(r.year, 2.98, f"{r.median:.2f}", ha="center", fontsize=5.5)
    ax.text(2018, 1.6, "no data", ha="center", fontsize=5, color=carto.MUTED)
    ax.text(2013.45, 2.98, "Median", ha="right", fontsize=5.5, color=carto.MUTED)
    ax.set_xlim(2013.5, 2026.5)
    ax.set_ylim(0, 3.15)
    ax.set_yticks([0, 0.5, 1, 1.5, 2, 2.5])
    ax.set_xticks(range(2014, 2027))
    ax.set_ylabel("Magnitude", fontsize=5.5)
    clean_axes(ax, "y")
    footer(fig, "One 2015 blast published with magnitude 5.5 (probable typing error) is left out of the chart")
    carto.save_figure(fig, FIGS / "blast_magnitude")
    plt.close(fig)


def main() -> None:
    with open(ROOT / "config" / "seismicity.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)["time"]
    c = pd.read_csv(ROOT / "data/processed/p02/nes_catalogue.csv")
    c["time"] = pd.to_datetime(c.date + " " + c.time_local)
    blasts = c[c.type == "artificial"]
    natural = c[c.type == "natural"]
    natural_mc = natural[natural.municipality == "Montes Claros"]
    timed = natural[~natural["flags"].fillna("").str.contains("time_basis_uncertain")]

    # eventos por mês em Montes Claros
    m = pd.concat([blasts, natural_mc])
    (m.groupby([m.time.dt.year.rename("year"), m.time.dt.month.rename("month"), "type"]).size()
     .rename("events").reset_index().to_csv(TABLES / "events_by_month.csv", index=False))

    # assinatura: % por hora × dia da semana, e resumo das janelas
    groups = {"Quarry blasts, Montes Claros": blasts, "Natural earthquakes, Minas Gerais": timed}
    heat, long, summary = {}, [], []
    for name, g in groups.items():
        tab = (pd.crosstab(g.time.dt.hour.rename("hour"), g.time.dt.day_of_week.rename("weekday"))
               .reindex(index=range(24), columns=range(7), fill_value=0))
        heat[name] = tab / len(g) * 100
        s = tab.stack().rename("events").reset_index()

        long.append(s.assign(group=name, weekday=s.weekday.map(dict(enumerate(DAYS)))))
        window = g.time.dt.hour.isin(cfg["blast_hours"])
        summary.append({"group": name, "events": len(g),
                        "pct_in_blast_hours": round(window.mean() * 100, 1),
                        "pct_in_blast_hours_if_uniform": round(len(cfg["blast_hours"]) / 24 * 100, 1),
                        "pct_monday_to_friday": round((g.time.dt.day_of_week < 5).mean() * 100, 1),
                        "sunday_events": int((g.time.dt.day_of_week == 6).sum()),
                        "events_18h_to_08h": int((~g.time.dt.hour.between(8, 17)).sum())})
    pd.concat(long)[["group", "weekday", "hour", "events"]].to_csv(TABLES / "hour_weekday.csv", index=False)
    summary = pd.DataFrame(summary)
    summary.to_csv(TABLES / "time_signature.csv", index=False)

    # magnitude por ano; mediana e quartis não são afetados pelo valor 5,5 marcado
    q = blasts.groupby(blasts.time.dt.year.rename("year")).magnitude
    stats = pd.DataFrame({"events": q.size(), "q25": q.quantile(.25), "median": q.median(),
                          "q75": q.quantile(.75), "max_published": q.max()}).reset_index()
    stats.to_csv(TABLES / "blast_magnitude_by_year.csv", index=False)

    fig_years(blasts, natural_mc, cfg)
    fig_signature(heat, {k: len(v) for k, v in groups.items()}, summary.pct_in_blast_hours[0])
    fig_magnitude(blasts, stats)
    print(summary.T.to_string(), stats.to_string(index=False), sep="\n\n")


if __name__ == "__main__":
    main()
