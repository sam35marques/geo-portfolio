"""Versão em português dos mapas, gráficos, PDFs e mapas interativos.

Os scripts escrevem tudo em inglês. Para gerar a versão em português, basta definir a
variável de ambiente antes de rodar o mesmo script:

    GEOPORTFOLIO_LANG=pt python projects/.../08_figures.py

O que acontece nesse modo:
  1. cada texto desenhado pelo matplotlib é procurado em config/i18n/pt.yaml;
  2. os números vêm do próprio script (nunca do YAML) e trocam de formato: 25,827 -> 25.827;
  3. os arquivos saem com o sufixo _pt (hero_exposure_h3_pt.png), sem tocar nos em inglês;
  4. frases sem tradução ficam em inglês e são listadas no fim, para completar o YAML.

No YAML, a chave é a frase em inglês com cada número trocado por "#"; na tradução, #1, #2...
são o 1º, o 2º número da frase. Sem a variável, nada muda: o inglês é o padrão.
"""

from __future__ import annotations

import atexit
import os
import re
import textwrap
from pathlib import Path

LANG = os.environ.get("GEOPORTFOLIO_LANG", "en").lower()
if LANG not in ("en", "pt"):
    raise ValueError(f"GEOPORTFOLIO_LANG inválido: {LANG} (use en ou pt)")

# número isolado; não pega os colados a letras ou hífen (H3, r8, v3, GLO-30) nem a zona UTM (23S)
NUMBER = re.compile(r"(?<![A-Za-z\d\-])(?!\d+S\b)\d[\d,]*(?:\.\d+)?")
_catalogue: dict[str, str] | None = None
_done: set[str] = set()        # textos já traduzidos (não traduzir duas vezes)
_missing: dict[str, None] = {}


def _load() -> dict[str, str]:
    global _catalogue
    if _catalogue is None:
        import yaml

        from geoportfolio.io import repo_root

        f = repo_root() / "config" / "i18n" / f"{LANG}.yaml"
        raw = yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else {}
        raw = dict(raw or {})
        same = raw.pop("_same", [])            # nomes próprios: iguais nos dois idiomas
        _catalogue = {" ".join(k.split()): v for k, v in raw.items()} | {k: k for k in same}
    return _catalogue


def number(s: str) -> str:
    """Formato brasileiro: 25,827.5 -> 25.827,5."""
    return s.replace(",", "\0").replace(".", ",").replace("\0", ".")


def _lookup(text: str) -> str | None:
    nums = [n.rstrip(",") for n in NUMBER.findall(text)]
    it = iter(nums)
    key = " ".join(NUMBER.sub(lambda m: "#" + "," * (len(m[0]) - len(next(it))), text).split())
    out = _load().get(key)
    if out is None:
        return None
    return re.sub(r"#(\d+)", lambda m: number(nums[int(m[1]) - 1]), str(out).rstrip("\n"))


def tr(text):
    """Traduz um texto para o idioma ativo; em inglês, devolve o próprio texto."""
    if LANG == "en" or not isinstance(text, str) or not text.strip() or " ".join(text.split()) in _done:
        return text
    out = _lookup(text)
    if out is None and not re.search(r"[A-Za-z]{2}", text):       # só número e símbolos
        out = NUMBER.sub(lambda m: number(m[0]), text)
    if out is None and "\n" in text:                              # lista: uma frase por linha
        parts = [_lookup(p) for p in text.split("\n")]
        out = "\n".join(parts) if all(p is not None for p in parts) else None
    if out is None:
        _missing[" ".join(text.split())] = None
        return text
    if "\n" in text and "\n" not in out:       # texto já quebrado pelo script: mesma largura
        out = textwrap.fill(out, max(len(line) for line in text.split("\n")))
    _done.add(" ".join(out.split()))
    return out


def fill(text: str, width: int) -> str:
    """textwrap.fill depois de traduzir, para a quebra de linha valer para o idioma final."""
    return textwrap.fill(tr(text), width)


def localized(path):
    """Acrescenta _pt ao nome do arquivo quando o idioma é português."""
    path = Path(path)
    return path if LANG == "en" else path.with_name(f"{path.stem}_{LANG}{path.suffix}")


if LANG != "en":
    from matplotlib.text import Text

    _set_text = Text.set_text
    Text.set_text = lambda self, s: _set_text(self, tr(s))

    @atexit.register
    def _report() -> None:
        if _missing:
            print(f"\nSEM TRADUÇÃO ({len(_missing)}):")
            for m in _missing:
                print("  @@", m)
