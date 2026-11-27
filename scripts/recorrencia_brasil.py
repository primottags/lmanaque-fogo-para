"""Junta a recorrência do fogo 1985–2025 (por região) ao calendario_fogo_BR.json, por região e por estado."""
import csv, json, collections
D = '../dados'
cal = json.load(open(f'{D}/calendario_fogo_BR.json', encoding='utf-8'))
area = {(r['uf'], r['regiao']): float(r['area_total_ha']) for r in csv.DictReader(open(f'{D}/gee_BR_area_regioes.csv', encoding='utf-8'))}
hist = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(f'{D}/gee_BR_recorrencia_regioes_1985_2025.csv', encoding='utf-8')):
    hist[(r['uf'], r['regiao'])][int(float(r['vezes_queimado']))] += float(r['area_ha'])
def res(keys):
    h = collections.Counter(); a = 0
    for k in keys: h.update(hist[k]); a += area[k]
    ja = sum(h.values())
    return dict(pct_ja_queimou=round(100*ja/a, 1), pct_3_ou_mais=round(100*sum(v for k, v in h.items() if k >= 3)/a, 1),
                pct_10_ou_mais=round(100*sum(v for k, v in h.items() if k >= 10)/a, 1))
falta = []
for uf, E in cal.items():
    if uf == 'BR': continue
    ks = [k for k in area if k[0] == uf]
    E['estado']['recorrencia'] = res(ks)
    for rg, r in E['regioes'].items():
        if (uf, rg) in area: r['recorrencia'] = res([(uf, rg)])
        else: falta.append((uf, rg))
cal['BR']['estado']['recorrencia'] = res(list(area))
print('sem recorrência:', falta)
json.dump(cal, open(f'{D}/calendario_fogo_BR.json', 'w', encoding='utf-8'), ensure_ascii=False)
for uf in sorted(cal): print(uf, cal[uf]['estado']['recorrencia'])
