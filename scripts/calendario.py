import csv,collections,json
D='../dados/'
reg={r['cod_ibge']:r['regiao_integracao'] for r in csv.DictReader(open(D+'municipios_regiao_integracao_PA.csv'))}
A=collections.defaultdict(float); M=collections.defaultdict(float)
for r in csv.DictReader(open(D+'monitor_fogo_municipios_PA_mensal.csv')):
    v=float(r['area_queimada_ha']); y=int(r['ano']); m=int(r['mes'])
    A[(reg[r['cod_ibge']],y,m)]+=v; M[(r['cod_ibge'],r['municipio'],y)]+=v
anos=range(2019,2026); MES='jan fev mar abr mai jun jul ago set out nov dez'.split()
def faixa(p): return 'muito alto' if p>=20 else 'alto' if p>=10 else 'atenção' if p>=4 else 'baixo'
regs=sorted(set(reg.values()))
out=[]; resumo={}
for R in regs:
    mean=[sum(A[(R,y,m)] for y in anos)/7 for m in range(1,13)]; tot=sum(mean)
    share=[100*x/tot for x in mean]
    pico=max(range(12),key=lambda i:mean[i])
    vezes=sum(1 for y in anos if max(range(1,13),key=lambda m:A[(R,y,m)])==pico+1)
    anual={y:sum(A[(R,y,m)] for m in range(1,13)) for y in anos}
    top=sorted([(sum(v for (c,n,y),v in M.items() if c==cc),n) for cc,n in {(c,n) for (c,n,y) in M if reg[c]==R}],reverse=True)[:3]
    estacao=[MES[i] for i in range(12) if share[i]>=4]
    resumo[R]=dict(media_anual_ha=round(tot),mes_pico=MES[pico],pico_em_quantos_anos=f'{vezes}/7',meses_risco=estacao,
                   faixa_mensal={MES[i]:faixa(share[i]) for i in range(12)},pct_mensal={MES[i]:round(share[i],1) for i in range(12)},
                   ano_mais_queimado=max(anual,key=anual.get),anual_ha={y:round(v) for y,v in anual.items()},
                   municipios_que_mais_queimam=[(n,round(v/7)) for v,n in top])
    for i in range(12): out.append([R,i+1,MES[i],round(mean[i],1),round(share[i],1),faixa(share[i])])
with open(D+'calendario_fogo_regioes_PA_2019_2025.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['regiao_integracao','mes','mes_nome','media_ha_2019_2025','pct_do_ano','faixa_risco']); w.writerows(out)
json.dump(resumo,open(D+'resumo_regioes.json','w'),ensure_ascii=False,indent=1)
for R in sorted(resumo,key=lambda r:-resumo[r]['media_anual_ha']):
    s=resumo[R]; print(f"{R:16s} {s['media_anual_ha']:>9,} ha/ano  pico {s['mes_pico']} ({s['pico_em_quantos_anos']})  risco: {'-'.join(s['meses_risco'])}  pior ano {s['ano_mais_queimado']}  top: {s['municipios_que_mais_queimam'][0][0]}")
    print('    ', ' '.join(f"{k}:{v:>4}" for k,v in s['pct_mensal'].items()))
