# Seismicity in Montes Claros, Brazil, 2014–2026

**Quarry blasts make up 1,662 of the 1,706 seismic events published for Montes Claros, Minas Gerais. About 5,900 buildings stand within 2 km of the two blast clusters located in 2022.**

![Blast clusters, mining concessions and nearby buildings](outputs/maps/hero_blast_proximity.png)

[Project page](https://sam35marques.github.io/geo-portfolio/projects/seismicity-montes-claros.html) · [One-page summary (PDF)](outputs/one-pager.pdf)

## Problem

Montes Claros has natural earthquakes and active quarries at the edge of the city. Seismic stations record both. The seismology centre of the State University of Montes Claros (NES/Unimontes) publishes each event in PDF bulletins, but not as a data table. This study reads those bulletins into one table and asks three questions. How much of the recorded activity is blasting? When does it happen? How many buildings are close to it?

**This study uses public data.** The seismic events come from the bulletins on the [NES/Unimontes page](https://unimontes.br/projetos-e-servicos/nucleo-de-estudos-sismologicos-nes/), where anyone can download the PDF files. The mining and building data are also public. The event table built from the bulletins is not redistributed here.

This is a **proximity** study. It does not measure vibration or damage, and it does not estimate risk.

## Data

| Layer | Source | Resolution / scale | Date | Licence |
|---|---|---|---|---|
| Seismic events | [NES/Unimontes seismic bulletins](https://unimontes.br/projetos-e-servicos/nucleo-de-estudos-sismologicos-nes/), 63 PDF files | one row per event | 2014 to October 2026, no 2018 data | public bulletins; credit NES/Unimontes; **event table not redistributed** |
| Mining processes | ANM SIGMINE | legal polygons | accessed 2026-12-23 | Brazilian federal public data, cite source |
| Buildings | Google Open Buildings v3 | footprint polygons | v3 (2023) | CC BY 4.0 / ODbL |
| Urban perimeter (map only) | Planning Regions (Leite, 2006; Decree 3,393/2016) | 19 regions | 2016 | used with citation; **not redistributed** |

Full details (URLs, access dates, file names, citations): [`docs/DATA_SOURCES.md`](../../docs/DATA_SOURCES.md).

## Method

1. **Read the bulletins.** The tables are extracted with pdfplumber. Each event takes the date of the grid cell that contains it, because days with several events share one merged cell.
2. **Check against the source.** The bulletins also print the number of events per day or month. The extracted rows are compared with those counts.
3. **Build one catalogue.** Monthly and annual editions repeat events. Natural events are matched by time and epicentre, and blasts by identical time. Missing coordinates stay empty. Doubtful records are flagged, not deleted.
4. **Find blast clusters.** The 118 blasts with coordinates are grouped with DBSCAN (200 m, at least 5 events). The groups are then compared with ANM mining concessions.
5. **Count nearby buildings.** Building centroids are counted within 1, 2 and 5 km of the nearest cluster edge. Detection confidence is ≥ 0.75, as in Project 1.
6. **Describe the timing.** Events are counted by year, hour and weekday. Natural events are counted for Montes Claros only in the yearly series, because the bulletins changed their coverage in 2023.

"Natural" and "blast" are the classes published by NES. This study does not reclassify any event. All decisions, with the alternatives considered, are logged in [`docs/DECISIONS.md`](../../docs/DECISIONS.md).

## Results

**The catalogue.** The bulletins gave 2,590 rows. After merging 500 repeated records, 2,090 events remain: 1,662 blasts, all in Montes Claros, and 428 natural events across Minas Gerais, 44 of them in Montes Claros. Of 126 count checks against the source, 125 match. The other one is a date conflict inside the bulletin itself (May 2024). Files: [`catalogue_qa.csv`](outputs/tables/catalogue_qa.csv), [`extraction_log.csv`](outputs/tables/extraction_log.csv).

![Events per year in Montes Claros](outputs/figures/events_by_year.png)

**Blasts follow working hours.** 92.3% of blasts fall between 11:00 and 13:00 or between 15:00 and 18:00. These five hours would hold 20.8% of events spread evenly over the day. 94.7% of blasts happen from Monday to Friday, and only one on a Sunday. Natural events across Minas Gerais show a much weaker pattern (27.1% in the same hours).

![Hour and weekday of blasts and natural events](outputs/figures/blast_signature.png)

**Two clusters, both inside mining concessions.** Cluster A has 76 blasts and cluster B has 40; two blasts belong to neither. All 118 fall inside ANM mining concessions. See [`blast_clusters.csv`](outputs/tables/blast_clusters.csv) and [`blast_mining_check.csv`](outputs/tables/blast_mining_check.csv).

**Buildings near the clusters:**

| Distance from the nearest cluster edge | Buildings |
|---|---:|
| Up to 1 km | 650 |
| Up to 2 km | 5,885 |
| Up to 5 km | 37,920 |

Source: [`building_proximity.csv`](outputs/tables/building_proximity.csv) (confidence ≥ 0.75). Each row includes the one above it.

**Published blast magnitudes drop between 2017 and 2019.** The yearly median goes from 1.95–2.0 (2014–2016) to 1.7 (2017) and then stays at 1.3–1.4 (2019–2026). The bulletins do not explain the change. It may come from the magnitude scale, the stations or the blasts themselves, so it should not be read as smaller blasts.

![Published blast magnitudes by year](outputs/figures/blast_magnitude.png)

## Limitations & sensitivity

- **Blast locations cover eight months.** Only the bulletins of January to August 2022 give coordinates for blasts: 118 of 1,662 events. Using the clusters for other years assumes that the same quarries stayed active.
- **The mining check is not independent proof.** The bulletins do not say whether quarry positions were used to locate the blasts. A concession is also a legal area, often much larger than the pit.
- **Building counts depend on two choices.** With confidence ≥ 0.65, the counts rise to 1,011, 8,874 and 56,080 at 1, 2 and 5 km. Measured from the cluster centres instead of the edges, they fall to 217, 4,393 and 34,143.
- **Cluster settings.** The two groups stay almost the same for search distances of 150 to 250 m. At 300 m they merge into one. See [`blast_clusters_sensitivity.csv`](outputs/tables/blast_clusters_sensitivity.csv).
- **Buildings are not people.** Footprints are detected from satellite images. The count includes sheds and businesses and says nothing about construction quality.
- **The yearly series has gaps.** No 2018 data were found: the 2018 link on the NES page opens the 2019 file. The bulletins report stations that were off or partly off in 2014, 2015, 2016 and 2019, and 2026 ends in October. Fewer events in those years do not mean less activity.
- **Natural events are not comparable across the state.** The bulletins cover the north of Minas Gerais until 2022 and the whole state from 2023.
- **No Gutenberg–Richter fit.** Montes Claros has only 44 natural events, and state coverage changes within the series. A frequency–magnitude estimate would not be reliable.
- **Epicentres are approximate.** Many natural epicentres are published with two decimal places or fewer, about 1 km. The bulletins give no location error.
- **Known issues in the source.** Eight natural events of 2023 have an uncertain time base (local or UTC) and are left out of the hour analysis. One 2015 blast is printed with magnitude 5.5, probably a typing error; it is flagged and left out of the magnitude chart. The June 2023 link on the NES page opens the July bulletin, so June comes from the annual edition only.

## Reuse in another city

The parameters are in [`config/seismicity.yaml`](../../config/seismicity.yaml). Steps 1 to 3 are written for the layout of the NES bulletins and would need a new reader for another source. Steps 5 to 7 need an event table with date, time, type, coordinates, municipality and magnitude, a mining layer and a building export. The city name also appears in the scripts and figure titles, so a new city needs small code changes.

## Stack

Python 3.11 (conda-forge): pdfplumber, pandas, GeoPandas, Shapely 2, scikit-learn, matplotlib. Google Earth Engine (JavaScript) for the Open Buildings export. Shared functions are in [`src/geoportfolio/`](../../src/geoportfolio/).

## How to reproduce

From the repository root:

```bash
mamba env create -f environment.yml
conda activate geoportfolio

# Download the PDFs in a browser (the server refuses scripts) from
# https://unimontes.br/projetos-e-servicos/nucleo-de-estudos-sismologicos-nes/
# and save them to data/raw/seismic/nes_bulletins/
python projects/02-seismicity-montes-claros/scripts/01_check_bulletins.py      # file and edition check
python projects/02-seismicity-montes-claros/scripts/02_extract_bulletins.py    # PDF tables to rows (about 5 min)
python projects/02-seismicity-montes-claros/scripts/03_clean_catalogue.py      # one catalogue, with flags
python projects/02-seismicity-montes-claros/scripts/04_download_sigmine.py     # ANM mining processes
python projects/02-seismicity-montes-claros/scripts/05_blast_clusters.py       # DBSCAN and mining check
# gee_open_buildings_5km.js: run in the Earth Engine Code Editor, save the CSV to data/raw/buildings/open_buildings/
python projects/02-seismicity-montes-claros/scripts/06_building_proximity.py   # buildings at 1, 2 and 5 km
python projects/02-seismicity-montes-claros/scripts/07_time_patterns.py        # series and hour-weekday charts
python projects/02-seismicity-montes-claros/scripts/08_hero_map.py             # main map
python projects/02-seismicity-montes-claros/scripts/09_one_pager.py            # one-page PDF summary
python projects/02-seismicity-montes-claros/scripts/10_site_assets.py          # copy outputs to the Quarto site
```

Steps 6, 8 and 9 also read files from [Project 1](../01-hazard-exposure-montes-claros/): its building export (consistency check), the base maps and the Planning Regions, which are not distributed here. SIGMINE changes every day, so a new download can differ from the copy used here.

## Credits & citation

Author: Samuel Marques. Code under the MIT licence; text and figures under CC BY 4.0. The seismic data belong to NES/Unimontes: get them from the NES page and credit NES/Unimontes.

Data: Núcleo de Estudos Sismológicos da Unimontes (NES/Unimontes), *Boletim Sísmico*, monthly and annual special editions, 2014–2026, tables organised by M. F. F. Ferreira; Agência Nacional de Mineração (ANM), SIGMINE, accessed 2026-12-23; Google Open Buildings v3 (Sirko et al., 2021); Leite (2006) and Montes Claros Decree 3,393/2016 for the Planning Regions.

Related work: Ferreira, M. F. F.; Almeida, M. I. S.; Ferreira, E. J. (2020). [Identificação de áreas com risco sísmico em Montes Claros (MG) a partir de técnicas de geoprocessamento](https://revista.fct.unesp.br/index.php/geografiaematos/article/download/6966/pdf/29112). *Geografia em Atos*, 3(18), 157–180. That paper maps seismic risk inside the city; this study covers blasting and proximity, and does not repeat its analysis.

Suggested citation:

> Marques, S. (2026). *Seismicity in Montes Claros, Brazil, 2014–2026: quarry blasts, natural events and nearby buildings*. geo-portfolio. https://github.com/sam35marques/geo-portfolio
