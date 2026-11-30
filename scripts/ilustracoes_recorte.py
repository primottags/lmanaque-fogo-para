"""Gera o sprite SVG das ilustrações (estilo recorte de papel) do Almanaque do Fogo.
Saída: diagramacao/ilustracoes_sprite.svg.html (trecho <svg> com <symbol>s, cores pelas variáveis CSS da página)."""
import random, pathlib
random.seed(7)
L='class="l"'
def chama(x,y,s=1):
    return f'<use href="#chama" x="{x:.0f}" y="{y-50*s:.0f}" width="{40*s:.0f}" height="{50*s:.0f}"/>'
def fumaca(x,y,s=1,o=.8):
    c=''.join(f'<circle cx="{x+dx*s:.0f}" cy="{y+dy*s:.0f}" r="{r*s:.0f}"/>' for dx,dy,r in [(0,0,9),(10,-6,11),(22,-2,9),(12,5,8),(-8,4,6)])
    return f'<g fill="var(--fumaca)" opacity="{o}">{c}</g>'
def sol(x,y,r=11): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="var(--r2)"/>'
def morro(y,amp,cor,w=240,op=1,seed=0):
    random.seed(seed); pts=[]; n=4; 
    d=f'M0 {y}'
    for i in range(n):
        x1=w*(i+.5)/n; x2=w*(i+1)/n; d+=f' Q{x1:.0f} {y-amp*random.uniform(.3,1)*(1 if i%2==0 else -.4):.0f} {x2:.0f} {y+random.uniform(-amp/3,amp/3):.0f}'
    d+=f' V400 H0Z'
    return f'<path {L} d="{d}" fill="{cor}" opacity="{op}"/>'
def copa(cx,cy,r,cor='var(--c-flor)'):
    return f'<g fill="{cor}"><circle cx="{cx}" cy="{cy}" r="{r}"/><circle cx="{cx-r*.7:.0f}" cy="{cy+r*.35:.0f}" r="{r*.65:.0f}"/><circle cx="{cx+r*.75:.0f}" cy="{cy+r*.3:.0f}" r="{r*.7:.0f}"/></g>'
def arv_cerr(x,y,s=1):
    return (f'<path d="M{x} {y} q{-2*s:.0f} {-10*s:.0f} {2*s:.0f} {-16*s:.0f} q{-6*s:.0f} {-4*s:.0f} {-9*s:.0f} {-8*s:.0f} l{2*s:.0f} {-1*s:.0f} q{4*s:.0f} {4*s:.0f} {8*s:.0f} {6*s:.0f} q{3*s:.0f} {-5*s:.0f} {7*s:.0f} {-7*s:.0f} l{1*s:.0f} {2*s:.0f} q{-4*s:.0f} {3*s:.0f} {-5*s:.0f} {8*s:.0f} q{-2*s:.0f} {6*s:.0f} 0 {17*s:.0f}z" fill="var(--tronco)"/>'
            +f'<g fill="var(--copa-cerr)"><ellipse cx="{x-8*s:.0f}" cy="{y-25*s:.0f}" rx="{8*s:.0f}" ry="{5*s:.0f}"/><ellipse cx="{x+8*s:.0f}" cy="{y-28*s:.0f}" rx="{9*s:.0f}" ry="{5*s:.0f}"/><ellipse cx="{x+1*s:.0f}" cy="{y-31*s:.0f}" rx="{6*s:.0f}" ry="{4*s:.0f}"/></g>')
def tufo(x,y,s=1,cor='var(--capim)'):
    return f'<path d="M{x-6*s:.0f} {y} l{3*s:.0f} {-10*s:.0f} l{2*s:.0f} {7*s:.0f} l{2*s:.0f} {-12*s:.0f} l{2*s:.0f} {11*s:.0f} l{3*s:.0f} {-8*s:.0f} l{1*s:.0f} {10*s:.0f}z" fill="{cor}"/>'
def boi(x,y,s=1):
    return f'<use href="#boi" x="{x}" y="{y-25*s:.0f}" width="{40*s:.0f}" height="{25*s:.0f}"/>'
def cerca(x0,x1,y):
    p=''.join(f'<rect x="{x}" y="{y-12}" width="2.5" height="13" fill="var(--tronco)"/>' for x in range(x0,x1,16))
    return p+f'<rect x="{x0}" y="{y-9}" width="{x1-x0-14}" height="1.6" fill="var(--tronco)"/>'
def ceu(): return '<rect width="240" height="80" fill="var(--ceu)"/>'

base='''<symbol id="chama" viewBox="0 0 40 50"><path d="M3 50 C-1 34 11 28 9 11 C21 22 29 30 27 17 C38 30 41 41 37 50Z" fill="var(--r4)"/><path d="M9 50 C7 38 15 33 16 21 C24 31 31 36 31 50Z" fill="var(--r3)"/><path d="M16 50 C14 42 20 38 21 31 C26 39 29 44 27 50Z" fill="var(--r2)"/></symbol>
<symbol id="boi" viewBox="0 0 48 30"><path d="M7.6 10.4 Q4.8 13.6 5.4 20.4" stroke="var(--boi-sombra)" stroke-width="1.1" fill="none" stroke-linecap="round"/><ellipse cx="5.4" cy="21" rx="0.9" ry="1.7" fill="var(--boi-sombra)"/><g fill="var(--boi-sombra)"><path d="M10.6 18 h2.2 l-.2 8.8 h-1.8z"/><path d="M29.8 18 h2.2 l-.1 8.8 h-1.8z"/></g><g fill="var(--boi)"><path d="M7.2 10.8 Q7.4 7.8 11 7.6 L26.6 7.6 Q29 3.8 32.6 6.2 L38 8.6 L42.6 9.6 Q45 10.6 46 12.8 Q46.3 14.8 44.8 15.2 L41.6 14.9 Q39.6 16.4 37.8 18 Q36.6 19.2 34.6 19.2 Q22 20.4 11.2 19.2 Q7.6 19 7.2 15.6Z"/><path d="M14.4 18.4 h2.3 l-.2 8.4 h-1.8z"/><path d="M33.2 18 h2.3 l-.1 8.8 h-1.8z"/></g><g fill="var(--boi-sombra)"><path d="M41.4 10.4 Q38.6 11.2 37.8 13.6 Q40.2 12.8 42.2 11.4Z"/><path d="M41.8 9.7 Q42 7.4 43.4 6.8 Q42.9 8.6 43.1 9.9Z"/><rect x="10.4" y="26.6" width="2.4" height="1.1"/><rect x="14.3" y="26.6" width="2.4" height="1.1"/><rect x="29.6" y="26.6" width="2.4" height="1.1"/><rect x="33.1" y="26.6" width="2.4" height="1.1"/><circle cx="43.4" cy="11.8" r=".5"/></g></symbol>'''

V={}
V['floresta']=ceu()+sol(205,20)+fumaca(52,22)+''.join(copa(x,46,10,'var(--c-flor2)') for x in range(-4,250,22))+chama(30,62,.5)+chama(48,62,.6)+chama(66,62,.45)+''.join(copa(x+11,58,11) for x in range(80,250,24))+''.join(copa(x,60,9) for x in range(0,30,20))+f'<rect {L} y="64" width="240" height="16" fill="var(--chao-flor)"/>'
V['cerrado (savana)']=ceu()+sol(40,20)+morro(52,8,'var(--c-campo)',seed=1)+arv_cerr(150,58,.9)+arv_cerr(205,56,.8)+morro(62,6,'var(--c-cerr)',seed=2)+arv_cerr(118,72,1.1)+chama(40,70,.55)+chama(60,72,.65)+chama(80,70,.5)+fumaca(58,30)+''.join(tufo(x,78,.8,'var(--c-cerr2)') for x in (14,100,180,228))
V['pasto']=ceu()+sol(210,18)+morro(50,10,'var(--c-campo)',seed=3)+morro(60,6,'var(--c-pasto)',seed=4)+cerca(110,236,66)+boi(150,66,.9)+boi(190,68,.8)+chama(20,72,.55)+chama(42,74,.6)+chama(64,72,.5)+fumaca(40,32)
V['campo natural']=ceu()+sol(195,22,10)+morro(48,10,'var(--c-campo2)',seed=5)+morro(60,8,'var(--c-campo)',seed=6)+''.join(tufo(x,70+(x%3)*3,.9) for x in range(100,240,18))+chama(30,70,.6)+chama(52,72,.5)+fumaca(42,32)
V['campo alagado']=ceu()+sol(40,20)+morro(50,5,'var(--c-campo)',seed=8)+f'<rect {L} y="58" width="240" height="22" fill="var(--c-alag)"/>'+''.join(f'<rect x="{x}" y="{y}" width="{w}" height="2" rx="1" fill="var(--agua-brilho)"/>' for x,y,w in [(20,66,30),(70,72,40),(150,64,26),(190,74,34)])+f'<path {L} d="M120 62 Q150 52 190 60 Q170 66 120 62Z" fill="var(--c-campo2)"/>'+''.join(tufo(x,61,.7) for x in (130,145,160,175))+chama(140,58,.45)+chama(156,58,.55)+fumaca(155,26)
V['lavoura']=ceu()+sol(205,18)+morro(48,6,'var(--c-campo)',seed=9)+''.join(f'<path {L} d="M0 {y} L240 {y-6} V{y+4} L0 {y+10}Z" fill="{c}"/>' for y,c in [(54,'var(--c-lav)'),(62,'var(--c-lav2)'),(70,'var(--c-lav)'),(78,'var(--c-lav2)')])+'<g fill="var(--silo)"><rect x="176" y="30" width="14" height="24"/><path d="M176 30 q7-8 14 0z"/><rect x="194" y="38" width="10" height="16"/></g>'+chama(40,62,.5)+chama(58,62,.6)+fumaca(52,26)
V['mosaico de roça e pasto']=ceu()+sol(30,18)+morro(48,8,'var(--c-flor2)',seed=10)+''.join(f'<path {L} d="M{x} {y} l{w} -4 v14 l-{w} 4z" fill="{c}"/>' for x,y,w,c in [(0,56,70,'var(--c-pasto)'),(70,52,60,'var(--c-mos)'),(130,52,60,'var(--c-lav)'),(190,50,50,'var(--c-pasto)'),(0,70,90,'var(--c-mos)'),(90,66,80,'var(--c-pasto)'),(170,64,70,'var(--c-campo)')])+'<g><rect x="150" y="38" width="16" height="12" fill="var(--boi)"/><path d="M147 39 l11-9 l11 9z" fill="var(--r3)"/></g>'+chama(90,62,.5)+chama(106,62,.55)+fumaca(100,26)
V['outros']=V['campo natural']

s=['<svg width="0" height="0" style="position:absolute" aria-hidden="true">',base]
slug={'floresta':'flor','cerrado (savana)':'cerr','pasto':'pasto','campo natural':'campo','campo alagado':'alag','lavoura':'lav','mosaico de roça e pasto':'mos','outros':'out'}
for k,v in V.items(): s.append(f'<symbol id="v-{slug[k]}" viewBox="0 0 240 80" preserveAspectRatio="xMidYMax slice">{v}</symbol>')
# capa: panorama 960x200 juntando floresta, cerrado, pasto e várzea
def tr(sym,x,w=240): return f'<use href="#v-{sym}" x="{x}" y="0" width="{w}" height="80"/>'
cap=('<symbol id="capa" viewBox="0 0 960 200" preserveAspectRatio="xMidYMax slice">'
 '<rect width="960" height="200" fill="var(--ceu)"/>'+sol(760,52,26)+
 fumaca(330,70,2.2,.75)+fumaca(560,60,1.6,.6)+
 morro(120,22,'var(--c-campo2)',w=960,seed=11)+
 morro(140,14,'var(--c-campo)',w=960,seed=12)+
 ''.join(copa(x,122,18,'var(--c-flor2)') for x in range(-10,240,30))+''.join(copa(x,146,20) for x in range(0,230,36))+
 arv_cerr(300,150,1.6)+arv_cerr(380,146,1.3)+arv_cerr(440,152,1.5)+
 morro(162,10,'var(--c-pasto)',w=960,seed=13)+cerca(520,700,176)+boi(560,176,1.4)+boi(630,180,1.2)+
 f'<path {L} d="M700 170 Q800 150 960 160 V200 H700Z" fill="var(--c-alag)"/>'+''.join(f'<rect x="{x}" y="{y}" width="{w}" height="3" rx="1.5" fill="var(--agua-brilho)"/>' for x,y,w in [(740,180,40),(820,188,50),(900,176,30)])+
 ''.join(tufo(x,172,1.2) for x in (720,760,860,930))+
 chama(230,168,1.1)+chama(262,172,1.4)+chama(300,170,1.2)+chama(338,174,1.5)+chama(380,172,1.1)+chama(470,176,.9)+
 f'<path {L} d="M0 178 Q240 168 480 182 T960 184 V200 H0Z" fill="var(--c-cerr)"/>'
 '</symbol>')
s.append(cap); s.append('</svg>')
pathlib.Path(__file__).resolve().parent.parent.joinpath('diagramacao/ilustracoes_sprite.svg.html').write_text('\n'.join(s),encoding='utf-8')
print('ok')
