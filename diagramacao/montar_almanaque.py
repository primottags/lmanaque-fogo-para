"""Monta a página do Almanaque do Fogo do Pará a partir dos dados e do texto aprovado."""
import json, re, html, os
B = os.path.join(os.path.dirname(__file__), '..')
R = json.load(open(f'{B}/dados/resumo_regioes.json', encoding='utf-8'))
REC = json.load(open(f'{B}/dados/recorrencia_regioes.json', encoding='utf-8'))
COB = json.load(open(f'{B}/dados/cobertura_queimada_regioes.json', encoding='utf-8'))
md = open(f'{B}/textos/calendarios_regioes_rascunho.md', encoding='utf-8').read()
MESES = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez']
MESES_LONGO = ['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro']
FX = {'muito alto':'r4','alto':'r3','atenção':'r2','baixo':'r1'}

def md_inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)

secs = {}
for part in re.split(r'(?m)^### ', md)[1:]:
    nome, corpo = part.split('\n', 1)
    linhas = [l for l in corpo.split('\n') if l.strip() and not l.startswith('---') and not l.startswith('## ')]
    secs[nome.strip()] = linhas

def num(x):
    return f'{x:,.0f}'.replace(',', '.')
def pctf(x):
    return (f'{x:.1f}'.replace('.', ',')).replace(',0', '') if x < 10 else f'{round(x)}'

CEDO = ['Araguaia','Tapajós','Xingu','Carajás']
TARDIO = ['Baixo Amazonas','Marajó','Lago de Tucuruí','Tocantins','Rio Capim','Rio Caeté','Guamá']

def faixa_mes(rg):
    return ''.join(
        f'<li class="{FX[R[rg]["faixa_mensal"][m]]}" title="{MESES_LONGO[i]}: {pctf(R[rg]["pct_mensal"][m])}% do fogo do ano">'
        f'<span class="m">{m}</span><span class="p">{pctf(R[rg]["pct_mensal"][m])}</span></li>'
        for i, m in enumerate(MESES))

COR_COB = {'pasto':'c-pasto','floresta':'c-flor','campo alagado':'c-alag','campo natural':'c-campo',
           'cerrado (savana)':'c-cerr','mosaico de roça e pasto':'c-mos','lavoura':'c-lav','outros':'c-out'}
def barra_cob(rg):
    d = COB[rg]['2016_2025']
    segs = ''.join(f'<span class="{COR_COB.get(k,"c-out")}" style="flex:{v}" title="{k}: {pctf(v)}%"></span>' for k, v in d.items() if v >= 0.5)
    leg = ''.join(f'<li><i class="{COR_COB.get(k,"c-out")}"></i>{k} <b>{pctf(v)}%</b></li>' for k, v in list(d.items())[:3])
    return f'<div class="cob" role="img" aria-label="O que queima">{segs}</div><ul class="cob-leg">{leg}</ul>'

def card(rg):
    r, rec = R[rg], REC[rg]
    linhas = secs[rg]
    lead, apoio = md_inline(linhas[0]), md_inline(linhas[1])
    pico = MESES_LONGO[MESES.index(r['mes_pico'])]
    anos = r['pico_em_quantos_anos'].split('/')[0]
    mun = ', '.join(m for m, _ in r['municipios_que_mais_queimam'])
    return f'''<article class="regiao" id="{re.sub(r"[^a-z]", "", rg.lower().replace("á","a").replace("é","e").replace("í","i").replace("ó","o"))}">
  <header class="rg-cab"><h3>{html.escape(rg)}</h3><p class="pico">pico em <b>{pico}</b><span>pior mês em {anos} de 7 anos</span></p></header>
  <ol class="ano" aria-label="Parte do fogo do ano em cada mês (%)">{faixa_mes(rg)}</ol>
  <p class="lead">{lead}</p>
  <p class="apoio">{apoio}</p>
  <dl class="fatos">
    <div><dt>queima por ano</dt><dd>{num(r["media_anual_ha"])} <small>ha</small></dd></div>
    <div><dt>já queimou desde 1985</dt><dd>{pctf(rec["pct_ja_queimou"])}<small>% da terra</small></dd></div>
    <div><dt>queimou 3 vezes ou mais</dt><dd>{pctf(rec["pct_3_ou_mais"])}<small>% da terra</small></dd></div>
  </dl>
  <div class="oque"><h4>O que queima <span>2016–2025</span></h4>{barra_cob(rg)}</div>
  <p class="mun"><span>Onde mais queima:</span> {html.escape(mun)}. <span>Onde o fogo mais volta:</span> {html.escape(", ".join(m for m, _ in rec["municipios_mais_recorrentes_pct_3_ou_mais"]))}.</p>
</article>'''

def roda():
    linhas = []
    for grupo, regs in (('Fogo cedo', CEDO), ('Fogo tardio', TARDIO)):
        linhas.append(f'<tr class="grp"><th colspan="13" scope="colgroup">{grupo}</th></tr>')
        for rg in regs:
            cel = ''.join(f'<td class="{FX[R[rg]["faixa_mensal"][m]]}"><span>{pctf(R[rg]["pct_mensal"][m])}</span></td>' for m in MESES)
            linhas.append(f'<tr><th scope="row"><a href="#{re.sub(r"[^a-z]", "", rg.lower().replace("á","a").replace("é","e").replace("í","i").replace("ó","o"))}">{html.escape(rg)}</a></th>{cel}</tr>')
    cab = ''.join(f'<th scope="col">{m}</th>' for m in MESES)
    return f'<div class="tab-wrap"><table class="roda"><thead><tr><th></th>{cab}</tr></thead><tbody>{"".join(linhas)}</tbody></table></div>'

P = REC['Pará']; PC = COB['Pará']['2016_2025']
g = secs['Guajará']
corpo = open(os.path.join(os.path.dirname(__file__), 'modelo.html'), encoding='utf-8').read()
out = (corpo.replace('{{RODA}}', roda())
       .replace('{{CEDO}}', '\n'.join(card(r) for r in CEDO))
       .replace('{{TARDIO}}', '\n'.join(card(r) for r in TARDIO))
       .replace('{{GUAJARA}}', md_inline(g[0]))
       .replace('{{PA_JA}}', pctf(P['pct_ja_queimou'])).replace('{{PA_3}}', pctf(P['pct_3_ou_mais']))
       .replace('{{PA_PASTO}}', pctf(PC['pasto'])).replace('{{PA_FLOR}}', pctf(PC['floresta']))
       .replace('{{PA_COB}}', barra_cob('Pará')))
open(os.path.join(os.path.dirname(__file__), 'almanaque.html'), 'w', encoding='utf-8').write(out)
print('ok', len(out))
