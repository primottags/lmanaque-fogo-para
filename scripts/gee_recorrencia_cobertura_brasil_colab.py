# Almanaque do Fogo do Brasil: recorrência do fogo (1985–2025) e o que queima, por região.
# Regiões: Regiões Geográficas Intermediárias do IBGE (133) para o Brasil; no Pará, as 12 Regiões de Integração.
# Fontes: MapBiomas Fogo Col. 5.1 e MapBiomas Cobertura e Uso Col. 11. Limites: API de malhas do IBGE.
# Autora: Priscila Motta Gadelha Silva.
import ee, requests, csv, io
PROJETO = 'prisma-dados-495316'
try:
    ee.Initialize(project=PROJETO)
except Exception:
    ee.Authenticate(); ee.Initialize(project=PROJETO)
PASTA_DRIVE = 'almanaque_fogo'
ANO_INICIAL, ANO_FINAL = 1985, 2025
MALHA = 'https://servicodados.ibge.gov.br/api/v3/malhas/{}?intrarregiao={}&qualidade={}&formato=application/vnd.geo%2Bjson'
# Brasil: malha 'minima' (simplificada) para caber no pedido ao Earth Engine; Pará: 'intermediaria'.
NOMES = 'https://servicodados.ibge.gov.br/api/v1/localidades/regioes-intermediarias'

nomes = {str(r['id']): (r['nome'], r['UF']['sigla']) for r in requests.get(NOMES, timeout=120).json()}
inter = requests.get(MALHA.format('paises/BR', 'regiao-intermediaria', 'minima'), timeout=300).json()
assert 'features' in inter, str(inter)[:500]
feats = []
for f in inter['features']:
    cod = str(f['properties']['codarea'])
    nome, uf = nomes[cod]
    if uf == 'PA':
        continue  # o Pará usa as Regiões de Integração
    feats.append(ee.Feature(ee.Geometry(f['geometry']), {'uf': uf, 'regiao': nome, 'cod_regiao': cod}))

# Pará: Regiões de Integração a partir dos municípios (tabela do decreto, no repositório)
RI_PA = {"Araguaia": [1501253, 1502707, 1502764, 1503044, 1505437, 1505551, 1506138, 1506161, 1506583, 1506708, 1507755, 1507300, 1508084, 1508407, 1500347], "Baixo Amazonas": [1500404, 1500503, 1501451, 1502855, 1503002, 1503903, 1504752, 1504802, 1505304, 1506005, 1506807, 1507979, 1505106], "Carajás": [1501576, 1501758, 1502152, 1502772, 1502954, 1504208, 1505494, 1505536, 1505635, 1507151, 1507458, 1507508], "Guajará": [1500800, 1501402, 1501501, 1504422, 1506351], "Guamá": [1502400, 1502608, 1502905, 1503200, 1503408, 1504109, 1504307, 1504406, 1506500, 1506609, 1507003, 1507102, 1507201, 1507409, 1507466, 1507607, 1507961, 1508209], "Lago de Tucuruí": [1501782, 1503093, 1503705, 1503804, 1504976, 1505064, 1508100], "Marajó": [1500305, 1500701, 1501105, 1501808, 1502004, 1502509, 1502806, 1503101, 1504505, 1504901, 1505205, 1505700, 1505809, 1506302, 1506401, 1507904, 1507706], "Rio Caeté": [1500909, 1501600, 1501709, 1501956, 1502202, 1505007, 1505601, 1506104, 1506112, 1506203, 1506559, 1506906, 1507474, 1508035, 1508308], "Rio Capim": [1500131, 1500958, 1501907, 1502301, 1502756, 1502939, 1503077, 1503457, 1503507, 1504059, 1504950, 1505403, 1505502, 1506187, 1508001, 1508126], "Tapajós": [1501006, 1503606, 1503754, 1505031, 1506195, 1508050], "Tocantins": [1500107, 1500206, 1501204, 1501303, 1502103, 1503309, 1504000, 1504604, 1504703, 1507953], "Xingu": [1500602, 1500859, 1501725, 1504455, 1505486, 1505650, 1505908, 1507805, 1508159, 1508357]}
mun_pa = requests.get(MALHA.format('estados/15', 'municipio', 'intermediaria'), timeout=300).json()
geo = {str(f['properties']['codarea']): f['geometry'] for f in mun_pa['features']}
for rg, cods in RI_PA.items():
    g = ee.FeatureCollection([ee.Feature(ee.Geometry(geo[str(c)])) for c in cods]).geometry().dissolve(100)
    feats.append(ee.Feature(g, {'uf': 'PA', 'regiao': rg, 'cod_regiao': 'RI-' + rg}))
regioes = ee.FeatureCollection(feats)
print('Regiões:', len(feats), '(esperado 133 - 7 do PA + 12 = 138)')

base = 'projects/mapbiomas-public/assets/brazil/fire/collection5_1/'
freq = ee.Image(base + 'mapbiomas_fire_collection51_fire_frequency_v1').select(f'fire_frequency_{ANO_INICIAL}_{ANO_FINAL}').selfMask()
anual = ee.Image(base + 'mapbiomas_fire_collection51_annual_burned_v1')
cobertura = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
area_ha = ee.Image.pixelArea().divide(10000)

def agrupar(img_area, img_classe, geom):
    return img_area.addBands(img_classe).reduceRegion(
        reducer=ee.Reducer.sum().group(groupField=1, groupName='classe'),
        geometry=geom, scale=30, maxPixels=1e13, tileScale=8).get('groups')

def props(r):
    return {'uf': r.get('uf'), 'regiao': r.get('regiao'), 'cod_regiao': r.get('cod_regiao')}

def rec(r):
    gs = ee.List(agrupar(area_ha.updateMask(freq.mask()), freq.rename('f'), r.geometry()))
    return ee.FeatureCollection(gs.map(lambda g: ee.Feature(None, props(r)).set(
        'vezes_queimado', ee.Dictionary(g).get('classe'), 'area_ha', ee.Dictionary(g).get('sum'))))
linhas_rec = regioes.map(rec).flatten()
area_reg = regioes.map(lambda r: ee.Feature(None, props(r)).set('area_total_ha', r.geometry().area(100).divide(10000)))

def cob(r):
    def por_ano(a):
        a = ee.Number(a).int(); t = a.format('%d')
        fogo = anual.select(ee.String('burned_area_').cat(t)).selfMask()
        cls = cobertura.select(ee.String('classification_').cat(t)).rename('c')
        gs = ee.List(agrupar(area_ha.updateMask(fogo), cls, r.geometry()))
        return ee.FeatureCollection(gs.map(lambda g: ee.Feature(None, props(r)).set(
            'ano', a, 'classe_cobertura', ee.Dictionary(g).get('classe'), 'area_queimada_ha', ee.Dictionary(g).get('sum'))))
    return ee.FeatureCollection(ee.List.sequence(ANO_INICIAL, ANO_FINAL).map(por_ano)).flatten()
linhas_cob = regioes.map(cob).flatten()

for fc, nome, cols in [
    (linhas_rec, 'almanaque_BR_recorrencia_regioes_1985_2025', ['uf','regiao','cod_regiao','vezes_queimado','area_ha']),
    (area_reg, 'almanaque_BR_area_regioes', ['uf','regiao','cod_regiao','area_total_ha']),
    (linhas_cob, 'almanaque_BR_queimada_por_cobertura_regioes_1985_2025', ['uf','regiao','cod_regiao','ano','classe_cobertura','area_queimada_ha'])]:
    t = ee.batch.Export.table.toDrive(collection=fc, description=nome, folder=PASTA_DRIVE, fileFormat='CSV', selectors=cols)
    t.start(); print('Tarefa iniciada:', nome, t.id)
