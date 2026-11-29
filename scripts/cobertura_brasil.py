"""O que queima por região e por estado no Brasil (2016–2025): MapBiomas Fogo Col. 5.1 x Cobertura Col. 11.
Entrada: dados/gee_BR_queimada_por_cobertura_regioes_2016_2025.csv (10 exportações anuais do GEE juntadas).
Saída: grava 'cobertura' (% por grupo) em cada região e em cada estado do calendario_fogo_BR.json."""
import csv, json, collections, os, sys
D = os.path.join(os.path.dirname(__file__), '..', 'dados')
GRUPO = {'15': 'pasto', '3': 'floresta', '5': 'floresta', '6': 'floresta', '49': 'floresta', '4': 'cerrado (savana)',
         '12': 'campo natural', '29': 'campo natural', '50': 'campo natural', '11': 'campo alagado',
         '21': 'mosaico de roça e pasto', '39': 'lavoura', '41': 'lavoura', '20': 'lavoura', '40': 'lavoura',
         '35': 'lavoura', '9': 'lavoura', '46': 'lavoura', '47': 'lavoura', '48': 'lavoura', '62': 'lavoura'}
reg = collections.defaultdict(collections.Counter); est = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(f'{D}/gee_BR_queimada_por_cobertura_regioes_2016_2025.csv', encoding='utf-8')):
    g = GRUPO.get(r['classe_cobertura'], 'outros'); a = float(r['area_queimada_ha'])
    reg[(r['uf'], r['regiao'])][g] += a; est[r['uf']][g] += a
def pct(c):
    t = sum(c.values()) or 1
    p = {k: round(100*v/t, 1) for k, v in c.most_common() if k != 'outros'}
    p['outros'] = round(100*c['outros']/t, 1); return p
for arq in sys.argv[1:]:
    cal = json.load(open(arq, encoding='utf-8')); falta = []
    for uf, E in cal.items():
        if uf == 'BR': continue
        if uf in est: E['estado']['cobertura'] = pct(est[uf])
        for nome, R in E['regioes'].items():
            if (uf, nome) in reg: R['cobertura'] = pct(reg[(uf, nome)])
            else: falta.append(f'{uf}/{nome}')
    br = collections.Counter()
    for c in est.values(): br.update(c)
    cal['BR']['estado']['cobertura'] = pct(br)
    json.dump(cal, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(arq, 'regiões sem cobertura:', falta)
