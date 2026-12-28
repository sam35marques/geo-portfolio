"""P02 — passo 10: copia as saídas publicáveis para o site Quarto.

O GitHub Actions renderiza só a pasta site/, então as figuras e o one-pager
precisam estar dentro dela. Nenhum dado bruto é copiado.

Rodar da raiz do repositório (depois dos passos 3, 7, 8 e 9, em inglês e com
GEOPORTFOLIO_LANG=pt; ver src/geoportfolio/i18n.py):
    python projects/02-seismicity-montes-claros/scripts/10_site_assets.py
"""

import shutil
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DEST = PROJECT_DIR.parents[1] / "site" / "projects" / "seismicity-montes-claros"

FILES = [
    "outputs/maps/hero_blast_proximity.png",
    "outputs/figures/events_by_year.png",
    "outputs/figures/blast_signature.png",
    "outputs/figures/blast_magnitude.png",
    "outputs/one-pager.pdf",
]

if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    for rel in FILES:
        en = PROJECT_DIR / rel
        for src in (en, en.with_name(f"{en.stem}_pt{en.suffix}")):   # inglês e português
            shutil.copy2(src, DEST / src.name)
            print("copied:", src.name)
