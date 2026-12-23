"""Generează site-ul static din data/*.json.
Folosire: python3 build.py https://adresa-site-ului
"""
import html, json, pathlib, re, shutil, sys, unicodedata
from urllib.parse import urlparse

BASE = (sys.argv[1] if len(sys.argv) > 1 else "").rstrip("/")
ROOT = urlparse(BASE).path.rstrip("/") if BASE else ""
OUT = pathlib.Path("site")
VERIFY = "RR5wzxcfvOfbp7H8U9NzdB6QViwRUws_CVDc5lX-mXw"
COUNT = '<script data-goatcounter="https://ulise197.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
e = lambda s: html.escape(str(s), quote=True)

EN = dict(nm="What the world asks", src="Sources", nosrc="General knowledge, no source linked", chk="Last checked", more="More answers", alw="Common questions", det="Read more", ph="Type your question", go="Search", cl="Show all", hit="Answers found", no="No answer here yet for", web="Search Google", ctry="Country", ai="Written with the help of AI. Check the linked source.")
L = {
 "us": dict(EN, l="en-US", n="USA", h="What do you want to know?", d="Short answers on real estate, cars and machinery in the United States.", tp=["Real estate", "Cars", "Machinery"], sl=["real-estate", "cars", "machinery"]),
 "gb": dict(EN, l="en-GB", n="UK", h="What do you want to know?", d="Short answers on property, cars and machinery in the UK.", tp=["Property", "Cars", "Machinery"], sl=["property", "cars", "machinery"]),
 "de": dict(l="de-DE", n="Deutschland", nm="Was die Welt fragt", h="Was möchten Sie wissen?", d="Kurze Antworten zu Immobilien, Autos und Baumaschinen in Deutschland.", tp=["Immobilien", "Autos", "Baumaschinen"], sl=["immobilien", "autos", "baumaschinen"], src="Quellen", nosrc="Allgemeinwissen, ohne Quellenlink", chk="Zuletzt geprüft", more="Weitere Antworten", alw="Häufige Fragen", det="Mehr lesen", ph="Ihre Frage eingeben", go="Suchen", cl="Alle anzeigen", hit="Gefundene Antworten", no="Noch keine Antwort zu", web="Bei Google suchen", ctry="Land", ai="Mit Hilfe von KI erstellt. Bitte die verlinkte Quelle prüfen."),
 "fr": dict(l="fr-FR", n="France", nm="Ce que le monde demande", h="Que voulez-vous savoir ?", d="Des réponses courtes sur l’immobilier, les voitures et les engins en France.", tp=["Immobilier", "Voitures", "Engins"], sl=["immobilier", "voitures", "engins"], src="Sources", nosrc="Culture générale, sans lien de source", chk="Dernière vérification", more="Autres réponses", alw="Questions fréquentes", det="Lire la suite", ph="Votre question", go="Chercher", cl="Tout afficher", hit="Réponses trouvées", no="Pas encore de réponse pour", web="Chercher sur Google", ctry="Pays", ai="Rédigé avec l’aide de l’IA. Vérifiez la source indiquée."),
 "ro": dict(l="ro-RO", n="România", nm="Ce întreabă lumea", h="Ce vrei să afli?", d="Răspunsuri scurte despre imobiliare, mașini și utilaje în România.", tp=["Imobiliare", "Mașini", "Utilaje"], sl=["imobiliare", "masini", "utilaje"], src="Surse", nosrc="Cunoștințe generale, fără link la sursă", chk="Verificat ultima dată", more="Alte răspunsuri", alw="Întrebări frecvente", det="Citește mai mult", ph="Scrie întrebarea ta", go="Caută", cl="Arată tot", hit="Răspunsuri găsite", no="Încă nu există răspuns pentru", web="Caută pe Google", ctry="Țara", ai="Texte realizate cu ajutorul AI. Verifică sursa indicată."),
 "md": dict(l="ru-MD", n="Молдова", nm="Что спрашивает мир", h="Что вы хотите узнать?", d="Короткие ответы о недвижимости, авто и спецтехнике в Молдове.", tp=["Недвижимость", "Авто", "Спецтехника"], sl=["nedvizhimost", "avto", "spetstekhnika"], src="Источники", nosrc="Общие знания, без ссылки на источник", chk="Проверено", more="Другие ответы", alw="Частые вопросы", det="Подробнее", ph="Ваш вопрос", go="Найти", cl="Показать все", hit="Найдено ответов", no="Пока нет ответа на", web="Искать в Google", ctry="Страна", ai="Подготовлено с помощью ИИ. Проверяйте указанный источник."),
}
MON = {"en-US": "January February March April May June July August September October November December",
 "de-DE": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
 "fr-FR": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre",
 "ru-MD": "января февраля марта апреля мая июня июля августа сентября октября ноября декабря",
 "ro-RO": "ianuarie februarie martie aprilie mai iunie iulie august septembrie octombrie noiembrie decembrie"}
MON["en-GB"] = MON["en-US"]
def day(s, l):
    y, m, d = map(int, s.split("-")); n = MON[l].split()[m - 1]
    return f"{n} {d}, {y}" if l == "en-US" else f"{d}. {n} {y}" if l == "de-DE" else f"{d} {n} {y}"

TOPICS = ["home", "car", "machine"]
CH = {"de": "Land auswählen", "fr": "Choisissez votre pays", "ro": "Alege țara", "md": "Выберите страну"}
ans = [r for g in L for r in json.load(open(f"data/{g}.json", encoding="utf-8"))]

RU = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", "a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch  y  e yu ya".split(" ")))
def slug(s):
    s = "".join(RU.get(c, c) for c in s.lower().replace("ß", "ss"))
    s = unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70].rstrip("-")

# Pagină proprie doar pentru răspunsurile permanente care au surse.
own = {r["id"]: f"/{r['geo']}/{L[r['geo']]['sl'][TOPICS.index(r['topic'])]}/{slug(r['q'])}/"
       for r in ans if r.get("topic") and r.get("src")}
assert len(set(own.values())) == len(own)

CSS = """:root{color-scheme:light dark;--bg:#fff;--ink:#16140c;--soft:#5d584a;--line:#16140c;--y:#ffd60a;--k:#16140c}
@media(prefers-color-scheme:dark){:root{--bg:#1c1a14;--ink:#f6f2e4;--soft:#bdb6a0;--line:#5a5442;--y:#f2c800}}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:inherit}h1,h2,h3,p{margin:0;text-wrap:pretty}.w{max-width:1120px;margin:auto;padding:0 18px}
:focus-visible{outline:3px solid #c8102e;outline-offset:2px}
header,footer{background:var(--y);color:var(--k)}header{padding:12px 0 26px}footer{padding:12px 0;font-size:12px}
.nm{display:inline-block;padding:10px 0;font-size:19px;font-weight:800;text-decoration:none}
.geo{display:flex;flex-wrap:wrap;margin:0 -7px}.geo a{padding:10px 7px;font-weight:600;font-size:clamp(14px,3.8vw,17px);text-decoration:none}
.geo a[aria-current]{background:var(--k);color:#ffd60a}
@media(min-width:600px){.geo{margin:0 -12px}.geo a{padding:10px 12px}}
h1{font-size:clamp(32px,7vw,50px);line-height:1.08;font-weight:800}
header h1{margin:22px 0 6px}form{display:flex;max-width:720px;margin-top:18px}
input{flex:1;height:56px;border:3px solid var(--k);border-right:0;background:#fff;color:#16140c;padding:0 14px;font:inherit;font-size:18px;border-radius:0;-webkit-appearance:none}input::placeholder{color:#5d584a}
form button,.tp a{background:var(--k);color:#ffd60a;border:0;font:inherit;font-weight:700;cursor:pointer;border-radius:0}form button{padding:0 18px}
.tp{display:flex;gap:6px;max-width:720px;margin-top:10px}.tp a{flex:1 1 auto;display:flex;align-items:center;justify-content:center;min-height:54px;padding:6px;text-align:center;text-decoration:none;font-size:clamp(14px,3.9vw,18px)}
.tp a[aria-current]{background:#fff;color:#16140c;box-shadow:inset 0 0 0 3px #16140c}
main{padding-bottom:44px}h2{font-size:clamp(26px,5vw,34px);line-height:1.15;margin:38px 0 14px}h2 a{text-decoration:none}
.list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:0 40px}
article{border-top:3px solid var(--line);padding:14px 0 24px}h3{font-size:21px;line-height:1.25;margin-bottom:8px}h3 a{text-decoration:none}h3 a:hover{text-decoration:underline}
.m{margin-top:8px;color:var(--soft)}.s{margin-top:10px;font-size:15px;color:var(--soft)}.det{display:inline-block;margin-top:6px;padding:8px 0;font-weight:700}
.one h1{margin:30px 0 18px;font-size:clamp(30px,6vw,46px)}.one{max-width:760px}.a{font-size:21px;font-weight:700;margin-bottom:12px}
#res{font-size:19px;margin-top:30px}#res a{font-weight:700}[hidden]{display:none!important}
.home{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:0 40px;padding-top:26px}.home section{border-bottom:3px solid var(--line);padding:18px 0 24px}.home h2{margin:0;font-size:30px}.home .tp a{background:var(--y);color:var(--k)}"""

JS = """{const T=__T__,q=document.getElementById('q'),R=document.getElementById('res'),A=[...document.querySelectorAll('article')],S=[...document.querySelectorAll('section')];
const f=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,''),X=A.map(a=>[f(a.querySelector('h3').textContent),f(a.textContent)]);
const run=()=>{const v=q.value.trim(),w=f(v).split(/[^\\p{L}\\p{N}]+/u).filter(x=>x.length>1).map(x=>x.length>5?x.slice(0,Math.max(5,x.length-2)):x),min=Math.max(1,w.length*1.2);let n=0;
A.forEach((a,i)=>{const s=w.reduce((t,x)=>t+(X[i][0].includes(x)?3:X[i][1].includes(x)?1:0),0),ok=!w.length||s>=min;a.hidden=!ok;n+=ok});
S.forEach(s=>s.hidden=![...s.querySelectorAll('article')].some(a=>!a.hidden));R.hidden=!w.length;R.textContent='';if(!w.length)return;
R.append(n?T.hit+': '+n+'. ':T.no+' \\u201c'+v+'\\u201d. ');const l=document.createElement('a');if(n){l.href='.';l.textContent=T.cl}else{l.href='https://www.google.com/search?q='+encodeURIComponent(v);l.textContent=T.web}R.append(l)};
q.addEventListener('input',run);q.form.addEventListener('submit',x=>{x.preventDefault();run();q.blur();R.scrollIntoView({block:'start'})});
const p=new URLSearchParams(location.search).get('q');if(p){q.value=p;run()}}"""

pages = []
def page(path, geo, title, desc, body, lastmod, cur=None, front=False, ld=None):
    url = BASE + path
    t = L.get(geo, L["us"])
    nav = "".join(f'<a href="{ROOT}/{k}/" lang="{v["l"]}"{" aria-current=true" if k == geo else ""}>{e(v["n"])}</a>' for k, v in L.items())
    top = f'<a class="nm" href="{ROOT}/{geo + "/" if geo else ""}">{e(t["nm"])}</a><nav class="geo" aria-label="{e(t["ctry"])}">{nav}</nav>'
    if not geo: top = '<h1 style="margin-top:18px">What the world asks</h1><p style="font-size:19px">Choose your country</p>'
    if front: top += f'<h1>{e(t["h"])}</h1><p>{e(t["d"])}</p>'
    if geo:
        top += (f'<form action="{ROOT}/{geo}/" role="search"><input id="q" name="q" type="search" placeholder="{e(t["ph"])}" aria-label="{e(t["ph"])}" autocomplete="off"><button>{e(t["go"])}</button></form>'
                '<nav class="tp">' + "".join(f'<a href="{ROOT}/{geo}/{t["sl"][i]}/"{" aria-current=true" if cur == i else ""}>{e(t["tp"][i])}</a>' for i in range(3)) + "</nav>")
    head = f'<link rel="canonical" href="{e(url)}"><meta property="og:url" content="{e(url)}">' if BASE else ""
    if ld: head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    js = "<script>" + JS.replace("__T__", json.dumps({k: t[k] for k in ("hit", "no", "cl", "web")}, ensure_ascii=False)) + "</script>" if front else ""
    f = OUT / path.strip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"""<!DOCTYPE html>
<html lang="{t['l'] if geo else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta name="google-site-verification" content="{VERIFY}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{head}<style>{CSS}</style></head>
<body><header><div class="w">{top}</div></header>
<main class="w">{body}</main>
<footer><p class="w">{e(t["ai"])}</p></footer>{js}{COUNT}</body></html>""", encoding="utf-8")
    pages.append((url, lastmod))

def srcs(r):
    t = L[r["geo"]]
    if not r.get("src"): return e(t["nosrc"])
    return e(t["src"]) + ": " + ", ".join(f'<a href="{e(u)}" rel="noopener">{e(n)}</a>' for n, u in r["src"])

def card(r):
    t = L[r["geo"]]
    if r["id"] in own:
        u = ROOT + own[r["id"]]
        return f'<article><h3><a href="{u}">{e(r["q"])}</a></h3><p>{e(r["a"])}</p><a class="det" href="{u}" aria-label="{e(t["det"])}: {e(r["q"])}">{e(t["det"])}</a></article>'
    return f'<article><h3>{e(r["q"])}</h3><p>{e(r["a"])}</p><p class="m">{e(r.get("more", ""))}</p><p class="s">{srcs(r)}</p></article>'
cards = lambda rs: '<div class="list">' + "".join(map(card, rs)) + "</div>"

shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
if pathlib.Path("static").is_dir(): shutil.copytree("static", OUT, dirs_exist_ok=True)
upd = max(r["date"] for r in ans)

for g, t in L.items():
    mine = [r for r in ans if r["geo"] == g]
    body = '<p id="res" role="status" hidden></p>'
    for i, k in enumerate(TOPICS):
        rs = [r for r in mine if r.get("topic") == k]
        hub = f"/{g}/{t['sl'][i]}/"
        body += f'<section><h2><a href="{ROOT}{hub}">{e(t["tp"][i])}</a></h2>{cards(rs)}</section>'
        page(hub, g, f"{t['tp'][i]} – {t['n']} | {t['nm']}", " ".join(r["q"] for r in rs)[:155],
             f'<h1 style="margin:30px 0 20px">{e(t["tp"][i])}</h1>{cards(rs)}', max(r["date"] for r in rs), i)
        for r in rs:
            if r["id"] not in own: continue
            others = ([x for x in rs if x is not r] + [x for x in mine if x.get("topic") and x["topic"] != k])[:6]
            ld = {"@context": "https://schema.org", "@type": "Article", "headline": r["q"], "description": r["a"],
                  "inLanguage": t["l"], "dateModified": r["date"], "author": {"@type": "Organization", "name": t["nm"]},
                  "citation": [s[1] for s in r["src"]]}
            if BASE: ld["mainEntityOfPage"] = BASE + own[r["id"]]
            page(own[r["id"]], g, f"{r['q']} | {t['nm']}", r["a"][:158],
                 f'<div class="one"><h1>{e(r["q"])}</h1><p class="a">{e(r["a"])}</p><p>{e(r["more"])}</p>'
                 f'<p class="s">{srcs(r)}<br>{e(t["chk"])}: <time datetime="{r["date"]}">{day(r["date"], t["l"])}</time></p></div>'
                 f'<h2>{e(t["more"])}</h2>{cards(others)}', r["date"], i, ld=ld)
    rs = [r for r in mine if not r.get("topic")]
    if rs: body += f'<section><h2>{e(t["alw"])}</h2>{cards(rs)}</section>'
    page(f"/{g}/", g, f"{t['nm']} – {t['n']}", t["d"], body, upd, front=True)

page("/", "", L["us"]["nm"], "Short answers on real estate, cars and machinery for the US, UK, Germany, France, Romania and Moldova.",
     '<div class="home">' + "".join(
         f'<section lang="{t["l"]}" data-g="{g}" data-nm="{e(t["nm"])}" data-c="{CH.get(g, "Choose your country")}"><h2><a href="{ROOT}/{g}/">{e(t["n"])}</a></h2><p>{e(t["h"])}</p><nav class="tp">'
         + "".join(f'<a href="{ROOT}/{g}/{t["sl"][i]}/">{e(t["tp"][i])}</a>' for i in range(3)) + "</nav></section>" for g, t in L.items()) + '''</div><script>{const l=(navigator.language||"").toLowerCase(),s=l=="en-gb"?"gb":l.slice(0,2)=="ru"?"md":l.slice(0,2)=="en"?"us":l.slice(0,2),n=document.querySelector('[data-g="'+s+'"]');if(n){n.parentNode.prepend(n);document.querySelector("h1").textContent=n.dataset.nm;document.querySelector("header p").textContent=n.dataset.c;document.documentElement.lang=n.lang}}</script>''', upd)

if BASE:
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{e(u)}</loc><lastmod>{m}</lastmod></url>\n" for u, m in pages) + "</urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n" + (f"Sitemap: {BASE}/sitemap.xml\n" if BASE else ""), encoding="utf-8")
(OUT / ".nojekyll").write_text("")
print(len(pages), "pagini,", len(own), "cu întrebare proprie")
