"""P01 — passo 13: hidrografia nomeada (IBGE BC250) para contexto dos mapas.

Por quê: a drenagem da análise é derivada do MDE (passo 3) e não tem nomes.
Para o leitor se localizar, os mapas mostram o rio principal e as represas
com o nome oficial, tirados da Base Cartográfica Contínua 1:250.000 do IBGE
(BC250, versão 2023).

O que faz:
  1. lê, de dentro do zip original (data/raw intacto), as camadas
     hid_trecho_drenagem_l (trechos de drenagem) e hid_massa_dagua_a (massas d'água);
  2. recorta pelo município + `hydrography.clip_buffer_m`;
  3. guarda só os trechos COM nome (para rótulos e traçado) e todas as massas d'água;
  4. grava em data/interim/p01/<cidade>/hydro_bc250.gpkg (camadas rivers, waterbodies).

Esta camada é só cartográfica: NÃO entra em nenhum cálculo de exposição.
Escala 1:250.000 → traçado generalizado; não coincide trecho a trecho com a drenagem do GLO-30.

Rodar da raiz do repositório (só para cidades com `paths.bc250_zip` no YAML):
    python projects/01-hazard-exposure-montes-claros/scripts/13_named_hydrography.py --city janauba
"""

import argparse

import geopandas as gpd

from geoportfolio.io import has_layer, load_config


def main(city: str) -> None:
    cfg = load_config(city)
    if not has_layer(cfg, "bc250_zip"):
        print("sem paths.bc250_zip no YAML: nada a fazer")
        return
    hy = cfg["hydrography"]
    crs = cfg["crs"]["metric"]
    # /vsizip/ permite ao GDAL ler o GeoPackage sem descompactar o zip
    src = f"/vsizip/{cfg['paths']['bc250_zip'].as_posix()}/{hy['bc250_gpkg_in_zip']}"

    mun = gpd.read_file(cfg["paths"]["municipality"]).to_crs(crs)
    clip = mun.buffer(hy["clip_buffer_m"]).union_all()
    bbox = tuple(gpd.GeoSeries([clip], crs=crs).to_crs(4326).total_bounds)   # filtro rápido na leitura

    rivers = gpd.read_file(src, layer="hid_trecho_drenagem_l", bbox=bbox).to_crs(crs)
    rivers = rivers[rivers["nome"].notna()]
    rivers = gpd.clip(rivers, clip)
    # junta os trechos de mesmo nome numa só feição (facilita rotular uma vez)
    rivers = rivers.dissolve(by="nome", as_index=False)[["nome", "geometry"]]
    rivers["length_km"] = (rivers.length / 1000).round(1)

    water = gpd.read_file(src, layer="hid_massa_dagua_a", bbox=bbox).to_crs(crs)
    water = gpd.clip(water, clip)[["nome", "tipomassadagua", "geometry"]]
    water["area_km2"] = (water.area / 1e6).round(2)

    out = cfg["paths"]["interim_p01"] / "hydro_bc250.gpkg"
    out.parent.mkdir(parents=True, exist_ok=True)
    rivers.to_file(out, layer="rivers", driver="GPKG")
    water.to_file(out, layer="waterbodies", driver="GPKG")

    print(f"-> {out}")
    print(f"rios com nome: {len(rivers)}")
    print(rivers.sort_values("length_km", ascending=False).head(10)[["nome", "length_km"]].to_string(index=False))
    print(f"massas d'água: {len(water)}")
    print(water[["nome", "tipomassadagua", "area_km2"]].to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--city", default="janauba")
    main(parser.parse_args().city)
