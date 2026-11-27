"""Extrai a área queimada mensal de TODOS os municípios do Brasil (Monitor do Fogo, 2019–2025)
das respostas da API salvas (ranking/country/0/city/raw, um mês por arquivo)."""
import json, glob, re, csv, sys
T = sys.argv[1]
out = {}
for f in glob.glob(T + '/mcp-Firecrawl-firecrawl_scrape-*.txt'):
    try: d = json.load(open(f))
    except Exception: continue
    u = d.get('metadata', {}).get('sourceURL', '')
    m = re.search(r'country/0/city/raw\?year=(\d+)&monthStart=(\d+)&monthEnd=(\d+)', u)
    if not m or m.group(2) != m.group(3) or d['metadata'].get('statusCode') != 200: continue
    out[(int(m.group(1)), int(m.group(2)))] = json.loads(d['rawHtml'])
print('meses:', len(out))
with open('../dados/monitor_fogo_municipios_BR_mensal.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['ano', 'mes', 'uf', 'cod_ibge', 'municipio', 'area_queimada_ha'])
    for k in sorted(out):
        for r in sorted(out[k], key=lambda r: r['code']): w.writerow([k[0], k[1], r.get('uf'), r['code'], r['name'], r['value']])
print('municipios por mes:', sorted({len(v) for v in out.values()}))
