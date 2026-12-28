"""P02 — passo 4: baixar os processos minerários da ANM (SIGMINE) em Montes Claros.

Usa o serviço REST oficial da ANM e pede só os polígonos que tocam o retângulo do
município (o arquivo de Minas inteiro não é necessário). O SIGMINE muda todo dia,
por isso o arquivo leva a data do acesso no nome e nunca é sobrescrito.

Saída: data/raw/mining/anm_sigmine/sigmine_montes_claros_<AAAA-MM-DD>.geojson

Rodar da raiz do repositório:
    python projects/02-seismicity-montes-claros/scripts/04_download_sigmine.py
"""

import json
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import geopandas as gpd
import yaml

ROOT = Path(__file__).resolve().parents[3]


def main() -> None:
    with open(ROOT / "config" / "seismicity.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)["mining"]
    out = ROOT / cfg["raw_dir"] / f"sigmine_montes_claros_{date.today()}.geojson"
    if out.exists():
        print(f"já existe, nada a fazer: {out}")
        return
    bounds = gpd.read_file(ROOT / cfg["municipality"]).to_crs(4674).total_bounds
    params = {"where": "1=1", "geometry": ",".join(f"{v:.5f}" for v in bounds),
              "geometryType": "esriGeometryEnvelope", "inSR": 4674, "outSR": 4674,
              "spatialRel": "esriSpatialRelIntersects",
              "outFields": "PROCESSO,NUMERO,ANO,FASE,NOME,SUBS,USO,AREA_HA,UF,ULT_EVENTO", "f": "geojson"}
    with urllib.request.urlopen(f"{cfg['service']}/query?{urllib.parse.urlencode(params)}", timeout=90) as r:
        body = r.read()
    data = json.loads(body)
    # o serviço corta em 2000 registros sem dar erro: melhor parar do que ficar incompleto
    if "features" not in data or data.get("exceededTransferLimit") or len(data["features"]) >= 2000:
        raise RuntimeError(f"resposta incompleta ou com erro: {body[:300]!r}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(body)
    print(f"-> {out} | {len(data['features'])} polígonos | {len(body) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
