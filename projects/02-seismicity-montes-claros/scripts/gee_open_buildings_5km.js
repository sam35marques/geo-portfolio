// P02 — exporta as edificações do Google Open Buildings v3 num raio de 5 km dos
// aglomerados de detonação. Rodar no Code Editor do Google Earth Engine:
// https://code.earthengine.google.com  (cole o script e clique em Run; depois
// clique em RUN na aba "Tasks").
//
// O arquivo vai para o seu Google Drive, pasta "geoportfolio". Baixe e salve em:
//   data/raw/buildings/open_buildings/open_buildings_v3_p02_blast_5km.csv
//
// Por que um novo export: o do Projeto 1 cobre só o perímetro urbano e deixa de fora
// parte do raio de 5 km. O arquivo do Projeto 1 não é alterado.
//
// Mesmas escolhas do Projeto 1 (confiança mínima 0.65; sem "longitude_latitude"),
// para as contagens serem comparáveis.

// [oeste, sul, leste, norte] em EPSG:4326: envoltória dos aglomerados + 5,5 km.
// Tem de ser igual a proximity.open_buildings_bbox_4326 em config/seismicity.yaml.
var bbox = ee.Geometry.Rectangle([-43.9482, -16.7361, -43.8364, -16.6241]);

var buildings = ee.FeatureCollection('GOOGLE/Research/open-buildings/v3/polygons')
  .filterBounds(bbox)
  .filter(ee.Filter.gte('confidence', 0.65))
  .select(['area_in_meters', 'confidence', 'full_plus_code']);

// Anote este número: ele confere se o CSV baixou completo
print('Edificações (confiança >= 0.65):', buildings.size());
Map.centerObject(bbox, 13);
Map.addLayer(bbox, {color: 'red'}, 'bbox', false);
Map.addLayer(buildings, {color: '0072B2'}, 'Open Buildings v3');

Export.table.toDrive({
  collection: buildings,
  description: 'open_buildings_v3_p02_blast_5km',
  folder: 'geoportfolio',
  fileNamePrefix: 'open_buildings_v3_p02_blast_5km',
  fileFormat: 'CSV'   // a geometria vem na coluna ".geo" (GeoJSON)
});
