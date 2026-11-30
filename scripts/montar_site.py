"""Monta o site público do Almanaque do Fogo (GitHub Pages) a partir de diagramacao/almanaque_brasil.html.

Acrescenta: documento completo (doctype/head), contagem anônima de uso e a pergunta
"vai mudar algo na sua preparação?", gravando no Supabase (só INSERT, sem leitura pública).
Só grava quando a página roda em *.github.io (ou com ?gravar=1), para não contar testes.
Saída: site/ (index.html, calendario_fogo_BR.json, extras_PA.json, municipios/).
"""
import pathlib, shutil

RAIZ = pathlib.Path(__file__).resolve().parent.parent
D = RAIZ / 'diagramacao'
SITE = RAIZ / 'site'
SUPA_URL = 'https://pdxjejfqzfgnhjsnhivs.supabase.co'
SUPA_KEY = 'sb_publishable_mYiltuNt9dPS6vVWoWCQtQ_jdmqLb0E'  # chave publicável: só INSERT nas tabelas almanaque_*

corpo = (D / 'almanaque_brasil.html').read_text(encoding='utf-8')

pergunta = '''
<section aria-labelledby="t-pergunta" class="pergunta">
  <div class="sec-cab"><h2 id="t-pergunta">Isso ajuda você?</h2><p>Resposta anônima: sem nome, e-mail ou telefone.</p></div>
  <form id="f-pergunta" novalidate>
    <fieldset>
      <legend>Este calendário vai mudar algo na sua preparação para a época do fogo?</legend>
      <div class="opcoes">
        <label><input type="radio" name="vai_mudar" value="sim" id="vm-sim"> Sim</label>
        <label><input type="radio" name="vai_mudar" value="talvez" id="vm-talvez"> Talvez</label>
        <label><input type="radio" name="vai_mudar" value="nao" id="vm-nao"> Não</label>
      </div>
    </fieldset>
    <label for="quem">Você é</label>
    <select id="quem">
      <option value="">Prefiro não dizer</option>
      <option value="produtor">Produtor ou produtora rural</option>
      <option value="brigada">Brigadista ou bombeiro</option>
      <option value="escola">Professor, professora ou estudante</option>
      <option value="orgao_publico">Trabalho em órgão público</option>
      <option value="morador">Moro na região</option>
      <option value="outro">Outro</option>
    </select>
    <label for="comentario">O que você vai fazer diferente? <small>(opcional, não escreva nome nem telefone)</small></label>
    <textarea id="comentario" maxlength="400" rows="3"></textarea>
    <button type="submit" id="enviar">Enviar resposta</button>
    <p id="pergunta-msg" class="dica" aria-live="polite"></p>
  </form>
</section>
'''

css = '''.pergunta form{display:grid;gap:.75rem;max-width:40rem}
.pergunta fieldset{border:0;margin:0;padding:0;display:grid;gap:.5rem}
.pergunta legend{font-weight:700;margin-bottom:.4rem;padding:0}
.pergunta .opcoes{display:flex;flex-wrap:wrap;gap:.5rem 1.5rem}
.pergunta .opcoes label{display:flex;align-items:center;gap:.4rem;font-size:1.05rem}
.pergunta select,.pergunta textarea{font:inherit;background:var(--folha);color:var(--tinta);border:1px solid var(--linha);border-radius:6px;padding:.55rem .7rem;width:100%}
.pergunta button{justify-self:start;font:700 1rem var(--f-txt);background:var(--r3);color:#FFF8F0;border:0;border-radius:6px;padding:.7rem 1.2rem;cursor:pointer}
.pergunta button:disabled{opacity:.6;cursor:default}
.pergunta button:focus-visible,.pergunta select:focus-visible,.pergunta textarea:focus-visible,.pergunta input:focus-visible{outline:3px solid var(--r3);outline-offset:2px}
</style>'''

js = '''<script>
(()=>{
  const URL_=%r, KEY=%r;
  const grava=/\\.github\\.io$/.test(location.hostname)||new URLSearchParams(location.search).has('gravar');
  const post=(t,row)=>{if(!grava)return Promise.resolve(true);return fetch(URL_+'/rest/v1/'+t,{method:'POST',keepalive:true,headers:{apikey:KEY,Authorization:'Bearer '+KEY,'Content-Type':'application/json',Prefer:'return=minimal'},body:JSON.stringify(row)}).then(r=>r.ok).catch(()=>false);};
  const ufAtual=()=>{const s=document.getElementById('uf');return s&&s.value?s.value:null;};
  const codMun=()=>{const u=ufAtual(),v=(document.getElementById('mun')||{}).value||'';if(!u||typeof MUN==='undefined'||!MUN[u])return null;const n=x=>x.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim();for(const [c,m] of Object.entries(MUN[u]))if(n(m.nome)===n(v))return +c;return null;};
  const qr=new URLSearchParams(location.search).has('qr');
  addEventListener('load',()=>setTimeout(()=>post('almanaque_uso',{evento:qr?'qr':'abriu',uf:ufAtual()}),800));
  document.getElementById('uf').addEventListener('change',()=>post('almanaque_uso',{evento:'estado',uf:ufAtual()}));
  const vistos=new Set();
  document.getElementById('mun').addEventListener('change',()=>{const c=codMun();if(c&&!vistos.has(c)){vistos.add(c);post('almanaque_uso',{evento:'municipio',uf:ufAtual(),cod_ibge:c});}});
  const f=document.getElementById('f-pergunta'),msg=document.getElementById('pergunta-msg'),bt=document.getElementById('enviar');
  try{if(localStorage.getItem('almanaque-respondeu')){msg.textContent='Você já respondeu neste aparelho. Obrigada!';}}catch(e){}
  f.addEventListener('submit',async e=>{
    e.preventDefault();
    const v=(f.querySelector('input[name=vai_mudar]:checked')||{}).value;
    if(!v){msg.textContent='Escolha Sim, Talvez ou Não antes de enviar.';return;}
    bt.disabled=true;msg.textContent='Enviando…';
    const com=document.getElementById('comentario').value.trim().slice(0,400)||null;
    const ok=await post('almanaque_respostas',{uf:ufAtual(),cod_ibge:codMun(),vai_mudar:v,quem:document.getElementById('quem').value||null,comentario:com});
    if(ok){msg.textContent='Obrigada! Sua resposta foi registrada.';f.reset();try{localStorage.setItem('almanaque-respondeu','1')}catch(e){}}
    else{msg.textContent='Não foi possível enviar agora. Confira a internet e tente de novo.';}
    bt.disabled=false;
  });
})();
</script>''' % (SUPA_URL, SUPA_KEY)

alvo = '<section aria-labelledby="roda">'
assert corpo.count(alvo) == 1
corpo = corpo.replace(alvo, pergunta + '\n' + alvo, 1)
corpo = corpo.replace('</style>', css, 1)

i = corpo.index('</style>') + len('</style>')
cab, corpo = corpo[:i].replace('<meta name="claude:viewport-fit-sides" content="cover">', ''), corpo[i:]
doc = ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
       '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
       '<meta name="description" content="Em que mês o fogo costuma chegar em cada região e município do Brasil, com dados abertos do MapBiomas. Para se preparar antes da época do fogo.">'
       '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>'
       + cab + '</head><body>' + corpo + js + '</body></html>')

if SITE.exists():
    shutil.rmtree(SITE)
(SITE / 'municipios').mkdir(parents=True)
(SITE / 'index.html').write_text(doc, encoding='utf-8')
for f in ('calendario_fogo_BR.json', 'extras_PA.json'):
    shutil.copy(D / f, SITE / f)
for f in (D / 'municipios').glob('municipios_*.json'):
    shutil.copy(f, SITE / 'municipios' / f.name)
(SITE / '.nojekyll').write_text('')
print('site pronto:', sum(1 for _ in SITE.rglob('*')), 'arquivos')
