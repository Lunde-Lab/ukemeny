#!/usr/bin/env python3
"""Bygger docs/ fra uker/*.json og assets/. Kjør: python3 build.py"""
import re
import json, glob, os, html, shutil

e = html.escape

# Dagfarger: (bakgrunn, tekst) i lyst og mørkt tema. Samme rekkefølge som i logoen.
FARGER = [
    ("#FFE3D6", "#9A3412", "#3A241B", "#FFB899"),
    ("#DCEBFF", "#1E40AF", "#1C2A40", "#9EC5FF"),
    ("#FFF1C2", "#854D0E", "#362D14", "#FFE07A"),
    ("#E0F2E3", "#166534", "#1B3222", "#9CDBA8"),
    ("#EEE3FA", "#6B21A8", "#2C2140", "#CDB2F2"),
    ("#FCE1EC", "#9D174D", "#3A1C29", "#F9A8D4"),
    ("#D7F2F0", "#115E59", "#173230", "#7DD3C8"),
]
lys = "".join(f".c{i}{{--b:{b};--i:{t}}}" for i, (b, t, _, _) in enumerate(FARGER))
mork = "".join(f".c{i}{{--b:{b};--i:{t}}}" for i, (_, _, b, t) in enumerate(FARGER))

CSS = """
:root{--bg:#FBFAF7;--c:#fff;--t:#1B1F2A;--m:#4B5263;--l:#E6E7EB;--p:#fff;color-scheme:light dark}
%LYS%
@media(prefers-color-scheme:dark){:root{--bg:#12141A;--c:#1B1F2A;--t:#EEF0F4;--m:#A3A9B8;--l:#2C313D;--p:#12141A}%MORK%}
*{box-sizing:border-box}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--t);font:500 16px/1.5 ui-rounded,system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:inherit}
main{max-width:1280px;margin:auto;padding:max(24px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) 64px max(16px,env(safe-area-inset-left))}
.top{display:flex;align-items:center;gap:12px}.top>div{min-width:0}
.logo{width:44px;height:44px;border-radius:11px}
h1{margin:0;font-size:28px;line-height:1.1;font-weight:900}
.sub{margin:2px 0 0;color:var(--m);font-weight:700;font-size:15px}.sub span{white-space:nowrap}
.top>a{margin-left:auto;font-weight:800;font-size:15px;text-decoration:none;padding:10px 0;white-space:nowrap}
.days{display:grid;gap:12px;margin-top:20px}
.day{display:flex;gap:14px;align-items:center;background:var(--b);border-radius:20px;padding:14px 16px;text-decoration:none}
.x{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
.dag{font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--i)}
.rett{font-size:18px;font-weight:800;line-height:1.2}
.alt{font-size:13px;font-weight:600;color:var(--m)}
.tid{font-size:13px;font-weight:800;background:var(--p);border-radius:999px;padding:6px 10px;white-space:nowrap}
.se{display:none}
@media(min-width:700px){
main{padding-left:40px;padding-right:40px}h1{font-size:36px}.logo{width:52px;height:52px;border-radius:13px}
.days{grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}
.day{flex-direction:column;align-items:stretch;gap:10px;padding:18px;min-height:240px}
.x{flex:none;gap:10px}.rett{font-size:20px;hyphens:auto}.tid{align-self:flex-start}
.se{display:block;margin-top:auto;font-size:14px;font-weight:800;color:var(--i)}}
@media(min-width:1180px){.days{grid-template-columns:repeat(var(--n),minmax(0,1fr))}.n7 .rett{font-size:18px}}
.card{background:var(--c);border:1px solid var(--l);border-radius:22px;padding:18px 20px}
details.card{margin-top:24px;padding:0}
summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:18px 20px;font-size:22px;font-weight:900}
summary::-webkit-details-marker{display:none}
summary svg{transition:transform .2s}details[open] summary svg{transform:rotate(180deg)}
.shop{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px 28px;padding:0 20px 20px}
.shop h3{margin:10px 0 2px;font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;color:var(--m)}
label{display:flex;gap:10px;align-items:center;padding:7px 0;border-top:1px solid var(--l);font-weight:600;font-size:15px;cursor:pointer}
label span{flex:1}q{quotes:none;color:var(--m);font-size:14px;text-align:right}
input{width:20px;height:20px;margin:0;accent-color:var(--t)}input:checked+span{text-decoration:line-through;color:var(--m)}
h2{margin:36px 0 14px;font-size:24px;font-weight:900}
.rec{display:grid;gap:14px}
@media(min-width:900px){.rec{grid-template-columns:repeat(2,minmax(0,1fr))}}
article{scroll-margin-top:16px}
.tag{display:inline-block;background:var(--b);color:var(--i);border-radius:999px;padding:4px 10px;font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:.05em}
article h3{margin:10px 0 2px;font-size:22px;font-weight:900;line-height:1.2}
.meta{margin:0;color:var(--m);font-size:14px;font-weight:600}
h4{margin:16px 0 6px;font-size:15px;font-weight:800}
ul,ol{margin:0;padding-left:22px}li{margin-bottom:6px}
.opp{display:inline-block;margin-top:12px;font-size:14px;font-weight:800;color:var(--m);text-decoration:none}
.up{position:fixed;right:max(16px,env(safe-area-inset-right));bottom:max(16px,env(safe-area-inset-bottom));width:52px;height:52px;border-radius:50%;border:0;padding:0;background:var(--t);color:var(--bg);display:flex;align-items:center;justify-content:center;box-shadow:0 4px 16px rgba(0,0,0,.3);cursor:pointer;visibility:hidden;opacity:0;transform:translateY(8px);transition:opacity .2s,transform .2s,visibility .2s}
.up.vis{visibility:visible;opacity:1;transform:none}
.st{width:.85em;height:.85em;margin-left:.3em;fill:var(--i);vertical-align:-.05em}
.exp{display:flex;align-items:center;gap:6px 14px;flex-wrap:wrap;padding:0 20px 10px}
.exp button,.exp .btn{display:inline-flex;align-items:center;text-decoration:none;min-height:44px;border:0;border-radius:999px;padding:0 20px;background:var(--t);color:var(--bg);font-family:inherit;font-weight:800;font-size:15px;cursor:pointer}
.exp .sek{background:transparent;color:var(--t);box-shadow:inset 0 0 0 2px var(--l)}
.exp small{flex-basis:100%;color:var(--m);font-size:13px;font-weight:600}
#kmsg{color:var(--m);font-size:14px;font-weight:700}
.uker{display:grid;gap:8px;grid-template-columns:repeat(auto-fill,minmax(240px,1fr))}
.uker a{display:block;font-weight:800;text-decoration:none;padding:16px 20px}
""".replace("%MORK%", mork).replace("%LYS%", lys)

CHEVRON = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
           'stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>')

UP = ('<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
      'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>')

STAR = ('<svg class="st" viewBox="0 0 24 24" role="img" aria-label="Barna likte denne"><title>Barna likte denne</title>'
        '<path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8z"/></svg>')

MANIFEST = {
    "name": "Ukemeny", "short_name": "Ukemeny", "lang": "no",
    "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#FBFAF7", "theme_color": "#FBFAF7",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}

# Nett først, cache som reserve: alltid nyeste meny, men handlelisten virker uten dekning.
SW = """self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(clients.claim()));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
e.respondWith(fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open('ukemeny').then(x=>x.put(e.request,c))}return r})
.catch(()=>caches.match(e.request,{ignoreSearch:true})))});
"""


def synk_bibliotek(path, weeks):
    """Samler alle retter fra uker/*.json i oppskrifter.json. Beholder stjerne. Returnerer stjernemerkede retter."""
    gammel, brukt = {}, {}
    if os.path.exists(path):
        gammel = {r["rett"]: r for r in json.load(open(path, encoding="utf-8"))}
    for slug, w in sorted(weeks, key=lambda x: x[0]):  # eldst først, så nyeste versjon vinner
        for d in w["dager"]:
            old = gammel.get(d["rett"], {})
            brukt.setdefault(d["rett"], set()).add(slug)
            gammel[d["rett"]] = {
                "rett": d["rett"],
                "stjerne": old.get("stjerne", False),
                "likte_ikke": old.get("likte_ikke", False),
                "tid": d["tid"],
                "personer": d.get("personer", w.get("personer", "")),
                "alternativ": d.get("alternativ", "Samme"),
                "ingredienser": d["ingredienser"],
                "steg": d["steg"],
                "brukt": [],
            }
    for r in gammel.values():
        r["brukt"] = sorted(brukt.get(r["rett"], ()))
    liste = sorted(gammel.values(), key=lambda r: r["rett"].lower())
    with open(path, "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=1); f.write("\n")
    return {r["rett"] for r in liste if r["stjerne"]}


def head(title, p):
    return ('<!DOCTYPE html><html lang="no"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{e(title)}</title>'
            f'<link rel="manifest" href="{p}manifest.webmanifest">'
            f'<link rel="icon" href="{p}icon.svg" type="image/svg+xml">'
            f'<link rel="apple-touch-icon" href="{p}icon-180.png">'
            '<meta name="apple-mobile-web-app-capable" content="yes">'
            '<meta name="mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-title" content="Ukemeny">'
            '<meta name="theme-color" content="#FBFAF7" media="(prefers-color-scheme: light)">'
            '<meta name="theme-color" content="#12141A" media="(prefers-color-scheme: dark)">'
            f'<style>{CSS}</style></head><body><main>')


def week_page(w, slug, p, alle, uker="", stjerner=()):
    D = w["dager"]; S = w["handleliste"]
    alle_p = [d.get("personer", w.get("personer", "")) for d in D]
    felles = max(set(alle_p), key=alle_p.count)  # vanligste antall personer, vises i toppen
    avvik = lambda d: d.get("personer", w.get("personer", "")) != felles
    dato = w["tittel"].removeprefix("Ukemeny ").strip()
    alt = lambda d: d.get("alternativ", "Samme") != "Samme"
    star = lambda d: STAR if d["rett"] in stjerner else ""

    tiles = "".join(
        f'<a class="day c{i % 7}" href="#d{i}"><span class="x"><span class="dag">{e(d["dag"])}</span>'
        f'<span class="rett">{e(d["rett"])}{star(d)}</span>'
        + (f'<span class="alt">Alternativ: {e(d["alternativ"])}</span>' if alt(d) else "")
        + (f'<span class="alt">{e(d["personer"])}</span>' if avvik(d) else "")
        + f'</span><span class="tid">{e(d["tid"])}</span><span class="se">Se oppskrift →</span></a>'
        for i, d in enumerate(D))

    shop = ""; n = 0
    for k, v in S.items():
        shop += f"<div><h3>{e(k)}</h3>"
        for a, q in v:
            shop += f"<label><input type='checkbox' id='c{n}'><span>{e(a)}</span><q>{e(q)}</q></label>"; n += 1
        shop += "</div>"

    rec = "".join(
        f"<article class='card c{i % 7}' id='d{i}'><span class='tag'>{e(d['dag'])}</span>"
        f"<h3>{e(d['rett'])}{star(d)}</h3>"
        f"<p class='meta'>{e(d['tid'])}" + (f" · {e(d['personer'])}" if avvik(d) else "") + "</p>"
        + (f"<p class='meta'>Alternativ: {e(d['alternativ'])}</p>" if alt(d) else "")
        + "<h4>Ingredienser</h4><ul>" + "".join(f"<li>{e(x)}</li>" for x in d["ingredienser"])
        + "</ul><h4>Fremgangsmåte</h4><ol>" + "".join(f"<li>{e(x)}</li>" for x in d["steg"])
        + "</ol><a class='opp' href='#top'>↑ Til ukeplanen</a></article>"
        for i, d in enumerate(D))

    js = ("function o(){if(location.hash==='#handle')document.getElementById('handle').open=true}"
          "addEventListener('hashchange',o);o();"
          f"var K='meny-{slug}';var s={{}};try{{s=JSON.parse(localStorage.getItem(K))||{{}}}}catch(e){{}}"
          "document.querySelectorAll('input').forEach(function(b){b.checked=!!s[b.id];b.onchange=function(){s[b.id]=b.checked;"
          "try{localStorage.setItem(K,JSON.stringify(s))}catch(e){}}});"
          "var kb=document.getElementById('kopier'),sb=document.getElementById('send'),km=document.getElementById('kmsg');"
          "function items(){var L=[];document.querySelectorAll('.shop label').forEach(function(l){if(l.querySelector('input').checked)return;"
          "var n=l.querySelector('span').textContent,q=l.querySelector('q').textContent;L.push(q?n+' – '+q:n)});return L}"
          "sb.onclick=function(){var L=items();if(!L.length){km.textContent='Alt er krysset av';return}"
          "km.textContent='Sender '+L.length+' varer …';"
          "location.href='shortcuts://run-shortcut?name='+encodeURIComponent('Handleliste til Påminnelser')+'&input=text&text='+encodeURIComponent(L.join('\\n'))+'&x-success='+encodeURIComponent(location.href.split('#')[0])};"
          "kb.onclick=function(){var L=items(),t=L.join('\\n');"
          "function ok(){km.textContent=L.length+' varer kopiert'}"
          "function fb(){var a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();"
          "try{document.execCommand('copy');ok()}catch(e){km.textContent='Kunne ikke kopiere'}a.remove()}"
          "if(!L.length){km.textContent='Alt er krysset av';return}"
          'if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,fb);else fb()};'
          "var u=document.getElementById('up');function v(){u.classList.toggle('vis',scrollY>500)}"
          "addEventListener('scroll',v,{passive:true});v();u.onclick=function(){scrollTo({top:0,behavior:'smooth'})};"
          f"if('serviceWorker' in navigator)navigator.serviceWorker.register('{p}sw.js');")

    n_cls = " n7" if len(D) > 5 else ""
    return (head("Ukemeny – " + dato, p)
            + f'<header class="top" id="top"><img class="logo" src="{p}icon.svg" alt="">'
            f'<div><h1>Ukas middager</h1><p class="sub"><span>{e(dato)}</span>' + (f" · <span>{e(felles)}</span>" if felles else "") + '</p></div>'
            f'<a href="{alle}">Alle uker →</a></header>'
            f'<div class="days{n_cls}" style="--n:{len(D)}">{tiles}</div>'
            f'<details class="card" id="handle"><summary>Handleliste {CHEVRON}</summary><div class="exp"><button type="button" id="send">Send til Påminnelser</button><button type="button" id="kopier" class="sek">Kopier</button><a class="btn sek" href="https://api.getbring.com/rest/bringrecipes/deeplink?url={BASE}{slug}/handleliste/&amp;source=web&amp;baseQuantity=1&amp;requestedQuantity=1">Send til Bring! (test)</a><span id="kmsg" role="status"></span><small>Hver vare som ikke er krysset av blir en egen påminnelse (krever Snarveien «Handleliste til Påminnelser»).</small></div><div class="shop">{shop}</div></details>'
            f'<h2>Oppskrifter</h2><div class="rec">{rec}</div>{uker}'
            f'</main><button class="up" id="up" type="button" aria-label="Til toppen">{UP}</button><script>{js}</script></body></html>')


BASE = "https://lunde-lab.github.io/ukemeny/"


def bring_vare(v, m):
    """Bring! leser teksten i parentes som beskrivelse, så varenavnet blir rent og kan kategoriseres."""
    ekstra = re.findall(r"\(([^)]*)\)", v)
    navn = re.sub(r"\s*\([^)]*\)", "", v).strip()
    m = re.sub(r"\s*\(([^)]*)\)", r", \1", m).strip(" ,")
    if " uten " in navn:
        navn, rest = navn.split(" uten ", 1)
        ekstra.append("uten " + rest)
    deler = [x for x in [m] + ekstra if x]
    return f"{navn} ({', '.join(deler)})" if deler else navn


def bring_page(w, slug):
    """Én skjult side per uke med handlelisten som schema.org-oppskrift, for import i Bring!."""
    ing = [bring_vare(v, m) for k in w["handleliste"].values() for v, m in k]
    ld = json.dumps({"@context": "https://schema.org", "@type": "Recipe",
        "name": "Handleliste " + w["tittel"].removeprefix("Ukemeny ").strip(),
        "image": BASE + "icon-512.png", "recipeYield": "1",
        "recipeIngredient": ing, "recipeInstructions": [{"@type": "HowToStep", "text": "Handle."}]},
        ensure_ascii=False)
    return (f'<!DOCTYPE html><html lang="nb"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<title>Handleliste</title><script type="application/ld+json">{ld}</script></head>'
            f'<body><h1>Handleliste</h1><ul>{"".join(f"<li>{e(i)}</li>" for i in ing)}</ul></body></html>')


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(root, "docs")
    for d in glob.glob(os.path.join(out, "*/")):
        shutil.rmtree(d)
    for f in glob.glob(os.path.join(root, "assets", "*")):
        shutil.copy(f, out)
    files = sorted(glob.glob(os.path.join(root, "uker", "*.json")), reverse=True)
    weeks = [(os.path.splitext(os.path.basename(f))[0], json.load(open(f, encoding="utf-8"))) for f in files]

    stjerner = synk_bibliotek(os.path.join(root, "oppskrifter.json"), weeks)
    links = "".join(f'<a class="card" href="{s}/">{e(w["tittel"].removeprefix("Ukemeny ").strip())}</a>'
                    for s, w in weeks)
    uker = f'<h2 id="uker">Alle uker</h2><div class="uker">{links}</div>'

    for slug, w in weeks:
        os.makedirs(os.path.join(out, slug), exist_ok=True)
        open(os.path.join(out, slug, "index.html"), "w", encoding="utf-8").write(
            week_page(w, slug, "../", "../#uker", "", stjerner))
        os.makedirs(os.path.join(out, slug, "handleliste"), exist_ok=True)
        open(os.path.join(out, slug, "handleliste", "index.html"), "w", encoding="utf-8").write(bring_page(w, slug))
    # Forsiden (og hjemskjerm-appen) viser nyeste uke, med alle uker nederst.
    slug, w = weeks[0]
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(week_page(w, slug, "", "#uker", uker, stjerner))
    open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8").write(
        json.dumps(MANIFEST, ensure_ascii=False, indent=1))
    open(os.path.join(out, "sw.js"), "w", encoding="utf-8").write(SW)
    open(os.path.join(out, ".nojekyll"), "w").close()
    print(f"Bygget {len(weeks)} uker, {len(stjerner)} med stjerne")


if __name__ == "__main__":
    main()
