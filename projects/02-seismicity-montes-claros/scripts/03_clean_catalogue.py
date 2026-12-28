"""P02 — passo 3: normalizar o catálogo extraído, juntar edições e marcar problemas.

Entrada: data/interim/p02/catalogue_extracted.csv (passo 2, textos como no PDF).

O que faz:
  1. converte data, hora, coordenadas (decimal ou graus-minutos-segundos) e magnitude;
     "//////" e célula vazia viram nulo. Nenhuma coordenada é inventada;
  2. corrige o ano quando ele não é o da edição (erro de digitação da fonte);
  3. padroniza o nome do município pela lista do IBGE;
  4. junta o mesmo evento publicado no boletim mensal e no anual. Os valores da edição
     anual prevalecem (é a revisão mais recente); as coordenadas vêm de quem as tiver;
  5. marca cada caso duvidoso na coluna `flags`, sem apagar a linha.

Saídas:
  data/processed/p02/nes_catalogue.csv                um registro por evento (não é publicado)
  projects/02-.../outputs/tables/catalogue_qa.csv     quantos registros por tipo de problema
  projects/02-.../outputs/tables/events_by_year.csv   eventos por ano e tipo, com e sem coordenada

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/03_clean_catalogue.py
"""

import difflib
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
TABLES = ROOT / "projects" / "02-seismicity-montes-claros" / "outputs" / "tables"
CATALOGUE = ROOT / "data" / "processed" / "p02" / "nes_catalogue.csv"


def key(name: str) -> str:
    """Nome sem acento, sinal ou maiúscula, para comparar grafias."""
    t = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", " ", t).strip()


def to_degrees(raw):
    """'-16,69' | '-16.678°' | 16°41'7.34\"S -> graus decimais (nulo se não houver número)."""
    if not isinstance(raw, str) or not re.search(r"\d", raw):
        return None
    if re.search(r"[SNOWL]$", raw):
        d, m, s = (float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", raw))
        value = d + m / 60 + s / 3600
        return -value if raw[-1] in "SOW" else value
    return float(raw.replace("°", "").replace(",", ".").strip())


def same_event(a, b, cfg):
    """Compara dois registros do mesmo tipo. Devolve None (diferentes) ou o tipo de coincidência."""
    dt = abs((a["time"] - b["time"]).total_seconds()) / 3600
    if a["type"] == "artificial":
        return "same_time" if dt == 0 else None      # sem coordenadas: só hora idêntica
    if max(abs(a["lat"] - b["lat"]), abs(a["lon"] - b["lon"])) > cfg["same_event_max_deg"]:
        return None
    return {0: "same_time", cfg["time_offset_h"]: "time_offset", 24: "date_conflict"}.get(dt)


def main() -> None:
    with open(ROOT / "config" / "seismicity.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)["qa"]
    raw = pd.read_csv(ROOT / "data" / "interim" / "p02" / "catalogue_extracted.csv")

    # nomes oficiais dos municípios de MG (setores do Censo 2022)
    mun = gpd.read_file(ROOT / "data/raw/population/ibge_census_2022/MG_setores_CD2022.gpkg",
                        columns=["NM_MUN"], ignore_geometry=True).NM_MUN.unique()
    official = {key(n): n for n in mun}

    rows = []
    for r in raw.itertuples():
        flags = set()
        when = pd.Timestamp(f"{r.event_date} {re.sub(':+', ':', r.time_raw)}")
        edition_year = int(re.findall(r"20\d\d", r.label)[-1])
        if when.year != edition_year and cfg["fix_year_to_edition"]:
            when = when.replace(year=edition_year)
            flags.add("year_corrected")
        if isinstance(r.source_issue, str):
            place = "Montes Claros"                  # o título da tabela diz "em Montes Claros"
            flags.add("municipality_from_table_title")
        else:
            k = key(re.sub(r"\s*[-/]\s*MG$", "", r.place_raw))
            match = k if k in official else difflib.get_close_matches(k, official, 1, 0.9)[0]
            place = official[match]
        mag = float(r.mag_raw.replace(",", "."))
        if r.section == "artificial" and mag > cfg["artificial_mag_flag"]:
            flags.add("magnitude_outlier")
        annual = "/" not in r.label or "Especial" in r.label
        rows.append({"time": when, "type": r.section, "lat": to_degrees(r.lat_raw), "lon": to_degrees(r.lon_raw),
                     "municipality": place, "magnitude": mag, "annual": annual,
                     "source": f"{r.source_file} p.{r.page}", "flags": flags})

    # anuais primeiro: elas prevalecem; cada mensal procura seu par
    rows.sort(key=lambda x: (not x["annual"], x["time"]))
    events = []
    for r in rows:
        hit = None
        for e in events:
            # duas linhas da MESMA edição anual são registros distintos na fonte
            if e["type"] == r["type"] and not (e["annual"] and r["annual"]):
                kind = same_event(e, r, cfg)
                if kind:
                    hit = e
                    break
        if hit is None:
            events.append({**r, "sources": [r["source"]], "editions": {r["annual"]}})
            continue
        hit["sources"].append(r["source"])
        hit["editions"].add(r["annual"])
        hit["flags"] |= r["flags"]
        if kind != "same_time":
            hit["flags"].add({"time_offset": "monthly_time_3h_ahead", "date_conflict": "date_differs_24h"}[kind])
        if hit["magnitude"] != r["magnitude"]:
            hit["flags"].add("magnitude_differs_between_editions")
        if pd.isna(hit["lat"]):
            hit["lat"], hit["lon"] = r["lat"], r["lon"]

    cat = pd.DataFrame(events).sort_values(["time", "type"]).reset_index(drop=True)

    # marcas que dependem do conjunto
    same_second = cat.duplicated(["time", "type"], keep=False)
    # mensal de 2023 sem par na edição anual: a hora pode estar em UTC e não há como conferir
    unsure = ((cat.type == "natural") & (cat.time.dt.year == 2023)
              & cat.editions.map(lambda s: s == {False}))
    states = gpd.read_file(ROOT / "data/raw/boundaries/ibge/brasil_ufs.geojson").to_crs(4326)
    pts = gpd.GeoSeries(gpd.points_from_xy(cat.lon, cat.lat), crs=4326)
    code = next(c for c in states.columns if (states[c].astype(str) == "31").any())   # 31 = MG
    mg = states[states[code].astype(str) == "31"].union_all()
    outside = cat.lat.notna() & ~pts.within(mg)
    for mask, name in [(same_second, "same_second_pair"), (unsure, "time_basis_uncertain"),
                       (outside, "outside_minas_gerais")]:
        for i in cat.index[mask]:
            cat.at[i, "flags"].add(name)

    out = pd.DataFrame({
        "event_id": [f"NES-{i + 1:04d}" for i in cat.index],
        "date": cat.time.dt.strftime("%Y-%m-%d"), "time_local": cat.time.dt.strftime("%H:%M:%S"),
        "type": cat.type, "lat": cat.lat.round(6), "lon": cat.lon.round(6),
        "municipality": cat.municipality, "magnitude": cat.magnitude,
        "flags": cat["flags"].map(lambda s: ";".join(sorted(s))),
        "sources": cat.sources.map("; ".join)})
    TABLES.mkdir(parents=True, exist_ok=True)
    CATALOGUE.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(CATALOGUE, index=False)

    qa = [("rows_extracted", len(raw)), ("events", len(out)), ("rows_merged_as_duplicates", len(raw) - len(out)),
          ("natural", (out.type == "natural").sum()), ("artificial", (out.type == "artificial").sum()),
          ("artificial_with_coordinates", ((out.type == "artificial") & out.lat.notna()).sum()),
          ("natural_without_coordinates", ((out.type == "natural") & out.lat.isna()).sum())]
    qa += [(f"flag:{k}", v) for k, v in out["flags"].str.split(";").explode().replace("", None).value_counts().items()]
    pd.DataFrame(qa, columns=["item", "count"]).to_csv(TABLES / "catalogue_qa.csv", index=False)

    by = (out.assign(year=cat.time.dt.year, has_coord=out.lat.notna())
          .groupby(["year", "type"]).agg(events=("event_id", "size"), with_coordinates=("has_coord", "sum"),
                                         in_montes_claros=("municipality", lambda s: (s == "Montes Claros").sum()))
          .reset_index())
    by.to_csv(TABLES / "events_by_year.csv", index=False)
    print(pd.DataFrame(qa).to_string(index=False, header=False))
    print(by.to_string(index=False))


if __name__ == "__main__":
    main()
