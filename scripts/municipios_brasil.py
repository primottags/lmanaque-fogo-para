"""Calendário do fogo por município, todos os estados (Monitor do Fogo, 2019–2025).
No Pará também a recorrência 1985–2025 (Col. 5.1) e a Região de Integração; nos outros, a Região Intermediária do IBGE.
Saída: diagramacao/municipios/municipios_{UF}.json, usados no campo 'Procure seu município' da página."""
import csv, json, collections, os
B = os.path.dirname(os.path.abspath(__file__)); D = f'{B}/../dados'
MESES = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez']; ANOS = range(2019, 2026)
def faixa(p): return 'muito alto' if p >= 20 else 'alto' if p >= 10 else 'atenção' if p >= 4 else 'baixo'
ibge = {r['cod_ibge']: r['regiao_intermediaria'] for r in csv.DictReader(open(f'{D}/municipios_regioes_ibge_BR.csv', encoding='utf-8'))}
ri = {r['cod_ibge']: r['regiao_integracao'] for r in csv.DictReader(open(f'{D}/municipios_regiao_integracao_PA.csv', encoding='utf-8'))}
v = collections.defaultdict(float); nome = {}; uf_de = {}
for r in csv.DictReader(open(f'{D}/monitor_fogo_municipios_BR_mensal.csv', encoding='utf-8')):
    v[(r['cod_ibge'], int(r['ano']), int(r['mes']))] += float(r['area_queimada_ha'] or 0); nome[r['cod_ibge']] = r['municipio']; uf_de[r['cod_ibge']] = r['uf']
area = {r['cod_ibge']: float(r['area_total_ha']) for r in csv.DictReader(open(f'{D}/gee_area_municipios.csv', encoding='utf-8'))}
vez = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(f'{D}/gee_recorrencia_fogo_municipios_1985_2025.csv', encoding='utf-8')):
    vez[r['cod_ibge']][int(float(r['vezes_queimado']))] += float(r['area_ha'])
out = collections.defaultdict(dict)
for c in nome:
    reg = ri.get(c) if uf_de[c] == 'PA' else ibge.get(c)
    if not reg: continue
    anual = {a: sum(v[(c, a, m)] for m in range(1, 13)) for a in ANOS}; tot = sum(anual.values())
    pct = {MESES[m-1]: round(100*sum(v[(c, a, m)] for a in ANOS)/tot, 1) if tot else 0 for m in range(1, 13)}
    mp = max(range(1, 13), key=lambda m: pct[MESES[m-1]])
    picos = [max(range(1, 13), key=lambda m: v[(c, a, m)]) for a in ANOS if anual[a] > 0]
    A = area.get(c) if uf_de[c] == 'PA' else None; vz = vez[c]
    rec = {'pct_ja_queimou': round(100*sum(vz.values())/A, 1), 'pct_3_ou_mais': round(100*sum(x for k, x in vz.items() if k >= 3)/A, 1),
           'pct_10_ou_mais': round(100*sum(x for k, x in vz.items() if k >= 10)/A, 1)} if A else None
    out[uf_de[c]][c] = dict(nome=nome[c], regiao=reg, media_anual_ha=round(tot/len(ANOS)), mes_pico=MESES[mp-1],
                  pico_em_quantos_anos=f'{picos.count(mp)}/{len(picos)}', pct_mensal=pct,
                  faixa_mensal={k: faixa(p) for k, p in pct.items()}, ano_mais_queimado=max(anual, key=anual.get),
                  anual_ha={a: round(x) for a, x in anual.items()}, recorrencia=rec)
os.makedirs(f'{B}/../diagramacao/municipios', exist_ok=True)
for uf, d in out.items():
    json.dump(d, open(f'{B}/../diagramacao/municipios/municipios_{uf}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'estados', sum(len(d) for d in out.values()), 'municípios')
x = out['PA']['1507300']; print(x['nome'], x['regiao'], x['media_anual_ha'], x['recorrencia'])
