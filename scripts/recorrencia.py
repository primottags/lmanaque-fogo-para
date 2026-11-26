"""Resume a recorrência do fogo 1985–2025 (MapBiomas Fogo Col. 5.1) por região e município."""
import csv, json, collections, os
D = os.path.join(os.path.dirname(__file__), '..', 'dados')
nomes = {r['cod_ibge']: r['municipio'] for r in csv.DictReader(open(f'{D}/municipios_regiao_integracao_PA.csv', encoding='utf-8'))}
area = {r['cod_ibge']: float(r['area_total_ha']) for r in csv.DictReader(open(f'{D}/gee_area_municipios.csv', encoding='utf-8'))}
reg = {r['cod_ibge']: r['regiao'] for r in csv.DictReader(open(f'{D}/gee_area_municipios.csv', encoding='utf-8'))}
hist = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(f'{D}/gee_recorrencia_fogo_municipios_1985_2025.csv', encoding='utf-8')):
    hist[r['cod_ibge']][int(float(r['vezes_queimado']))] += float(r['area_ha'])

def resumo(cods):
    h = collections.Counter(); a = 0
    for c in cods: h.update(hist[c]); a += area[c]
    ja = sum(h.values()); v3 = sum(v for k, v in h.items() if k >= 3); v10 = sum(v for k, v in h.items() if k >= 10)
    return dict(area_total_ha=round(a), ja_queimou_ha=round(ja), pct_ja_queimou=round(100*ja/a, 1),
                pct_3_ou_mais=round(100*v3/a, 1), pct_10_ou_mais=round(100*v10/a, 1),
                media_vezes_onde_queimou=round(sum(k*v for k, v in h.items())/ja, 1) if ja else 0,
                maximo_vezes=max(h) if h else 0)

regioes = collections.defaultdict(list)
for c, r in reg.items(): regioes[r].append(c)
out = {}
for r, cods in sorted(regioes.items()):
    d = resumo(cods)
    mun = sorted(((nomes[c], resumo([c])['pct_3_ou_mais']) for c in cods), key=lambda x: -x[1])[:3]
    d['municipios_mais_recorrentes_pct_3_ou_mais'] = mun
    out[r] = d
out['Pará'] = resumo(list(reg))
json.dump(out, open(f'{D}/recorrencia_regioes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(f'{D}/recorrencia_municipios.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['cod_ibge','municipio','regiao','area_total_ha','pct_ja_queimou','pct_3_ou_mais','pct_10_ou_mais','media_vezes_onde_queimou'])
    for c in sorted(reg): d = resumo([c]); w.writerow([c, nomes[c], reg[c], d['area_total_ha'], d['pct_ja_queimou'], d['pct_3_ou_mais'], d['pct_10_ou_mais'], d['media_vezes_onde_queimou']])
for r, d in out.items(): print(r, {k: v for k, v in d.items() if k != 'area_total_ha'})
