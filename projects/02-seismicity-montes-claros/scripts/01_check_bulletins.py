"""P02 — passo 1: conferir os boletins sismológicos do NES/Unimontes baixados à mão.

O servidor da Unimontes recusa downloads automáticos (HTTP 403), então os PDFs
são baixados pelo navegador. Este script:
  1. lê a lista de boletins em config/nes_bulletins.yaml;
  2. escreve uma página com os links (data/interim/p02/nes_download_links.html)
     para facilitar o download manual;
  3. confere quais arquivos já estão em data/raw/seismic/nes_bulletins/
     (mesmo nome do arquivo da URL), com tamanho e SHA-256;
  4. lê o cabeçalho da 1ª página de cada PDF ("Edição Nº 07 ... Julho de 2023" ou
     "Edição especial Ano 2023") e confere se bate com o rótulo da página do NES.
     Foi assim que se achou que o link "Junho/2023" entrega o boletim de julho;
  5. grava o inventário em data/raw/seismic/nes_bulletins_inventory.csv
     (registro da cópia local; o PDF original não é alterado).

Entradas com `duplicate_of` no YAML são links que a fonte publica em dobro: não
precisam ser baixadas e não contam como faltantes.

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/01_check_bulletins.py
"""

import hashlib
import re
import unicodedata
from pathlib import Path

import pandas as pd
import pdfplumber
import yaml

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "seismic" / "nes_bulletins"

MONTHS = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho",
          "agosto", "setembro", "outubro", "novembro", "dezembro"]


def sha256(path: Path) -> str:
    """Impressão digital do arquivo: muda se um único byte mudar."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def plain(text: str) -> str:
    """Minúsculas e sem acentos ("Março" -> "marco"); caracteres ilegíveis viram espaço."""
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return t.lower()


def period_from_label(label: str) -> str:
    """Período esperado a partir do rótulo do site: '2023-07' (mensal) ou 'especial 2023'."""
    t = plain(label)
    years = re.findall(r"20\d\d", t)
    for i, m in enumerate(MONTHS):
        if m in t:
            return f"{years[0]}-{i + 1:02d}"
    # anuais: "Boletim 2015", "Especial/2022", "Período 2018-2019" (vale o último ano)
    return f"especial {years[-1]}"


def period_from_pdf(path: Path) -> str:
    """Período declarado no cabeçalho da 1ª página do PDF."""
    with pdfplumber.open(path) as pdf:
        t = plain(" ".join((pdf.pages[0].extract_text() or "").split()))
    m = re.search(r"edi\w*o especial ano (20\d\d)", t)
    if m:
        return f"especial {m.group(1)}"
    m = re.search(r"(" + "|".join(MONTHS) + r") de (20\d\d)", t)
    if m:
        return f"{m.group(2)}-{MONTHS.index(m.group(1)) + 1:02d}"
    return "não identificado"


def main() -> None:
    with open(ROOT / "config" / "nes_bulletins.yaml", encoding="utf-8") as f:
        bulletins = yaml.safe_load(f)["bulletins"]

    # página de links para o download manual
    page = ROOT / "data" / "interim" / "p02" / "nes_download_links.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    rows = "".join(f'<li><a href="{b["url"]}" target="_blank">{b["label"]}</a> '
                   f'<code>{b["url"].rsplit("/", 1)[1]}</code></li>' for b in bulletins)
    page.write_text(
        '<!doctype html><meta charset="utf-8"><title>NES bulletins</title>'
        '<body style="font:14px sans-serif;max-width:900px;margin:20px auto">'
        f"<h2>NES/Unimontes bulletins ({len(bulletins)})</h2>"
        "<p>Salve cada PDF em <code>data/raw/seismic/nes_bulletins/</code> com o nome mostrado.</p>"
        f"<ol>{rows}</ol>", encoding="utf-8")

    # inventário do que já está no disco
    RAW.mkdir(parents=True, exist_ok=True)
    recs = []
    for b in bulletins:
        name = b["url"].rsplit("/", 1)[1]
        p = RAW / name
        ok = p.exists()
        expected = period_from_label(b["label"])
        found = period_from_pdf(p) if ok else None
        recs.append({"label": b["label"], "file": name, "url": b["url"],
                     "duplicate_of": b.get("duplicate_of"), "present": ok,
                     "bytes": p.stat().st_size if ok else None,
                     "sha256": sha256(p) if ok else None,
                     "period_expected": expected, "period_in_pdf": found,
                     "period_match": (found == expected) if ok else None})
    inv = pd.DataFrame(recs)
    inv.to_csv(RAW.parent / "nes_bulletins_inventory.csv", index=False)

    needed = inv[inv.duplicate_of.isna()]
    print(f"página de links: {page}")
    print(f"presentes: {needed.present.sum()} de {len(needed)} necessários "
          f"(+{inv.duplicate_of.notna().sum()} link(s) duplicado(s) na fonte) | "
          f"{inv.bytes.sum() / 1e6:.1f} MB")
    for _, r in needed[~needed.present].iterrows():
        print(f"  FALTA: {r.label:24s} {r.file}")
    for _, r in inv[inv.period_match == False].iterrows():  # noqa: E712 (None = ausente)
        print(f"  CONTEÚDO DIFERENTE DO RÓTULO: {r.label:24s} esperado {r.period_expected}, "
              f"PDF diz {r.period_in_pdf}")
    extra = sorted({f.name for f in RAW.glob("*.pdf")} - set(inv.file))
    for e in extra:
        print(f"  PDF a mais (nome diferente da URL?): {e}")


if __name__ == "__main__":
    main()
