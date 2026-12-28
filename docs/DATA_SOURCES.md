# Data sources

All data used in this repository are open and citable. Raw files live in `data/raw/` (not in Git). Each entry says how to get the file again.

**Entry format**

| Field | Content |
|---|---|
| ID | short name used in `config/*.yaml` |
| Layer / project | what it is and which project uses it |
| Provider and URL | |
| Version / file | exact file name, version, granule or tile ID |
| Access date | YYYY-MM-DD |
| License | |
| Citation | as requested by the provider |
| How to download | script or manual steps |
| Local path | under `data/raw/` |
| Notes | resolution, known errors, CRS |

---

## dem_alos_palsar — ALOS PALSAR RTC DEM (12.5 m)

| Field | Content |
|---|---|
| Layer / project | Digital elevation model · P01 (slope, HAND) |
| Provider and URL | Alaska Satellite Facility (ASF DAAC), https://search.asf.alaska.edu/ |
| Version / file | `moc_dem.tif` (mosaic/clip prepared by the author). **Original granule ID(s): to confirm with the author** |
| Access date | **to confirm** (local file dated 2025-04-07) |
| License | ASF DAAC data use terms; DEM derived from SRTM (public domain). Cite as below |
| Citation | ASF DAAC. (2014). ALOS PALSAR High Resolution Radiometric Terrain Corrected Product [Data set]. NASA Alaska Satellite Facility Distributed Active Archive Center. https://doi.org/10.5067/Z97HFCNKR6VA (DOI checked 2026-11-25: resolves to `ALOS_PSR_RTC_HIGH`, version 1, on NASA Earthdata). A JAXA/METI copyright line was not found on the current ASF/Earthdata pages, so none is added |
| How to download | ASF Vertex → ALOS PALSAR → RTC High-Res product (zip contains `*.dem.tif`) |
| Local path | `data/raw/dem/alos_palsar/moc_dem.tif` |
| Notes | GeoTIFF, UInt16, NoData 32767, LZW; 11120 × 14624 px at 12.5 m; CRS **WGS 84 / UTM 23S (EPSG:32723)**; extent ≈ 44.44–43.13°W, 15.61–17.26°S; elevation 462–1226 m (GDAL statistics). The 12.5 m DEM in RTC products is **resampled from a ~30 m source DEM** (Earthdata RTC project page, checked 2026-11-25: SRTM GL1, 1 arc-second, EGM96, converted to ellipsoid heights with ASF MapReady `geoid_adjust`; ASF warns it should not replace a regular DEM). Effective resolution is ~30 m. It is a surface model (includes buildings/trees). Inside the urban perimeter it is on average 11.1 m lower than GLO-30 with a small spread (SD 2.2 m; `dem_sensitivity_agreement.csv`), as expected from ellipsoidal heights (ASF RTC, confirmed on the Earthdata page) vs EGM2008 geoid heights (GLO-30); a near-constant offset does not affect slope or HAND. SHA256 `6E8131EE1DF8B1577502C6EDCF7D077848DE8A724B826460A76762C7E0E11DEB` |

## planning_regions — Planning Regions of Montes Claros (urban perimeter)

| Field | Content |
|---|---|
| Layer / project | Urban perimeter split into 19 Planning Regions · P01 AOI and reporting units |
| Provider and URL | Academic origin: LEITE, M. E. (2006), master's dissertation, Universidade Federal de Uberlândia (UFU). Adopted by Decreto Municipal 3393/2016 and Plano Diretor de Montes Claros, LC nº 53/2016, art. 40. File updated with Census 2010 attributes by S. Marques |
| Version / file | `Regioes_Planejamento_atualizados2.shp` (from `.rar` dated 2026-04-13) |
| Access date | 2026-11-24 (provided by the author) |
| License | No explicit licence. Used with citation; raw file **not redistributed** in this repository, only aggregates per region |
| Citation | LEITE, M. E. Geoprocessamento aplicado ao estudo do espaço urbano: o caso da cidade de Montes Claros/MG. Dissertação (Mestrado) — Universidade Federal de Uberlândia, Uberlândia, 2006; Montes Claros, Lei Complementar nº 53/2016, art. 40; Decreto nº 3393/2016 |
| How to download | Not publicly downloadable; available from the author / Unimontes research groups on request |
| Local path | `data/raw/boundaries/regioes_planejamento/` |
| Notes | EPSG:31983; 19 regions; union = 145.2 km² in 3 parts; neighbouring regions overlap by 0.027 km² (each building assigned to one region). Census 2010 fields ignored. Region name field: `Nome_Polo` (one spelling error in the source: "Distrito Induatrial") |

## ibge_census_2022 — Census tracts with population, Minas Gerais

| Field | Content |
|---|---|
| Layer / project | 2022 census tracts with aggregate attributes · P01 population (dasymetric step) |
| Provider and URL | IBGE, https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/malha_com_atributos/setores/gpkg/UF/MG/ |
| Version / file | `MG_setores_CD2022.gpkg` (server date 2024-11-13); data dictionary `dicionario_de_dados_agregados_por_setores_censitarios_20261113.xlsx` |
| Access date | 2026-11-24 |
| License | Public data from IBGE; free use with citation |
| Citation | IBGE. Censo Demográfico 2022: Agregados por setores censitários. Rio de Janeiro: IBGE |
| How to download | `projects/01-hazard-exposure-montes-claros/scripts/01_download_data.py` |
| Local path | `data/raw/population/ibge_census_2022/` |
| Notes | EPSG:4674; 51,392 tracts in MG, 885 in Montes Claros. `v0001` = total residents (dictionary). Municipality total = 414,240 |

## kontur_population — Kontur Population, Brazil (H3 r8)

| Field | Content |
|---|---|
| Layer / project | Population on 400 m H3 hexagons · P01 comparison with Census |
| Provider and URL | Kontur via HDX, https://data.humdata.org/dataset/kontur-population-brazil |
| Version / file | `kontur_population_BR_20231101.gpkg.gz` (release 2023-11-01) |
| Access date | 2026-11-24 |
| License | CC BY 4.0 |
| Citation | Kontur (2023). Kontur Population: Global Population Density for 400m H3 Hexagons. Brazil subset, release 2023-11-01 |
| How to download | `01_download_data.py` |
| Local path | `data/raw/population/kontur/` |

## sgb_susceptibility_2014 — SGB/CPRM susceptibility chart (mass movement and inundation)

| Field | Content |
|---|---|
| Layer / project | Official susceptibility zones · P01 agreement check for HAND and slope |
| Provider and URL | SGB/CPRM, RIGEO https://rigeo.sgb.gov.br/handle/doc/14942 |
| Version / file | `sig_montesclaros_mg_suscetibilidade_2014.zip` (GIS vectors, 294 MB); `CS-MontesClaros.pdf` (map with legend). Layers used: `Suscetibilidade/Inundacao_A`, `Movimento_de_Massa_A` (extracted to `suscetibilidade_2014/`) |
| Access date | 2026-11-24 |
| License | Public SGB product; free use with citation |
| Citation | CPRM – Serviço Geológico do Brasil. Carta de suscetibilidade a movimentos gravitacionais de massa e inundação: município de Montes Claros – MG. Rio de Janeiro, 2014. 1 mapa, escala 1:220.000 |
| How to download | `01_download_data.py` |
| Local path | `data/raw/hazard/sgb_cprm/` |
| Notes | EPSG:31983. Built from a 2.5 m airborne radar DTM (BRADAR), modelling validated by field work 2012–2014. Inundation classes by height above drainage: Alta ≤ 1.5 m, Média 1.5–3 m, Baixa > 3 m (legend). Municipal sheet 1:220,000 for the whole municipality (zoning described as "basic level"; technical note refers to 1:25,000 mapping). Same principle as HAND → used as agreement check, not independent validation |

## sgb_risk_2012 — SGB/CPRM high and very high risk sectors, Montes Claros

| Field | Content |
|---|---|
| Layer / project | Field-mapped risk sectors · P01 qualitative check |
| Provider and URL | SGB/CPRM, RIGEO https://rigeo.sgb.gov.br/handle/doc/19146 |
| Version / file | `sig_montesclaros_mg_risco_2012.zip` (vectors); `produtos_montesclaros_mg_risco.zip` (report and sheets) |
| Access date | 2026-11-24 |
| License | Public SGB product; free use with citation |
| Citation | MOREIRA, G.; MORAES, J. Ação emergencial para delimitação de áreas em alto e muito alto risco a enchentes e movimentos de massa: município de Montes Claros, MG. Salvador: CPRM, 2012 |
| How to download | `01_download_data.py` |
| Notes | Only **4 sectors** (all "Alto"), 0.605 km²: 3 landslide, 1 flood (Vila Itatiaia – Santa Rafaela). Two shapefiles: original (no CRS) and `_atualizado` (EPSG:4326) with the same 4 sectors; the `_atualizado` file is used. Too few for a quantitative validation |

## dem_glo30 — Copernicus DEM GLO-30

| Field | Content |
|---|---|
| Layer / project | Main DEM · P01 slope and HAND |
| Provider and URL | ESA / Copernicus, AWS Open Data: https://copernicus-dem-30m.s3.amazonaws.com |
| Version / file | Tiles `Copernicus_DSM_COG_10_{S17,S18}_00_{W044,W045}_00_DEM.tif` |
| Access date | 2026-11-24 |
| License | Copernicus DEM licence (free use with attribution) |
| Citation | © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved (notice required by the Copernicus Data Space Ecosystem COP-DEM page, checked 2026-11-25). DOI: https://doi.org/10.5270/ESA-c5d3d65 |
| How to download | `01_download_data.py` |
| Notes | EPSG:4326, 1 arc-second, float32, surface model (DSM); vertical datum EGM2008 (EPSG:3855); TanDEM-X acquisitions 2011–2015 (some gaps filled with older DEMs). Source: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM (checked 2026-11-25). Montes Claros tiles cover 45–43°W, 18–16°S |

## dem_fabdem — FABDEM V1-2 (bare-earth DEM)

| Field | Content |
|---|---|
| Layer / project | Alternative DEM · P01 DEM sensitivity only (`12_dem_sensitivity.py`) |
| Provider and URL | University of Bristol, https://data.bris.ac.uk/data/dataset/25wfy0f9ukoge2gs7a5mqpq2j7 ; mirrored in the GEE Community Catalog as `projects/sat-io/open-datasets/FABDEM` (https://gee-community-catalog.org/projects/fabdem/) |
| Version / file | V1-2 · `fabdem_v1-2_montes_claros.tif` (GEE export of the hydrological domain, 44.17–43.53°W, 17.04–16.39°S) |
| Access date | 2026-11-25 |
| License | **Non-commercial** (CC BY-NC-SA 4.0 per the GEE Community Catalog, checked 2026-11-25; the Bristol page did not load). Attribution must also credit Copernicus WorldDEM-30. The raster and anything derived from it are **not published**; only aggregate tables |
| Citation | Hawker, L., Uhe, P., Paulo, L., Sosa, J., Savage, J., Sampson, C., Neal, J. (2022). A 30 m global map of elevation with forests and buildings removed. *Environmental Research Letters* 17, 024016. https://doi.org/10.1088/1748-9326/ac4d4f |
| How to download | Run `projects/01-.../scripts/02b_fabdem_gee.js` in the GEE Code Editor, download from Google Drive |
| Local path | `data/raw/dem/fabdem/fabdem_v1-2_montes_claros.tif` |
| Notes | 1 arc-second (≈30 m), EPSG:4326, EGM2008 heights. Copernicus GLO-30 with trees and buildings removed by machine learning |

## atlas_streams — Urban streams of Montes Claros (Atlas Hidrográfico)

| Field | Content |
|---|---|
| Layer / project | Mapped streams with channel type (natural / canalized) · P01 reference for the derived drainage network; channel type in results |
| Provider and URL | LEITE, M. E.; MARQUES, S. C. S. (org.). Atlas hidrográfico de Montes Claros – MG. Editora Unimontes, 2026 (chapter from p. 106). PDF: https://www.editora.unimontes.br/wp-content/uploads/2026/11/Ebook-Atlas-Hidrografico.pdf |
| Version / file | `CORREGOS_URB_MOC.shp` (from `HIDROGRAFIA.rar`, provided by the author, co-organizer of the Atlas) |
| Access date | 2026-11-24 |
| License | Published research data; used with citation. Raw file **not redistributed** here |
| Citation | LEITE, M. E.; MARQUES, S. C. S. (org.). Atlas hidrográfico de Montes Claros – MG [e-book]. Montes Claros: Editora Unimontes, 2026. 172 p. ISBN 978-85-7739-852-2 |
| Local path | `data/raw/hydrography/atlas_hidrografico/hidrografia/` |
| Notes | EPSG:4326; 69 reaches, 225 km (87 km inside the urban perimeter). Attributes from IGAM's Otto-coded hydrography (version 2010-05-16); geometry rectified on 30 cm imagery inside the urban perimeter (Atlas). `TIPO_CURSO`: natural 57 reaches / 195.6 km, canalized 8 / 19.8 km, missing 4 / 9.6 km |

## atlas_basins — Urban micro-basins of Montes Claros (Atlas Hidrográfico)

| Field | Content |
|---|---|
| Layer / project | 16 urban micro-basins (expansion zone) · P01 reporting units for drainage |
| Provider and URL | Same Atlas as above |
| Version / file | `BACIAS_URBANAS_MOC_ZONA_EXP.shp` (from `BACIAS URBANAS ZONA DE EXPANSÃO.rar`) |
| Access date | 2026-11-24 |
| License | Published research data; used with citation. Raw file not redistributed |
| Local path | `data/raw/hydrography/atlas_hidrografico/bacias_urbanas/` |
| Notes | EPSG:31983; union 365.1 km², covers 94.2% of the urban perimeter. `area_km2` holds the **whole** basin area while polygons are clipped to the expansion zone (e.g. Vieira 211.7 vs 100.4 km²). Some geometries invalid → repaired with `make_valid` on read |

## open_buildings — Google Open Buildings v3 (polygons)

| Field | Content |
|---|---|
| Layer / project | Building footprints · P01 exposure and dasymetric population |
| Provider and URL | Google Research, Earth Engine asset `GOOGLE/Research/open-buildings/v3/polygons`; https://sites.research.google/open-buildings/ |
| Version / file | v3; export `open_buildings_v3_montes_claros.csv` from `02_open_buildings_gee.js` (bbox of the urban perimeter + 500 m; confidence ≥ 0.65; `longitude_latitude` removed) |
| Access date | 2026-11-24 — GEE console reported **227,649** buildings in the export |
| License | CC BY 4.0 and ODbL v1.0 (dual licence, user's choice) |
| Citation | W. Sirko et al. (2021). Continental-Scale Building Detection from High Resolution Satellite Imagery. arXiv:2107.12283 |
| Local path | `data/raw/buildings/open_buildings/open_buildings_v3_montes_claros.csv` |

## ibge_municipality — Municipal boundary, Montes Claros

| Field | Content |
|---|---|
| Layer / project | Administrative boundary · AOI (Phase 0), all projects |
| Provider and URL | IBGE, API de Malhas Territoriais v3: https://servicodados.ibge.gov.br/api/docs/malhas?versao=3 |
| Version / file | `municipio_3143302.geojson` (municipality code 3143302, quality "maxima"; current mesh served by the API) |
| Access date | 2026-11-23 (mesh year served by the API: to confirm in Project 1) |
| License | Public data from IBGE; free use with citation |
| Citation | IBGE — Instituto Brasileiro de Geografia e Estatística. Malha Municipal. Rio de Janeiro: IBGE |
| How to download | automatic: `geoportfolio.io.load_municipality()` (URL in `config/montes_claros.yaml`) |
| Local path | `data/raw/boundaries/ibge/municipio_3143302.geojson` |
| Notes | GeoJSON, SIRGAS 2000 geographic (EPSG:4674) |

## world_countries — Natural Earth admin-0 countries (1:50M)

| Field | Content |
|---|---|
| Layer / project | Country outlines · location board and map locators |
| Provider and URL | Natural Earth, https://www.naturalearthdata.com/ (file from https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_0_countries.zip) |
| Access date | 2026-11-25 |
| License | Public domain |
| Citation | Made with Natural Earth. Free vector and raster map data @ naturalearthdata.com |
| How to download | `01_download_data.py` |
| Local path | `data/raw/boundaries/natural_earth/ne_50m_admin_0_countries.zip` |

## brazil_states — IBGE state boundaries (minimum quality)

| Field | Content |
|---|---|
| Layer / project | Brazilian states · location board and map locators |
| Provider and URL | IBGE, API de Malhas Territoriais v3 (`/paises/BR?intrarregiao=UF&qualidade=minima`) |
| Access date | 2026-11-25 |
| License | Public data from IBGE; free use with citation |
| Citation | IBGE. Malha Territorial — Unidades da Federação. Rio de Janeiro: IBGE |
| How to download | `01_download_data.py` |
| Local path | `data/raw/boundaries/ibge/brasil_ufs.geojson` |
| Notes | EPSG:4326, 27 features, field `codarea` (Minas Gerais = 31) |

## Janaúba (P01 · Janaúba) — files for the second city

Same providers, licences and citations as the Montes Claros entries above; only the extent changes.

| ID | File (local path) | How to get it | Access date | Notes |
|---|---|---|---|---|
| ibge_municipality (Janaúba) | `data/raw/boundaries/ibge/municipio_3135100.geojson` | automatic, `load_municipality()` (URL in `config/janauba.yaml`) | 2026-11-25 | IBGE code 3135100; 2,181 km² |
| dem_glo30 (Janaúba) | `data/raw/dem/copernicus_glo30_janauba/Copernicus_DSM_COG_10_{S16,S17}_00_W044_00_DEM.tif` | `01_download_data.py --city janauba` | 2026-11-25 | sizes and SHA-256 in `data/raw/download_log_janauba.csv` |
| open_buildings (Janaúba) | `data/raw/buildings/open_buildings/open_buildings_v3_janauba.csv` | `projects/01b-hazard-exposure-janauba/scripts/gee_exports_janauba.js` | 2026-11-25 | bbox −43.3485, −15.8786, −43.2570, −15.7671 (urban area + 500 m); confidence ≥ 0.65; GEE console reported **49,811** buildings |
| open_buildings (P02, 5 km zone) | `data/raw/buildings/open_buildings/open_buildings_v3_p02_blast_5km.csv` | `projects/02-seismicity-montes-claros/scripts/gee_open_buildings_5km.js` | 2026-12-28 | bbox −43.9482, −16.7361, −43.8364, −16.6241 (blast clusters + 5.5 km); confidence ≥ 0.65; 96,900 buildings in the file; same count as the Project 1 export in the common area |
| dem_fabdem (Janaúba) | `data/raw/dem/fabdem/janauba/fabdem_v1-2_janauba.tif` | same GEE script | 2026-11-25 | region −43.60, −16.12, −43.01, −15.53; non-commercial licence, not published |
| ibge_census_2022, kontur_population | same files as Montes Claros | — | — | the urban area is built from the census tracts (`aoi.source: census_urban_tracts`) |

No SGB/CPRM susceptibility chart or risk-sector map was found for Janaúba (RIGEO search, 2026-11-25).

## ibge_bc250 — IBGE Continuous Cartographic Base 1:250,000 (BC250), version 2023

| Field | Content |
|---|---|
| ID | `bc250_zip` (path), `hydrography` (block in `config/janauba.yaml`) |
| Layer / project | named rivers (`hid_trecho_drenagem_l`) and water bodies (`hid_massa_dagua_a`); P01 · Janaúba, **map context only** (Gorutuba River, Bico da Pedra reservoir) |
| Provider and URL | IBGE — https://www.ibge.gov.br/geociencias/cartas-e-mapas/bases-cartograficas-continuas/15759-brasil.html ; file: https://geoftp.ibge.gov.br/cartas_e_mapas/bases_cartograficas_continuas/bc250/versao2023/geopackage/bc250_2023_11_23.zip |
| Version / file | `bc250_2023_11_23.zip` (873,513,723 bytes) holding `bc250_2023_11_23.gpkg` (whole Brazil) |
| Access date | 2026-12-03 |
| License | IBGE open data: free use and redistribution with source citation |
| Citation | IBGE. Base Cartográfica Contínua do Brasil, escala 1:250.000 – BC250: versão 2023. Rio de Janeiro: IBGE, 2023. |
| How to download | direct download of the zip (URL above); read without unzipping by `13_named_hydrography.py` (`/vsizip/`) |
| Local path | `data/raw/hydrography/ibge_bc250/bc250_2023_11_23.zip` |
| Notes | 1:250,000 scale: positions are generalised, so the BC250 Gorutuba does not match the GLO-30 streams line by line. Not used in any calculation. BC250 spells the reservoir "Represa Bico de Pedra"; maps use the local name "Bico da Pedra". |

## nes_bulletins — NES/Unimontes seismic bulletins (PDF), 2014 to October 2026

| Field | Content |
|---|---|
| ID | `config/nes_bulletins.yaml` (64 links, 63 unique files) |
| Layer / project | natural earthquakes (Norte de Minas, later all of Minas Gerais) and artificial events (quarry blasts) in Montes Claros; P02 |
| Provider and URL | Núcleo de Estudos Sismológicos da Universidade Estadual de Montes Claros (NES/Unimontes) — https://unimontes.br/projetos-e-servicos/nucleo-de-estudos-sismologicos-nes/ |
| Version / file | annual special editions 2014–2024, except 2018: the site's 2018 and 2019 links open the same file, which only covers 2019 and monthly bulletins from January 2022 to October 2026. September–December 2022 appear only in the 2022 special edition. The site's June 2023 link serves the July 2023 bulletin, so June 2023 comes from the 2023 special edition (DECISIONS 2026-12-03). |
| Access date | 2026-12-03 |
| License | public bulletins, free to download from the NES page; credit NES/Unimontes. The event table built from them is not redistributed |
| Citation | Núcleo de Estudos Sismológicos da Unimontes (NES/Unimontes). Boletim Sísmico (monthly and annual special editions), 2014–2026. Montes Claros: Unimontes. Tables organised by M. F. F. Ferreira. |
| How to download | manually in a browser (the server returns HTTP 403 to scripts), keeping the file name from the URL; `01_check_bulletins.py` writes a link page and checks the files (size, SHA-256, edition header) |
| Local path | `data/raw/seismic/nes_bulletins/` and `data/raw/seismic/nes_bulletins_inventory.csv` |
| Notes | The bulletins use data from OBSIS/UnB, IAG/USP and the NES stations. The 2014 edition writes dates as month/day/year. Artificial events have coordinates only in the monthly bulletins of January–August 2022. Some monthly bulletins of 2023 print natural-event times 3 h ahead of the annual edition (probably UTC). The 2019 edition reports months with stations partly or fully off, and other editions carry similar notes. |

## anm_sigmine — ANM SIGMINE, active mining processes

| Field | Content |
|---|---|
| ID | `mining` block in `config/seismicity.yaml` |
| Layer / project | mining process polygons that touch the bounding box of Montes Claros; P02, check of the blast clusters |
| Provider and URL | Agência Nacional de Mineração (ANM) — https://geo.anm.gov.br/arcgis/rest/services/SIGMINE/dados_anm/MapServer/0 |
| Version / file | `sigmine_montes_claros_2026-12-23.geojson` (SIGMINE is updated daily) |
| Access date | 2026-12-23 |
| License | public data of the Brazilian federal government; cite ANM/SIGMINE and the access date |
| Citation | Agência Nacional de Mineração (ANM). SIGMINE – Sistema de Informações Geográficas da Mineração: processos minerários ativos. Brasília: ANM. Accessed 2026-12-23. |
| How to download | `04_download_sigmine.py` (REST query; the state zip at app.anm.gov.br did not respond on this date) |
| Local path | `data/raw/mining/anm_sigmine/` |
| Notes | A polygon is a legal right, not the pit: concessions overlap and can be much larger than the quarry. The raw file has the holder's name; outputs leave it out. |

## Derived layers (not raw)

- `data/processed/p02/blast_clusters.gpkg` — located blasts of 2022 (`points`), cluster hulls (`clusters`) and SIGMINE polygons without holder names (`mining`), written by `05_blast_clusters.py`.

- `data/interim/p02/catalogue_extracted.csv` — one row per event row read from the NES bulletins, with the PDF text kept as is (`*_raw`), written by `02_extract_bulletins.py`. QA per bulletin is in `projects/02-seismicity-montes-claros/outputs/tables/extraction_log.csv`.

- `data/interim/p01/janauba/hydro_bc250.gpkg` — BC250 named drainage (layer `rivers`, dissolved by name) and water bodies (layer `waterbodies`), clipped to the Janaúba municipality + 5 km, written by `13_named_hydrography.py`. Map context only.

- `data/interim/p01/janauba/streams_derived_urban.gpkg` — stream network derived from GLO-30 (contributing area ≥ 2 km²), clipped to the Janaúba urban area, written by `08_figures.py` for the map background.

- `data/interim/p01/atlas_streams_urban.gpkg` — Atlas streams clipped to the urban perimeter (fields `NORIOCOMP`, `TIPO_CURSO`), written by `08_figures.py`. Same citation and redistribution limits as `atlas_streams`.
