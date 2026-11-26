// ============================================================================
// ALMANAQUE DO FOGO DO PARÁ — recorrência do fogo e o que queima, por região
// Fonte: MapBiomas Fogo Coleção 5.1 (Landsat 30 m, 1985–2025) e
//        MapBiomas Cobertura e Uso da Terra Coleção 11.
// Recorte: 144 municípios do Pará nas 12 Regiões de Integração
//          (Decreto 1.066/2008, Anexo Único na redação do Decreto 2.146/2022).
// Autora: Priscila Motta Gadelha Silva. Código público do trabalho.
//
// COMO USAR
// 1. Cole este script em https://code.earthengine.google.com e clique em Run.
// 2. No Console deve aparecer "Municípios do Pará encontrados: 144".
// 3. Na aba Tasks (à direita) aparecem 3 tarefas. Clique em RUN em cada uma.
//    Os CSVs vão para a pasta "almanaque_fogo" do seu Google Drive.
// ============================================================================

// ----------------------------------------------------------------------------
// PARÂMETROS
// ----------------------------------------------------------------------------
// Limites municipais. Padrão: asset público de municípios do MapBiomas.
// Se o Console acusar erro aqui, suba a malha municipal do IBGE do Pará
// (PA_Municipios_2022.shp) em Assets > NEW > Shape files e troque as duas
// linhas abaixo pelo caminho do seu asset e pelo campo 'CD_MUN'.
var MUNICIPIOS_ASSET = 'users/SEU_USUARIO/PA_Municipios_2022'; // suba a malha IBGE do Pará como asset (o asset do MapBiomas não está público)
var CAMPO_CODIGO = 'CD_MUN';

var PASTA_DRIVE = 'almanaque_fogo';
var ANO_INICIAL = 1985;
var ANO_FINAL = 2025;

// ----------------------------------------------------------------------------
// MUNICÍPIOS POR REGIÃO DE INTEGRAÇÃO (código IBGE)
// ----------------------------------------------------------------------------
var REGIOES = {
  'Araguaia': [1501253, 1502707, 1502764, 1503044, 1505437, 1505551, 1506138, 1506161, 1506583, 1506708, 1507755, 1507300, 1508084, 1508407, 1500347],
  'Baixo Amazonas': [1500404, 1500503, 1501451, 1502855, 1503002, 1503903, 1504752, 1504802, 1505304, 1506005, 1506807, 1507979, 1505106],
  'Carajás': [1501576, 1501758, 1502152, 1502772, 1502954, 1504208, 1505494, 1505536, 1505635, 1507151, 1507458, 1507508],
  'Guajará': [1500800, 1501402, 1501501, 1504422, 1506351],
  'Guamá': [1502400, 1502608, 1502905, 1503200, 1503408, 1504109, 1504307, 1504406, 1506500, 1506609, 1507003, 1507102, 1507201, 1507409, 1507466, 1507607, 1507961, 1508209],
  'Lago de Tucuruí': [1501782, 1503093, 1503705, 1503804, 1504976, 1505064, 1508100],
  'Marajó': [1500305, 1500701, 1501105, 1501808, 1502004, 1502509, 1502806, 1503101, 1504505, 1504901, 1505205, 1505700, 1505809, 1506302, 1506401, 1507904, 1507706],
  'Rio Caeté': [1500909, 1501600, 1501709, 1501956, 1502202, 1505007, 1505601, 1506104, 1506112, 1506203, 1506559, 1506906, 1507474, 1508035, 1508308],
  'Rio Capim': [1500131, 1500958, 1501907, 1502301, 1502756, 1502939, 1503077, 1503457, 1503507, 1504059, 1504950, 1505403, 1505502, 1506187, 1508001, 1508126],
  'Tapajós': [1501006, 1503606, 1503754, 1505031, 1506195, 1508050],
  'Tocantins': [1500107, 1500206, 1501204, 1501303, 1502103, 1503309, 1504000, 1504604, 1504703, 1507953],
  'Xingu': [1500602, 1500859, 1501725, 1504455, 1505486, 1505650, 1505908, 1507805, 1508159, 1508357]
};

var codigoParaRegiao = {};
Object.keys(REGIOES).forEach(function (r) {
  REGIOES[r].forEach(function (c) { codigoParaRegiao[String(c)] = r; });
});
var dicRegiao = ee.Dictionary(codigoParaRegiao);
var codigos = ee.List(Object.keys(codigoParaRegiao));

var municipios = ee.FeatureCollection(MUNICIPIOS_ASSET)
  .map(function (f) {
    var cod = ee.String(ee.Number.parse(ee.String(f.get(CAMPO_CODIGO))).format('%d'));
    return ee.Feature(f.geometry(), {cod_ibge: cod});
  })
  .filter(ee.Filter.inList('cod_ibge', codigos))
  .map(function (f) {
    return f.set('regiao', dicRegiao.get(f.get('cod_ibge')));
  });

print('Municípios do Pará encontrados (deve ser 144):', municipios.size());

// Regiões: união dos municípios
var regioes = ee.FeatureCollection(Object.keys(REGIOES).map(function (r) {
  var geom = municipios.filter(ee.Filter.eq('regiao', r)).geometry().dissolve(100);
  return ee.Feature(geom, {regiao: r});
}));

// ----------------------------------------------------------------------------
// DADOS MAPBIOMAS
// ----------------------------------------------------------------------------
var freq = ee.Image('projects/mapbiomas-public/assets/brazil/fire/collection5_1/' +
  'mapbiomas_fire_collection51_fire_frequency_v1')
  .select('fire_frequency_' + ANO_INICIAL + '_' + ANO_FINAL).selfMask();

var anual = ee.Image('projects/mapbiomas-public/assets/brazil/fire/collection5_1/' +
  'mapbiomas_fire_collection51_annual_burned_v1');

var cobertura = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/' +
  'mapbiomas_brazil_collection11_coverage_v3');

var areaHa = ee.Image.pixelArea().divide(10000);

function agrupar(imagemArea, imagemClasse, geom) {
  return imagemArea.addBands(imagemClasse).reduceRegion({
    reducer: ee.Reducer.sum().group({groupField: 1, groupName: 'classe'}),
    geometry: geom,
    scale: 30,
    maxPixels: 1e13,
    tileScale: 4
  }).get('groups');
}

// ----------------------------------------------------------------------------
// 1) RECORRÊNCIA: área (ha) por número de anos queimados, por município
// ----------------------------------------------------------------------------
var linhasFreq = municipios.map(function (m) {
  var grupos = ee.List(agrupar(areaHa.updateMask(freq.mask()), freq.rename('f'), m.geometry()));
  return ee.FeatureCollection(grupos.map(function (g) {
    g = ee.Dictionary(g);
    return ee.Feature(null, {
      cod_ibge: m.get('cod_ibge'),
      regiao: m.get('regiao'),
      vezes_queimado: g.get('classe'),
      area_ha: g.get('sum')
    });
  }));
}).flatten();

// Área total de cada município (para calcular % do território)
var areaMun = municipios.map(function (m) {
  return ee.Feature(null, {
    cod_ibge: m.get('cod_ibge'),
    regiao: m.get('regiao'),
    area_total_ha: m.geometry().area(100).divide(10000)
  });
});

// ----------------------------------------------------------------------------
// 2) O QUE QUEIMA: área queimada (ha) por classe de cobertura, por região e ano
//    (fogo do ano X cruzado com a cobertura do mesmo ano X)
// ----------------------------------------------------------------------------
var anos = ee.List.sequence(ANO_INICIAL, ANO_FINAL);
var linhasCob = regioes.map(function (r) {
  return ee.FeatureCollection(anos.map(function (a) {
    a = ee.Number(a).int();
    var anoTxt = a.format('%d');
    var fogo = anual.select(ee.String('burned_area_').cat(anoTxt)).selfMask();
    var cls = cobertura.select(ee.String('classification_').cat(anoTxt)).rename('c');
    var grupos = ee.List(agrupar(areaHa.updateMask(fogo), cls, r.geometry()));
    return ee.FeatureCollection(grupos.map(function (g) {
      g = ee.Dictionary(g);
      return ee.Feature(null, {
        regiao: r.get('regiao'),
        ano: a,
        classe_cobertura: g.get('classe'),
        area_queimada_ha: g.get('sum')
      });
    }));
  })).flatten();
}).flatten();

// ----------------------------------------------------------------------------
// EXPORTAÇÕES (aba Tasks > RUN)
// ----------------------------------------------------------------------------
Export.table.toDrive({
  collection: linhasFreq,
  description: 'almanaque_recorrencia_fogo_municipios_1985_2025',
  folder: PASTA_DRIVE,
  fileFormat: 'CSV',
  selectors: ['cod_ibge', 'regiao', 'vezes_queimado', 'area_ha']
});

Export.table.toDrive({
  collection: areaMun,
  description: 'almanaque_area_municipios',
  folder: PASTA_DRIVE,
  fileFormat: 'CSV',
  selectors: ['cod_ibge', 'regiao', 'area_total_ha']
});

Export.table.toDrive({
  collection: linhasCob,
  description: 'almanaque_queimada_por_cobertura_regioes_1985_2025',
  folder: PASTA_DRIVE,
  fileFormat: 'CSV',
  selectors: ['regiao', 'ano', 'classe_cobertura', 'area_queimada_ha']
});

// Mapa de conferência
Map.centerObject(municipios, 6);
Map.addLayer(freq.clip(municipios.geometry()),
  {min: 1, max: 20, palette: ['#faf3cd', '#daa118', '#8a2c02', '#1c0404']},
  'Quantas vezes queimou (1985–2025)');
Map.addLayer(ee.Image().paint(regioes, 0, 1), {palette: ['#000000']}, 'Regiões de Integração');
