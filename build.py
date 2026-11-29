import json, re, html, os, shutil, urllib.request, hashlib, sys
from bs4 import BeautifulSoup
ROOT='/home/user/federica-site'; API=ROOT+'/capture/api'; OUT=ROOT+'/site'
SITE='https://federicastabile.it'
TAGLINE=['Dharma','Guarigione','Divino Femminile']   # PLACEHOLDER: swap for the 3-word tagline
VIRIDIAN_URL='https://viridiansuite.com'              # PLACEHOLDER: swap for the real Viridian site
IUBENDA='https://www.iubenda.com/privacy-policy/80516664'
pages=json.load(open(API+'/wp-pages.json')); posts=json.load(open(API+'/wp-posts.json'))
media={m['id']:m for m in json.load(open(API+'/wp-media.json'))}
os.makedirs(OUT+'/img',exist_ok=True)
imgmap={}
def local_img(url):
    if not url.startswith('http'): return url
    if url in imgmap: return imgmap[url]
    name=os.path.basename(url.split('?')[0]); name=re.sub(r'[^\w.\-]','_',name)
    dst=OUT+'/img/'+name
    if not os.path.exists(dst):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
            open(dst,'wb').write(urllib.request.urlopen(req,timeout=60).read())
        except Exception as e:
            print('IMG FAIL',url,e,file=sys.stderr); imgmap[url]=url; return url
    imgmap[url]='/img/'+name; return imgmap[url]
def txt(s): return html.unescape(re.sub('<[^>]+>','',s or '')).strip()
SKIP={'mio-account','pagamento','negozio','insegnante-e-guida-spirituale-dharma-guarigione-sacerdotessa-femminile'}
def clean(content):
    soup=BeautifulSoup(content,'html.parser'); out=[]; seen=set()
    for el in soup.find_all(['h1','h2','h3','h4','h5','h6','p','ul','ol','blockquote','img','iframe']):
        if any(id(p) in seen for p in el.parents): continue
        if el.find_parent(['form','svg','nav']): continue
        if el.name=='img' and el.find_parent('a',href=re.compile('iloveimg')): continue
        if el.name=='img':
            src=el.get('data-src') or el.get('src') or ''
            if not src or 'iloveimg' in src or 'icon' in src.lower() or src.startswith('data:'): continue
            if el.find_parent('a') and False: pass
            out.append(f'<figure><img src="{local_img(src)}" alt="{html.escape(el.get("alt") or "")}" loading="lazy"></figure>'); continue
        if el.name=='iframe':
            s=el.get('src') or el.get('data-src') or ''
            if 'youtube' in s or 'youtu.be' in s or 'vimeo' in s: out.append(f'<div class="video"><iframe src="{s}" loading="lazy" allowfullscreen title="Video"></iframe></div>')
            continue
        seen.add(id(el))
        for a in el.find_all('a'):
            h=a.get('href','')
            if h.startswith(SITE): a['href']=h[len(SITE):] or '/'
        for i in el.find_all('img'):
            src=i.get('data-src') or i.get('src'); 
            if src: i['src']=local_img(src); i['loading']='lazy'
            for k in ('srcset','sizes','data-src','width','height'): i.attrs.pop(k,None)
        if not txt(str(el)) and not el.find('img'): continue
        for t in el.find_all(True):
            for k in [k for k in t.attrs if k not in ('href','src','alt','target','rel','loading')]: del t.attrs[k]
        el.attrs={k:v for k,v in el.attrs.items() if k in ('href','src','alt')}
        out.append(str(el))
    return '\n'.join(out)
NAV=[('/','Home'),('/elementor-3345/','Su di me'),('/mentorship-privata/','Mentorship 1:1'),('/vajra-la-scuola-misterica/','Scuola Misterica'),('/blog/','Blog'),('/contatta-federica-stabile/','Contatti')]
def splash():
    words=''.join('<span class="w" style="--d:%ss">%s</span>'%(k*1.5,w) for k,w in enumerate(TAGLINE))
    return SPLASH_HTML.replace('@@WORDS@@',words)
SPLASH_HTML='''<div id="splash" aria-hidden="true"><div class="s-words">@@WORDS@@</div><span class="s-line"></span>
<div class="s-brand"><img src="/img/logo.jpeg" alt="" width="110" height="110"><p>Federica Stabile</p></div><button type="button" id="skip">Salta</button></div>
<script>(function(){var d=document.getElementById("splash"),h=document.documentElement;function end(){h.classList.remove("splash-on");if(d)d.remove();document.body.style.overflow=""}
if(!h.classList.contains("splash-on")){if(d)d.remove();return}document.body.style.overflow="hidden";
try{sessionStorage.setItem("splashSeen","1")}catch(e){}
var t=setTimeout(end,7600);document.getElementById("skip").onclick=d.onclick=function(){clearTimeout(t);end()}})();</script>'''
SPLASH_HEAD='<script>try{if(!sessionStorage.getItem("splashSeen")&&!matchMedia("(prefers-reduced-motion:reduce)").matches)document.documentElement.classList.add("splash-on")}catch(e){}</script>'
CSSV=hashlib.md5(open(OUT+'/style.css','rb').read()).hexdigest()[:8]
def layout(title,desc,path,body,og=None,hero=False):
    nav=''.join(f'<a href="{h}"{" aria-current=page" if h==path else ""}>{l}</a>' for h,l in NAV)
    og=og or SITE+'/img/IMG_1549-scaled.jpeg'
    return f'''<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}{path}"><meta property="og:type" content="website"><meta property="og:locale" content="it_IT"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/logo.jpeg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,wght@0,400;0,500;1,400&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css?v={CSSV}">{SPLASH_HEAD if hero else ""}</head><body>{splash() if hero else ""}
<header class="site-header"><a class="brand" href="/"><img src="/img/logo.jpeg" alt="" width="44" height="44"><span>Federica Stabile</span></a>
<input type="checkbox" id="mt" class="mt"><label for="mt" class="burger" aria-label="Menu"><span></span></label>
<nav>{nav}</nav></header>
<main class="{'home' if hero else 'page'}">{body}</main>
<footer class="site-footer"><div class="foot"><div class="contact"><a href="tel:+393518268644">351.826.86.44</a><i>·</i><a href="mailto:info@federicastabile.it">info@federicastabile.it</a><i>·</i><span>Milano</span></div>
<div class="social"><a href="https://www.youtube.com/channel/UCXi25UgjM4b115zNpuy3CMg" rel="noopener" aria-label="YouTube"><svg width="22" height="22" viewBox="0 0 24 24"><rect x="1.5" y="4.5" width="21" height="15" rx="4.5" fill="currentColor"/><path d="M10 9l5 3-5 3z" fill="#1d1a16"/></svg></a>
<a href="https://www.instagram.com/festasidivina/" rel="noopener" aria-label="Instagram"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor" stroke="none"/></svg></a>
<a href="https://www.facebook.com/ignitemagic/" rel="noopener" aria-label="Facebook"><svg width="22" height="22" viewBox="0 0 24 24"><path fill="currentColor" d="M14 8V6.5c0-.7.3-1 1-1h2.5V2H14.6C11.700 2 10 3.700 10 6.300V8H7.500v3.600H10V22h4V11.600h3l.5-3.600z"/></svg></a></div></div>
<p class="legal">© 2025 Federica Stabile – 20124 Milano (MI), P. IVA 12188330968 · <a href="/cookies-policy/">Cookie Policy</a> · <a href="{IUBENDA}" rel="noopener">Privacy Policy</a></p></footer>
<div class="viridian"><a href="{VIRIDIAN_URL}" rel="noopener">Empowered by Viridian</a></div></body></html>'''
def write(path,content):
    d=OUT+path; os.makedirs(d,exist_ok=True); open(d+'/index.html','w',encoding='utf8').write(content)
def meta(x):
    y=x.get('yoast_head_json') or {}
    t=y.get('title') or txt(x['title']['rendered'])+' – Federica Stabile'
    d=y.get('description') or txt(x['excerpt']['rendered'])[:155] or 'Federica Stabile – Insegnante e Guida Spirituale a Milano.'
    return t,d
# logo + hero
for u,n in [(SITE+'/wp-content/uploads/2020/01/logo_oro_federica_stabile_yoga.jpeg','logo.jpeg')]:
    try:
        open(OUT+'/img/'+n,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read())
    except Exception as e: print('logo fail',e)
shutil.copy(ROOT+'/capture/media/IMG_1549-scaled.jpeg',OUT+'/img/IMG_1549-scaled.jpeg')
# pages
for x in pages:
    s=x['slug']
    if s in SKIP: continue
    t,d=meta(x); title=txt(x['title']['rendered'])
    body=f'<article class="prose"><h1>{html.escape(title)}</h1>{clean(x["content"]["rendered"])}</article>'
    if s=='contatta-federica-stabile':
        body=f'<article class="prose center"><h1>Contatti</h1><p>Scrivimi o chiamami: sarò felice di risponderti.</p><p><a class="btn" href="mailto:info@federicastabile.it">info@federicastabile.it</a> <a class="btn ghost" href="tel:+393518268644">351.826.86.44</a></p><p>Milano (MI)</p></article>'
    write(f'/{s}',layout(t,d,f'/{s}/',body))
# posts
plist=[]
for x in posts:
    s=x['slug']; t,d=meta(x); title=txt(x['title']['rendered']); date=x['date'][:10]
    fm=media.get(x.get('featured_media')); fimg=local_img(fm['source_url']) if fm else None
    body=f'<article class="prose"><p class="eyebrow">{date}</p><h1>{html.escape(title)}</h1>{"<figure><img src=%s alt=''></figure>"%fimg if fimg else ""}{clean(x["content"]["rendered"])}<p><a href="/blog/">← Tutti gli articoli</a></p></article>'
    write(f'/{s}',layout(t,d,f'/{s}/',body))
    plist.append((date,s,title,fimg,(txt(x['excerpt']['rendered']) or '')[:160]))
plist.sort(reverse=True)
cards=''.join(f'<a class="card" href="/{s}/">{"<img src=%s alt='' loading=lazy>"%f if f else ""}<div><span class="eyebrow">{d}</span><h3>{html.escape(t)}</h3><p>{html.escape(e)}</p></div></a>' for d,s,t,f,e in plist)
write('/blog',layout('Blog – Federica Stabile','Articoli, riflessioni e racconti di Federica Stabile: yoga, consapevolezza, relazioni e Divino Femminile.','/blog/',f'<section class="prose"><h1>Blog</h1></section><section class="cards">{cards}</section>'))
# home
side=[('/mentorship-privata/','Mentorship 1:1','Un percorso privato di accompagnamento e guarigione.'),('/vajra-la-scuola-misterica/','Scuola Misterica','Insegnamenti, pratica e cammino iniziatico.'),('/elementor-3345/','Su di me','La storia di Federica e di questo viaggio eroico.')]
TILEIMG=['mentorship','scuola','sudime']
tiles=''.join(f'<a class="tile" href="{h}" style="background-image:url(/img/tiles/{TILEIMG[k]}.jpg)"><h3>{t}</h3><p>{d}</p><span>Scopri →</span></a>' for k,(h,t,d) in enumerate(side))
latest=''.join(f'<a class="card" href="/{s}/">{"<img src=%s alt='' loading=lazy>"%f if f else ""}<div><span class="eyebrow">{d}</span><h3>{html.escape(t)}</h3></div></a>' for d,s,t,f,e in plist[:3])
tag=' '.join(f'<span>{w}{" <i>·</i>" if k<len(TAGLINE)-1 else ""}</span>' for k,w in enumerate(TAGLINE))
home=f'''<section class="hero"><div class="hero-text"><img class="sun" src="/img/logo.jpeg" alt="Logo Federica Stabile" width="120" height="120"><p class="eyebrow">Federica Stabile</p><h1>{tag}</h1><span class="rule"></span><p class="lead">Ciao e benvenuta nel mio mondo! Sono qui per supportare la guarigione di chi è venuto a giocare un ruolo significativo nell’evoluzione dell’umanità in questo tempo straordinario di trasformazione.</p><p><a class="btn" href="/elementor-3345/">La mia storia</a> <a class="btn ghost" href="/mentorship-privata/">Mentorship 1:1</a></p></div>
<div class="hero-img"><img src="/img/IMG_1549-scaled.jpeg" alt="Federica Stabile" fetchpriority="high"></div></section>
<section class="intro prose"><p>Questo servizio verso il Divino è un sentiero iniziato per me migliaia di anni fa. Se sei curiosa, ti racconto come è iniziato questo viaggio eroico in questa vita.</p></section>
<section class="tiles">{tiles}</section><section class="cards-wrap"><h2>Dal blog</h2><div class="cards">{latest}</div></section>'''
t,d='Federica Stabile - Corsi e Ritiri di Yoga','Insegnante e Guida Spirituale. Dharma. Guarigione. Sacerdotessa. Divino Femminile.'
write('',layout(t,d,'/',home,hero=True)) if False else open(OUT+'/index.html','w',encoding='utf8').write(layout(t,d,'/',home,hero=True))
# sitemap/robots
urls=['/']+['/blog/']+[f'/{x["slug"]}/' for x in pages if x['slug'] not in SKIP]+[f'/{s}/' for _,s,*_ in plist]
open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls)+'</urlset>')
open(OUT+'/robots.txt','w').write(f'User-agent: *\nDisallow:\nSitemap: {SITE}/sitemap.xml\n')
open(OUT+'/CNAME','w').write('federicastabile.it\n')
open(OUT+'/404.html','w',encoding='utf8').write(layout('Pagina non trovata','Pagina non trovata','/404',f'<article class="prose"><h1>Pagina non trovata</h1><p><a href="/">Torna alla home</a></p></article>'))
print('pages built',len(urls))
