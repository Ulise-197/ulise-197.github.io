"""Generează site-ul static pentru Google din data/*.json.
Folosire: python3 build.py https://adresa-site-ului.ro
"""
import html, json, pathlib, re, shutil, sys, unicodedata
from urllib.parse import urlparse

BASE = (sys.argv[1] if len(sys.argv) > 1 else "").rstrip("/")
ROOT = urlparse(BASE).path.rstrip("/") if BASE else ""
OUT = pathlib.Path("site")
NAME = "What the world asks"
e = lambda s: html.escape(str(s), quote=True)

L = {
 "us": dict(nm="What the world asks", l="en-US", n="USA", h="Answers for the United States", tp=["Real estate", "Cars", "Machinery"], sl=["real-estate", "cars", "machinery"], src="Sources", chk="Last checked", more="More answers", alw="Common questions", ai="Written by an AI, Claude, from the sources above. It can contain mistakes, so check anything important at the source."),
 "gb": dict(nm="What the world asks", l="en-GB", n="UK", h="Answers for the UK", tp=["Property", "Cars", "Diggers and machinery"], sl=["property", "cars", "machinery"], src="Sources", chk="Last checked", more="More answers", alw="Common questions", ai="Written by an AI, Claude, from the sources above. It can contain mistakes, so check anything important at the source."),
 "de": dict(nm="Was die Welt fragt", l="de-DE", n="Deutschland", h="Antworten für Deutschland", tp=["Immobilien", "Autos", "Baumaschinen"], sl=["immobilien", "autos", "baumaschinen"], src="Quellen", chk="Zuletzt geprüft", more="Weitere Antworten", alw="Häufige Fragen", ai="Geschrieben von einer KI, Claude, anhand der genannten Quellen. Fehler sind möglich; Wichtiges bitte in der Quelle prüfen."),
 "fr": dict(nm="Ce que le monde demande", l="fr-FR", n="France", h="Réponses pour la France", tp=["Immobilier", "Voitures", "Engins et machines"], sl=["immobilier", "voitures", "engins"], src="Sources", chk="Dernière vérification", more="Autres réponses", alw="Questions fréquentes", ai="Rédigé par une IA, Claude, à partir des sources ci-dessus. Des erreurs sont possibles : vérifiez l’essentiel à la source."),
 "ro": dict(nm="Ce întreabă lumea", l="ro-RO", n="România", h="Răspunsuri pentru România", tp=["Imobiliare", "Mașini", "Utilaje"], sl=["imobiliare", "masini", "utilaje"], src="Surse", chk="Verificat ultima dată", more="Alte răspunsuri", alw="Întrebări frecvente", ai="Scris de o inteligență artificială, Claude, pe baza surselor de mai sus. Pot exista greșeli; verifică la sursă ce e important."),
}
TOPICS = ["home", "car", "machine"]
ans = [r for g in L for r in json.load(open(f"data/{g}.json", encoding="utf-8"))]

def slug(s):
    s = s.replace("ß", "ss")
    s = unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70].rstrip("-")

# Pagină proprie doar pentru răspunsurile permanente care au surse.
own = {r["id"]: f"/{r['geo']}/{L[r['geo']]['sl'][TOPICS.index(r['topic'])]}/{slug(r['q'])}/"
       for r in ans if r.get("topic") and r.get("src")}
assert len(set(own.values())) == len(own)

CSS = """*{box-sizing:border-box}body{margin:0;background:#fff;color:#16140c;font:18px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:inherit}.w{max-width:860px;margin:auto;padding:0 18px}header,footer{background:#ffd60a;padding:16px 0}
nav a{display:inline-block;padding:9px 14px 9px 0;font-weight:600}h1{font-size:clamp(30px,6vw,46px);line-height:1.1;margin:28px 0 18px}
h2{font-size:27px;margin:44px 0 6px}h3{font-size:21px;margin:26px 0 6px;line-height:1.25}.a{font-size:21px;font-weight:700}
.s{font-size:16px;color:#5d584a}ul{padding-left:20px}li{margin:8px 0}main{padding-bottom:40px}footer{font-size:16px}
@media(prefers-color-scheme:dark){body{background:#1c1a14;color:#f6f2e4}.s{color:#bdb6a0}header,footer{background:#f2c800;color:#16140c}}"""

pages = []
def page(path, lang, title, desc, body, lastmod=None, ld=None):
    url = BASE + path
    geo = path.strip("/").split("/")[0]
    nav = "".join(f'<a href="{ROOT}/{k}/">{e(v["n"])}</a>' for k, v in L.items())
    head = f'<link rel="canonical" href="{e(url)}"><meta property="og:url" content="{e(url)}">' if BASE else ""
    if ld:
        head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    f = OUT / path.strip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    foot = L.get(geo, L["us"])["ai"]
    nm = L.get(geo, L["us"])["nm"]
    home = f"/{geo}/" if geo in L else "/"
    f.write_text(f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta name="google-site-verification" content="RR5wzxcfvOfbp7H8U9NzdB6QViwRUws_CVDc5lX-mXw">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{head}<style>{CSS}</style></head>
<body><header><div class="w"><nav><a href="{ROOT}{home}">{nm}</a>{nav}</nav></div></header>
<main class="w">{body}</main>
<footer><p class="w">{e(foot)}</p></footer></body></html>""", encoding="utf-8")
    pages.append((url, lastmod))

def srcs(r):
    return ", ".join(f'<a href="{e(u)}" rel="noopener">{e(n)}</a>' for n, u in r.get("src", []))

def item(r):
    t = L[r["geo"]]
    if r["id"] in own:
        return f'<h3><a href="{ROOT}{own[r["id"]]}">{e(r["q"])}</a></h3><p>{e(r["a"])}</p>'
    s = f'<p class="s">{t["src"]}: {srcs(r)}</p>' if r.get("src") else ""
    return f'<h3>{e(r["q"])}</h3><p><strong>{e(r["a"])}</strong> {e(r.get("more", ""))}</p>{s}'

shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
if pathlib.Path("static").is_dir(): shutil.copytree("static", OUT, dirs_exist_ok=True)
upd = max(r["date"] for r in ans)

for g, t in L.items():
    mine = [r for r in ans if r["geo"] == g]
    body = f"<h1>{e(t['h'])}</h1>"
    for i, k in enumerate(TOPICS):
        rs = [r for r in mine if r.get("topic") == k]
        hub = f"/{g}/{t['sl'][i]}/"
        body += f'<h2><a href="{ROOT}{hub}">{e(t["tp"][i])}</a></h2><ul>' + "".join(
            f'<li><a href="{ROOT}{own.get(r["id"], hub)}">{e(r["q"])}</a></li>' for r in rs) + "</ul>"
        page(hub, t["l"], f"{t['tp'][i]} – {t['n']}", " ".join(r["q"] for r in rs)[:155],
             f"<h1>{e(t['tp'][i])}</h1>" + "".join(map(item, rs)), max(r["date"] for r in rs))
        for r in rs:
            if r["id"] not in own: continue
            others = [x for x in rs if x is not r] + [x for x in mine if x.get("topic") and x["topic"] != k and x["id"] in own]
            u = own[r["id"]]
            ld = {"@context": "https://schema.org", "@type": "Article", "headline": r["q"], "description": r["a"],
                  "inLanguage": t["l"], "dateModified": r["date"], "author": {"@type": "Organization", "name": t["nm"]},
                  "citation": [s[1] for s in r["src"]]}
            if BASE: ld["mainEntityOfPage"] = BASE + u
            page(u, t["l"], r["q"], r["a"][:158],
                 f'<h1>{e(r["q"])}</h1><p class="a">{e(r["a"])}</p><p>{e(r["more"])}</p>'
                 f'<p class="s">{t["src"]}: {srcs(r)}<br>{t["chk"]}: <time datetime="{r["date"]}">{r["date"]}</time></p>'
                 f'<h2>{e(t["more"])}</h2><ul>' + "".join(
                     f'<li><a href="{ROOT}{own.get(x["id"], hub)}">{e(x["q"])}</a></li>' for x in others) + "</ul>", r["date"], ld)
    rs = [r for r in mine if not r.get("topic")]
    if rs: body += f"<h2>{e(t['alw'])}</h2>" + "".join(map(item, rs))
    page(f"/{g}/", t["l"], f"{t['h']} | {t['nm']}", ", ".join(t["tp"]) + ". " + mine[0]["q"], body, upd)

page("/", "en", NAME, "Short, sourced answers on real estate, cars and machinery for the US, UK, Germany, France and Romania.",
     f"<h1>{NAME}</h1>" + "".join(f'<h2 lang="{t["l"]}"><a href="{ROOT}/{g}/">{e(t["nm"])}</a></h2><p lang="{t["l"]}">{e(t["h"])}: {e(", ".join(t["tp"]))}</p>' for g, t in L.items()), upd)

if BASE:
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{e(u)}</loc><lastmod>{m}</lastmod></url>\n" for u, m in pages) + "</urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n" + (f"Sitemap: {BASE}/sitemap.xml\n" if BASE else ""), encoding="utf-8")
(OUT / ".nojekyll").write_text("")
print(len(pages), "pagini,", len(own), "cu întrebare proprie")
