"""Extrai a área queimada por classe de cobertura por estado (Monitor do Fogo, 2019-2025)
a partir das respostas da API /api/statistics/land-cover/{state|country}/{cod}/...?level=3
salvas no transcript. Total sem ano = 2019-2026; subtrai-se year=2026 -> 2019-2025."""
import json, re, sys, csv
src = sys.argv[1]; out = sys.argv[2]
# a API ignora yearStart/yearEnd (devolve o total), então essa consulta também vale como "todos"
pat = re.compile(r'land-cover/(state|country)/(\d+)/\w+\?(year=2026&|yearStart=2019&yearEnd=2025&monthStart=1&monthEnd=12&)?level=3$')
res = {}
for line in open(src, encoding='utf-8'):
    if 'land-cover/' not in line or 'rawHtml' not in line: continue
    try: o = json.loads(line)
    except Exception: continue
    msg = o.get('message', {})
    cont = msg.get('content') if isinstance(msg, dict) else None
    if not isinstance(cont, list): continue
    for c in cont:
        if c.get('type') != 'tool_result': continue
        txt = c.get('content')
        if isinstance(txt, list): txt = ''.join(t.get('text', '') for t in txt if isinstance(t, dict))
        if not txt or 'rawHtml' not in txt: continue
        try: d = json.loads(txt)
        except Exception: continue
        url = d.get('metadata', {}).get('sourceURL', '')
        m = pat.search(url)
        if not m: continue
        cod = 'BR' if m.group(1) == 'country' else m.group(2)
        key = (cod, '2026' if (m.group(3) or '').startswith('year=2026') else 'todos')
        res[key] = {x['id']: (x['namePt'], x['areaHa']) for x in json.loads(d['rawHtml'])}
rows = []
cods = sorted({k[0] for k in res})
for cod in cods:
    tot = res.get((cod, 'todos')); y26 = res.get((cod, '2026'), {})
    if tot is None: print('faltou', cod); continue
    for cid, (nome, a) in tot.items():
        rows.append([cod, cid, nome, round(a - y26.get(cid, (nome, 0))[1], 2)])
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['cod_uf', 'classe_id', 'classe', 'area_queimada_ha_2019_2025']); w.writerows(rows)
print(len(cods), 'territórios', len(rows), 'linhas', 'faltando 2026:', [c for c in cods if (c,'2026') not in res])
