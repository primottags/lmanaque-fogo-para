"""O que queima: área queimada (MapBiomas Fogo Col. 5.1) por classe de cobertura (Col. 11), por região."""
import csv, json, collections, os
D = os.path.join(os.path.dirname(__file__), '..', 'dados')
GRUPO = {'15': 'pasto', '3': 'floresta', '5': 'floresta', '6': 'floresta', '4': 'cerrado (savana)',
         '12': 'campo natural', '29': 'campo natural', '11': 'campo alagado', '21': 'mosaico de roça e pasto',
         '39': 'lavoura', '41': 'lavoura', '20': 'lavoura', '40': 'lavoura', '35': 'lavoura', '9': 'lavoura'}
dados = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for r in csv.DictReader(open(f'{D}/gee_queimada_por_cobertura_regioes_1985_2025.csv', encoding='utf-8')):
    dados[r['regiao']][int(r['ano'])][GRUPO.get(r['classe_cobertura'], 'outros')] += float(r['area_queimada_ha'])

def pct(regs, a0, a1):
    c = collections.Counter()
    for rg in regs:
        for a in range(a0, a1 + 1): c.update(dados[rg][a])
    t = sum(c.values())
    return {k: round(100 * v / t, 1) for k, v in c.most_common()} if t else {}

out = {}
for rg in sorted(dados):
    out[rg] = {'1985_2025': pct([rg], 1985, 2025), '2016_2025': pct([rg], 2016, 2025), '1985_1994': pct([rg], 1985, 1994)}
out['Pará'] = {'1985_2025': pct(list(dados), 1985, 2025), '2016_2025': pct(list(dados), 2016, 2025), '1985_1994': pct(list(dados), 1985, 1994)}
json.dump(out, open(f'{D}/cobertura_queimada_regioes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for rg, d in out.items():
    print(rg); [print('  ', k, list(v.items())[:4]) for k, v in d.items()]
