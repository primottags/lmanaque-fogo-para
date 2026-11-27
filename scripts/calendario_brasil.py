"""Calendário do fogo por estado e por região (Monitor do Fogo, 2019–2025).
Regiões: Pará = Regiões de Integração (decreto estadual); demais estados = Regiões Geográficas Intermediárias do IBGE (2017)."""
import csv, json, collections
D = '../dados'
MESES = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez']
ANOS = range(2019, 2026)
def faixa(p): return 'muito alto' if p >= 20 else 'alto' if p >= 10 else 'atenção' if p >= 4 else 'baixo'
ibge = {r['cod_ibge']: r for r in csv.DictReader(open(f'{D}/municipios_regioes_ibge_BR.csv', encoding='utf-8'))}
ri_pa = {r['cod_ibge']: r['regiao_integracao'] for r in csv.DictReader(open(f'{D}/municipios_regiao_integracao_PA.csv', encoding='utf-8'))}
UFN = {}
v = collections.defaultdict(float); nome = {}; uf_de = {}
for r in csv.DictReader(open(f'{D}/monitor_fogo_municipios_BR_mensal.csv', encoding='utf-8')):
    v[(r['cod_ibge'], int(r['ano']), int(r['mes']))] += float(r['area_queimada_ha'])
    nome[r['cod_ibge']] = r['municipio']; uf_de[r['cod_ibge']] = r['uf']
def regiao(c):
    if uf_de[c] == 'PA': return ri_pa.get(c)
    return ibge[c]['regiao_intermediaria'] if c in ibge else None
sem = [c for c in nome if regiao(c) is None]
print('sem região:', [(c, nome[c], uf_de[c]) for c in sem])

def resumo(cods):
    ano_mes = collections.defaultdict(float)
    for c in cods:
        for a in ANOS:
            for m in range(1, 13): ano_mes[(a, m)] += v[(c, a, m)]
    anual = {a: sum(ano_mes[(a, m)] for m in range(1, 13)) for a in ANOS}
    tot = sum(anual.values())
    pct = {MESES[m-1]: round(100 * sum(ano_mes[(a, m)] for a in ANOS) / tot, 1) if tot else 0 for m in range(1, 13)}
    picos = [max(range(1, 13), key=lambda m: ano_mes[(a, m)]) for a in ANOS if anual[a] > 0]
    mp = max(range(1, 13), key=lambda m: pct[MESES[m-1]])
    tops = sorted(cods, key=lambda c: -sum(v[(c, a, m)] for a in ANOS for m in range(1, 13)))[:3]
    return dict(media_anual_ha=round(tot / len(ANOS)), mes_pico=MESES[mp-1],
                pico_em_quantos_anos=f'{picos.count(mp)}/{len(picos)}',
                pct_mensal=pct, faixa_mensal={k: faixa(p) for k, p in pct.items()},
                ano_mais_queimado=max(anual, key=anual.get), anual_ha={a: round(x) for a, x in anual.items()},
                municipios_que_mais_queimam=[[nome[c], round(sum(v[(c, a, m)] for a in ANOS for m in range(1, 13)) / len(ANOS))] for c in tops],
                n_municipios=len(cods))
out = {}
por_uf = collections.defaultdict(list)
for c in nome: por_uf[uf_de[c]].append(c)
for uf, cods in sorted(por_uf.items()):
    regs = collections.defaultdict(list)
    for c in cods:
        rg = regiao(c)
        if rg: regs[rg].append(c)
    out[uf] = {'estado': resumo(cods), 'tipo_regiao': 'Regiões de Integração' if uf == 'PA' else 'Regiões Geográficas Intermediárias (IBGE)',
               'regioes': {rg: resumo(cs) for rg, cs in sorted(regs.items())}}
out['BR'] = {'estado': resumo(list(nome))}
json.dump(out, open(f'{D}/calendario_fogo_BR.json', 'w', encoding='utf-8'), ensure_ascii=False)
for uf in out:
    e = out[uf]['estado']; print(uf, e['media_anual_ha'], e['mes_pico'], e['pico_em_quantos_anos'], len(out[uf].get('regioes', {})))
