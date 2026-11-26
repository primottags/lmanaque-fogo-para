# Almanaque do Fogo do Pará: recorrência do fogo (1985–2025) e o que queima, por região.
# Versão Python (Colab) do script gee_recorrencia_cobertura_regioes.js.
# Fontes: MapBiomas Fogo Col. 5.1 e MapBiomas Cobertura e Uso Col. 11.
# Autora: Priscila Motta Gadelha Silva. Código público do trabalho.
# Uso no Colab: rodar a célula; autoriza a conta; as 3 tarefas vão para a pasta
# "almanaque_fogo" do Google Drive.
import ee
PROJETO = 'prisma-dados-495316'
try:
    ee.Initialize(project=PROJETO)
except Exception:
    ee.Authenticate(); ee.Initialize(project=PROJETO)

# Limites municipais: malha oficial do IBGE (API de malhas v3), Pará inteiro com divisão por município.
IBGE_MALHA = ('https://servicodados.ibge.gov.br/api/v3/malhas/estados/15'
              '?intrarregiao=municipio&qualidade=intermediaria&formato=application/vnd.geo%2Bjson')
PASTA_DRIVE = 'almanaque_fogo'
ANO_INICIAL, ANO_FINAL = 1985, 2025

REGIOES = {
 "Araguaia": [
  "1501253",
  "1502707",
  "1502764",
  "1503044",
  "1505437",
  "1505551",
  "1506138",
  "1506161",
  "1506583",
  "1506708",
  "1507755",
  "1507300",
  "1508084",
  "1508407",
  "1500347"
 ],
 "Baixo Amazonas": [
  "1500404",
  "1500503",
  "1501451",
  "1502855",
  "1503002",
  "1503903",
  "1504752",
  "1504802",
  "1505304",
  "1506005",
  "1506807",
  "1507979",
  "1505106"
 ],
 "Carajás": [
  "1501576",
  "1501758",
  "1502152",
  "1502772",
  "1502954",
  "1504208",
  "1505494",
  "1505536",
  "1505635",
  "1507151",
  "1507458",
  "1507508"
 ],
 "Guajará": [
  "1500800",
  "1501402",
  "1501501",
  "1504422",
  "1506351"
 ],
 "Guamá": [
  "1502400",
  "1502608",
  "1502905",
  "1503200",
  "1503408",
  "1504109",
  "1504307",
  "1504406",
  "1506500",
  "1506609",
  "1507003",
  "1507102",
  "1507201",
  "1507409",
  "1507466",
  "1507607",
  "1507961",
  "1508209"
 ],
 "Lago de Tucuruí": [
  "1501782",
  "1503093",
  "1503705",
  "1503804",
  "1504976",
  "1505064",
  "1508100"
 ],
 "Marajó": [
  "1500305",
  "1500701",
  "1501105",
  "1501808",
  "1502004",
  "1502509",
  "1502806",
  "1503101",
  "1504505",
  "1504901",
  "1505205",
  "1505700",
  "1505809",
  "1506302",
  "1506401",
  "1507904",
  "1507706"
 ],
 "Rio Caeté": [
  "1500909",
  "1501600",
  "1501709",
  "1501956",
  "1502202",
  "1505007",
  "1505601",
  "1506104",
  "1506112",
  "1506203",
  "1506559",
  "1506906",
  "1507474",
  "1508035",
  "1508308"
 ],
 "Rio Capim": [
  "1500131",
  "1500958",
  "1501907",
  "1502301",
  "1502756",
  "1502939",
  "1503077",
  "1503457",
  "1503507",
  "1504059",
  "1504950",
  "1505403",
  "1505502",
  "1506187",
  "1508001",
  "1508126"
 ],
 "Tapajós": [
  "1501006",
  "1503606",
  "1503754",
  "1505031",
  "1506195",
  "1508050"
 ],
 "Tocantins": [
  "1500107",
  "1500206",
  "1501204",
  "1501303",
  "1502103",
  "1503309",
  "1504000",
  "1504604",
  "1504703",
  "1507953"
 ],
 "Xingu": [
  "1500602",
  "1500859",
  "1501725",
  "1504455",
  "1505486",
  "1505650",
  "1505908",
  "1507805",
  "1508159",
  "1508357"
 ]
}

cod2reg = {c: r for r, cs in REGIOES.items() for c in cs}
import requests
malha = requests.get(IBGE_MALHA, timeout=120).json()
municipios = ee.FeatureCollection([
    ee.Feature(ee.Geometry(f['geometry']),
               {'cod_ibge': str(f['properties']['codarea']), 'regiao': cod2reg.get(str(f['properties']['codarea']))})
    for f in malha['features'] if str(f['properties']['codarea']) in cod2reg])
n = municipios.size().getInfo()
print('Municípios do Pará encontrados (deve ser 144):', n)
assert n == 144, 'A malha do IBGE não trouxe os 144 municípios.'

regioes = ee.FeatureCollection([
    ee.Feature(municipios.filter(ee.Filter.eq('regiao', r)).geometry().dissolve(100), {'regiao': r})
    for r in REGIOES])

base = 'projects/mapbiomas-public/assets/brazil/fire/collection5_1/'
freq = ee.Image(base + 'mapbiomas_fire_collection51_fire_frequency_v1').select(f'fire_frequency_{ANO_INICIAL}_{ANO_FINAL}').selfMask()
anual = ee.Image(base + 'mapbiomas_fire_collection51_annual_burned_v1')
cobertura = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
area_ha = ee.Image.pixelArea().divide(10000)

def agrupar(img_area, img_classe, geom):
    return img_area.addBands(img_classe).reduceRegion(
        reducer=ee.Reducer.sum().group(groupField=1, groupName='classe'),
        geometry=geom, scale=30, maxPixels=1e13, tileScale=4).get('groups')

def por_mun(m):
    gs = ee.List(agrupar(area_ha.updateMask(freq.mask()), freq.rename('f'), m.geometry()))
    return ee.FeatureCollection(gs.map(lambda g: ee.Feature(None, {
        'cod_ibge': m.get('cod_ibge'), 'regiao': m.get('regiao'),
        'vezes_queimado': ee.Dictionary(g).get('classe'), 'area_ha': ee.Dictionary(g).get('sum')})))
linhas_freq = municipios.map(por_mun).flatten()

area_mun = municipios.map(lambda m: ee.Feature(None, {
    'cod_ibge': m.get('cod_ibge'), 'regiao': m.get('regiao'),
    'area_total_ha': m.geometry().area(100).divide(10000)}))

def por_regiao(r):
    def por_ano(a):
        a = ee.Number(a).int(); t = a.format('%d')
        fogo = anual.select(ee.String('burned_area_').cat(t)).selfMask()
        cls = cobertura.select(ee.String('classification_').cat(t)).rename('c')
        gs = ee.List(agrupar(area_ha.updateMask(fogo), cls, r.geometry()))
        return ee.FeatureCollection(gs.map(lambda g: ee.Feature(None, {
            'regiao': r.get('regiao'), 'ano': a,
            'classe_cobertura': ee.Dictionary(g).get('classe'),
            'area_queimada_ha': ee.Dictionary(g).get('sum')})))
    return ee.FeatureCollection(ee.List.sequence(ANO_INICIAL, ANO_FINAL).map(por_ano)).flatten()
linhas_cob = regioes.map(por_regiao).flatten()

tarefas = [
    (linhas_freq, 'almanaque_recorrencia_fogo_municipios_1985_2025', ['cod_ibge','regiao','vezes_queimado','area_ha']),
    (area_mun, 'almanaque_area_municipios', ['cod_ibge','regiao','area_total_ha']),
    (linhas_cob, 'almanaque_queimada_por_cobertura_regioes_1985_2025', ['regiao','ano','classe_cobertura','area_queimada_ha']),
]
for fc, nome, cols in tarefas:
    t = ee.batch.Export.table.toDrive(collection=fc, description=nome, folder=PASTA_DRIVE, fileFormat='CSV', selectors=cols)
    t.start(); print('Tarefa iniciada:', nome, t.id)
print('Acompanhe em https://code.earthengine.google.com/tasks')
