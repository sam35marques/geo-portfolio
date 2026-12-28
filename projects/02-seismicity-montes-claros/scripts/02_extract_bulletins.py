"""P02 — passo 2: extrair as tabelas de sismos dos boletins do NES/Unimontes (PDF).

Os boletins são planilhas exportadas para PDF. Três armadilhas guiaram o método:

  1. Data em célula mesclada. Nos boletins mensais, quando um dia tem 2 ou mais
     eventos, a data ocupa uma célula alta, com o texto centralizado na vertical.
     A linha de texto de um evento pode então ficar ACIMA ou ABAIXO da data.
     Ler o texto corrido atribuiria o dia errado.
     Solução: usar a geometria da página. As linhas horizontais da grade que
     cruzam a coluna "Data" delimitam cada célula de data; o evento recebe a data
     escrita dentro da célula que contém a altura (y) do evento.

  2. Formato da data varia. As edições especiais antigas usam mês/dia/ano
     (ex.: 2/21/2014); as mensais usam dia/mês/ano. O formato é decidido por
     boletim e seção (ver `date_format`), e a escolha fica registrada.

  3. Textos sobrepostos. Em algumas páginas o rodapé "Org. FERREIRA..." ou espaços
     de outra camada caem em cima de uma linha da tabela; lendo por posição, as
     letras se misturam ("-44 , 7 0551682"). Solução: ler os caracteres na ordem
     em que estão gravados no PDF e retirar o rodapé antes de formar as palavras.

Verificação automática: os boletins publicam contagens por dia (mensais) ou por mês
(anuais), em grades "Dia 3 / Sismos: (2)". O script compara essas contagens com
o número de linhas extraídas e grava o resultado.

Este passo só EXTRAI: guarda os textos como estão no PDF (`*_raw`). Conversão de
coordenadas, magnitudes, duplicatas e outros controles de qualidade ficam no passo 3.

Saídas:
  data/interim/p02/catalogue_extracted.csv              uma linha por evento extraído
  projects/02-.../outputs/tables/extraction_log.csv     um registro por boletim e seção
  projects/02-.../outputs/tables/extraction_count_mismatches.csv   dias/meses que não batem

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/02_extract_bulletins.py
"""

import os
import re
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import pandas as pd
import pdfplumber
import yaml
from pdfplumber.utils import extract_words

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "seismic" / "nes_bulletins"
INTERIM = ROOT / "data" / "interim" / "p02"
TABLES = ROOT / "projects" / "02-seismicity-montes-claros" / "outputs" / "tables"

MONTHS = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho",
          "agosto", "setembro", "outubro", "novembro", "dezembro"]

# "/{1,2}" e ":{1,2}" aceitam os erros de digitação da fonte ("20/11//2015", "17::01:53");
# o texto original fica em date_raw / time_raw
DATE = re.compile(r"^\d{1,2}/{1,2}\d{1,2}/{1,2}\d{4}$")
TIME = re.compile(r"^\d{1,2}:{1,2}\d{2}(:{1,2}\d{2})?$")
# coordenada: decimal (com ou sem "°"), graus-minutos-segundos, ou "//////" (sem valor)
COORD = (r"(?:-?\d{1,2}[.,]\d+\s*°?"
         r"|-?\d{1,2}\s*°\s*\d{1,2}\s*['’′]\s*[\d.,]+\s*[\"”″]?\s*[SNOWL]"
         r"|/{2,}|-{2,}|—)")
MAG = r"(?P<mag>-?\d+(?:[.,]\d+)?)"
# resto da linha depois da hora: [latitude longitude] município magnitude.
# De 2023 em diante as detonações vêm sem coordenadas, por isso o par é opcional.
# O município tem de começar por letra: assim uma coordenada nunca vira nome de lugar.
ROW = re.compile(rf"^(?:(?P<lat>{COORD})\s+(?P<lon>{COORD})\s+)?(?P<place>[^\W\d_].*?)\s+{MAG}$")
# set. e nov./2025: a coluna Município traz um número (erro da fonte). A magnitude é lida
# normalmente e o número fica em place_raw, marcado em `source_issue`.
ROW_NUMERIC_PLACE = re.compile(rf"^(?P<lat>)(?P<lon>)(?P<place>\d+(?:[.,]\d+)?)\s+{MAG}$")


def plain(text: str) -> str:
    """Minúsculas e sem acentos, para comparar textos."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()


def drop_credit(chars):
    """Retira o crédito "Org. FERREIRA, M. F. F. 2022", que às vezes cobre uma linha da tabela.

    O crédito é um bloco contínuo de caracteres com a mesma fonte, tamanho e altura.
    """
    out, i = [], 0
    while i < len(chars):
        if "".join(c["text"] for c in chars[i:i + 4]) == "Org.":
            def style(c):
                return c["fontname"], round(c["size"], 1), round(c["top"], 1)
            ref = style(chars[i])
            while i < len(chars) and style(chars[i]) == ref:
                i += 1
        else:
            out.append(chars[i])
            i += 1
    return out


def page_lines(page, tol=3.0):
    """Agrupa as palavras da página em linhas (mesma altura, com tolerância `tol` pt).

    `use_text_flow=True` monta as palavras na ordem interna do PDF, sem misturar camadas.
    """
    # y_tolerance=4: em ago/2026 o sinal de menos está 3,1 pt acima dos dígitos e, com o padrão
    # (3 pt), "-19,393" virava "19,393". As linhas das tabelas ficam a 9 pt ou mais entre si.
    words = extract_words(drop_credit(page.chars), use_text_flow=True, y_tolerance=4)
    words = sorted(words, key=lambda w: ((w["top"] + w["bottom"]) / 2, w["x0"]))
    lines, cur = [], []
    for w in words:
        yc = (w["top"] + w["bottom"]) / 2
        if cur and abs(yc - cur[-1]["yc"]) > tol:
            lines.append(cur)
            cur = []
        w["yc"] = yc
        cur.append(w)
    if cur:
        lines.append(cur)
    return [sorted(ln, key=lambda w: w["x0"]) for ln in lines]


def date_cells(page, lines):
    """Células da coluna Data: devolve uma função y -> texto da data da célula (ou None)."""
    dates = [w for ln in lines for w in ln if DATE.match(w["text"])]
    if not dates:
        return lambda y: (None, "no_date_column")
    xc = (min(w["x0"] for w in dates) + max(w["x1"] for w in dates)) / 2
    rules = sorted({round(e["top"], 1) for e in page.edges
                    if e["orientation"] == "h" and e["x0"] <= xc <= e["x1"]})

    def lookup(y):
        top = max((h for h in rules if h <= y), default=None)
        bot = min((h for h in rules if h > y), default=None)
        if top is not None and bot is not None:
            inside = [d["text"] for d in dates if top <= d["yc"] < bot]
            if len(inside) == 1:
                return inside[0], "grid_cell"
            if len(inside) > 1:
                return None, "cell_with_several_dates"
        # sem grade utilizável: só aceita data escrita na mesma linha do evento
        same = [d["text"] for d in dates if abs(d["yc"] - y) <= 3]
        return (same[0], "same_line") if same else (None, "date_unresolved")
    return lookup


def update_section(t: str, current):
    """Seção da tabela (natural / artificial) a partir de títulos e cabeçalhos."""
    if re.match(r"^(quadro|sismos? (naturais|artificiais)|grafico|mapa)", t):
        if "artificia" in t or "detona" in t:
            return "artificial"
        if "natura" in t:
            return "natural"
    return current


def parse_grid(labels_line: str, counts_line: str):
    """Grades de contagem: 'Dia 1 Dia 2 ...' ou 'Janeiro Fevereiro ...' + '(0) (2) ...'."""
    counts = [int(c) for c in re.findall(r"\((\d+)\)", counts_line)]
    days = [int(d) for d in re.findall(r"\bdia (\d{1,2})\b", labels_line)]
    if days and len(days) == len(counts):
        return [("day", d, c) for d, c in zip(days, counts)]
    months = [m for m in re.findall(r"[a-z]+", labels_line) if m in MONTHS]
    if months and len(months) == len(counts) and len(months) == len(labels_line.split()):
        return [("month", MONTHS.index(m) + 1, c) for m, c in zip(months, counts)]
    return []


def choose_date_format(raw_dates, years):
    """Decide entre dia/mês/ano (DMY) e mês/dia/ano (MDY) para uma seção.

    Regra: um primeiro campo > 12 só pode ser dia (DMY); um segundo campo > 12 só pode
    ser dia (MDY). Se nenhum decidir, vale o formato com datas válidas, no ano do
    boletim e em ordem crescente (as tabelas são cronológicas).
    """
    parts = [tuple(int(x) for x in re.split("/+", d)) for d in raw_dates]
    if not parts:
        return None, "no_dates"
    if any(a > 12 for a, b, _ in parts) and not any(b > 12 for a, b, _ in parts):
        return "DMY", "first_field_gt_12"
    if any(b > 12 for a, b, _ in parts) and not any(a > 12 for a, b, _ in parts):
        return "MDY", "second_field_gt_12"

    def score(fmt):
        out = []
        for a, b, y in parts:
            d, m = (a, b) if fmt == "DMY" else (b, a)
            try:
                out.append(date(y, m, d))
            except ValueError:
                return -1
        in_year = sum(o.year in years for o in out)
        ordered = sum(x <= y for x, y in zip(out, out[1:]))
        return in_year + ordered

    s_dmy, s_mdy = score("DMY"), score("MDY")
    if s_dmy == s_mdy:
        return "DMY", "ambiguous_default_DMY"
    return ("DMY", "order_and_year") if s_dmy > s_mdy else ("MDY", "order_and_year")


def to_date(raw, fmt):
    try:
        a, b, y = (int(x) for x in re.split("/+", raw))
        d, m = (a, b) if fmt == "DMY" else (b, a)
        return date(y, m, d)
    except (ValueError, TypeError):
        return None


def extract_file(path: Path, label: str):
    """Eventos e grades de contagem de um boletim."""
    events, grids = [], []
    section = None
    with pdfplumber.open(path) as pdf:
        for pno, page in enumerate(pdf.pages, start=1):
            lines = page_lines(page)
            cell_of = date_cells(page, lines)
            prev_plain = ""
            for ln in lines:
                text = " ".join(w["text"] for w in ln)
                t = plain(text)
                section = update_section(t, section)
                if "(" in t and re.search(r"\(\d+\)", t):
                    grids += [(section, *g) for g in parse_grid(prev_plain, t)]
                prev_plain = t
                # linha de evento: tem um token de hora
                ti = next((i for i, w in enumerate(ln) if TIME.match(w["text"])), None)
                if ti is None:
                    continue
                date_raw, method = cell_of(ln[ti]["yc"])
                rest = " ".join(w["text"] for w in ln[ti + 1:])
                m = ROW.match(rest)
                issue = None
                if m is None and (m := ROW_NUMERIC_PLACE.match(rest)):
                    issue = "number_in_place_column"
                events.append({
                    "label": label, "source_file": path.name, "page": pno, "section": section,
                    "row_y": round(ln[ti]["yc"], 1), "date_raw": date_raw, "date_method": method,
                    "time_raw": ln[ti]["text"],
                    "lat_raw": m["lat"] if m else None, "lon_raw": m["lon"] if m else None,
                    "place_raw": m["place"] if m else None, "mag_raw": m["mag"] if m else None,
                    "row_parsed": bool(m), "source_issue": issue, "raw_line": text})
    return events, grids


def extract_bulletin(b):
    """Tarefa de um processo: extrai um boletim da lista."""
    return extract_file(RAW / b["url"].rsplit("/", 1)[1], b["label"])


def main() -> None:
    with open(ROOT / "config" / "nes_bulletins.yaml", encoding="utf-8") as f:
        bulletins = [b for b in yaml.safe_load(f)["bulletins"] if not b.get("duplicate_of")]

    all_events, log, mismatches = [], [], []
    # ~10 s por boletim (mapas vetoriais pesados): um processo por boletim, em 3/4 dos núcleos
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) * 3 // 4)) as pool:
        extracted = list(pool.map(extract_bulletin, bulletins))
    # período escrito no próprio PDF (passo 1): o arquivo "junho_2023" é o boletim de julho
    inv = pd.read_csv(RAW.parent / "nes_bulletins_inventory.csv").set_index("label")

    for b, (events, grids) in zip(bulletins, extracted):
        path = RAW / b["url"].rsplit("/", 1)[1]
        years = {int(y) for y in re.findall(r"20\d\d", b["label"])}
        ev = pd.DataFrame(events)
        for section in ["natural", "artificial"]:
            sub = ev[ev.section == section] if len(ev) else ev
            fmt, why = choose_date_format(sub.date_raw.dropna().tolist() if len(sub) else [], years)
            if len(sub):
                ev.loc[sub.index, "date_format"] = fmt
                ev.loc[sub.index, "event_date"] = [to_date(r, fmt) for r in sub.date_raw]
                sub = ev.loc[sub.index]
            # contagens publicadas no boletim x linhas extraídas
            exp = [g for g in grids if g[0] == section]
            unit = exp[0][1] if exp else None
            expected = {k: c for _, u, k, c in exp if u == unit}
            got = {}
            if len(sub) and unit:
                dts = pd.to_datetime(sub.event_date, errors="coerce")
                key = dts.dt.day if unit == "day" else dts.dt.month
                got = key.value_counts().to_dict()
            for k in sorted(set(expected) | set(got)):
                if expected.get(k, 0) != got.get(k, 0):
                    mismatches.append({"label": b["label"], "section": section, "unit": unit, "key": k,
                                       "published": expected.get(k, 0), "extracted": got.get(k, 0)})
            log.append({
                "label": b["label"], "period_in_pdf": inv.period_in_pdf[b["label"]],
                "source_file": path.name, "section": section,
                "rows_extracted": len(sub),
                "rows_unparsed": int((~sub.row_parsed).sum()) if len(sub) else 0,
                "dates_unresolved": int(sub.date_raw.isna().sum()) if len(sub) else 0,
                "date_format": fmt, "date_format_reason": why,
                "published_count_unit": unit,
                "published_total": sum(expected.values()) if expected else None,
                "count_check": (None if not expected else
                                "ok" if all(expected.get(k, 0) == got.get(k, 0)
                                            for k in set(expected) | set(got)) else "MISMATCH")})
        all_events.append(ev)

    cat = pd.concat(all_events, ignore_index=True)
    INTERIM.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    cat.to_csv(INTERIM / "catalogue_extracted.csv", index=False)
    lg = pd.DataFrame(log)
    lg.to_csv(TABLES / "extraction_log.csv", index=False)
    pd.DataFrame(mismatches).to_csv(TABLES / "extraction_count_mismatches.csv", index=False)

    print(f"eventos extraídos: {len(cat)} | sem seção: {cat.section.isna().sum()} | "
          f"linhas não interpretadas: {(~cat.row_parsed).sum()} | datas não resolvidas: {cat.date_raw.isna().sum()}")
    print(cat.groupby("section", dropna=False).size().to_string())
    # Minas Gerais fica toda a sul e a oeste: coordenada sem sinal, "S" ou "O" é suspeita
    coord = cat[["lat_raw", "lon_raw"]].stack()
    print(f"coordenadas sem sinal nem hemisfério: {coord.str.fullmatch(r'[0-9.,°]+').sum()} | "
          f"linhas com erro da fonte marcado: {cat.source_issue.notna().sum()}")
    print("\nverificação contra as contagens publicadas:")
    print(lg.count_check.value_counts(dropna=False).to_string())
    print(f"\n-> {INTERIM / 'catalogue_extracted.csv'}\n-> {TABLES / 'extraction_log.csv'}")


if __name__ == "__main__":
    main()
