"""Junta 'o que queima' por estado (Monitor do Fogo, 2019-2025, classes da Col. 11 nível 3)
ao calendario_fogo_BR.json, como estado.cobertura (% por grupo, mesmos grupos de cobertura.py)."""
import csv, json, collections, os, sys
D = os.path.join(os.path.dirname(__file__), '..', 'dados')
UF = {'11':'RO','12':'AC','13':'AM','14':'RR','15':'PA','16':'AP','17':'TO','21':'MA','22':'PI','23':'CE','24':'RN',
      '25':'PB','26':'PE','27':'AL','28':'SE','29':'BA','31':'MG','32':'ES','33':'RJ','35':'SP','41':'PR','42':'SC',
      '43':'RS','50':'MS','51':'MT','52':'GO','53':'DF','BR':'BR'}
# Mesmos grupos de cobertura.py; o Monitor do Fogo junta as lavouras temporárias em 19 e as perenes em 36,
# e separa as restingas (49 arbórea -> floresta, 50 herbácea -> campo natural).
GRUPO = {15:'pasto', 3:'floresta', 5:'floresta', 6:'floresta', 49:'floresta', 4:'cerrado (savana)',
         12:'campo natural', 29:'campo natural', 50:'campo natural', 11:'campo alagado',
         21:'mosaico de roça e pasto', 9:'lavoura', 19:'lavoura', 36:'lavoura'}
cob = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(f'{D}/monitor_fogo_cobertura_estados_2019_2025.csv', encoding='utf-8')):
    cob[UF[r['cod_uf']]][GRUPO.get(int(r['classe_id']), 'outros')] += float(r['area_queimada_ha_2019_2025'])
for arq in sys.argv[1:]:
    cal = json.load(open(arq, encoding='utf-8'))
    for uf, c in cob.items():
        t = sum(c.values())
        pct = {k: round(100*v/t, 1) for k, v in c.most_common() if k != 'outros'}
        pct['outros'] = round(100*c['outros']/t, 1)
        cal[uf]['estado']['cobertura'] = pct
    json.dump(cal, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(arq, 'ok')
for uf in ['PA','MT','TO','MA','RR','MS','SP','RS','BR']:
    print(uf, dict(list(json.load(open(sys.argv[1]))[uf]['estado']['cobertura'].items())[:4]))
