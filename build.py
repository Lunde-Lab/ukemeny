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
main{max-width:1280px;margin:auto;padding:max(24px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) 96px max(16px,env(safe-area-inset-left))}
.top{display:flex;align-items:center;gap:12px}.top>div{min-width:0}
.logo{width:44px;height:44px;border-radius:11px}
h1{margin:0;font-size:28px;line-height:1.1;font-weight:900}
.sub{margin:2px 0 0;color:var(--m);font-weight:700;font-size:15px}.sub span{white-space:nowrap}
.top>nav{margin-left:auto;display:flex;flex-direction:column;align-items:flex-end}.top>nav a{font-weight:800;font-size:15px;text-decoration:none;padding:4px 0;white-space:nowrap}
#sok{width:100%;height:48px;margin-top:20px;padding:0 18px;border:1px solid var(--l);border-radius:999px;background:var(--c);color:var(--t);font:inherit}
.nrliste{display:grid;gap:8px;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));margin:12px 0 28px}
.nrliste a{display:flex;gap:12px;padding:12px 18px;font-weight:700;text-decoration:none}.nrliste a[hidden]{display:none}.nrliste b{min-width:1.6em;color:var(--m)}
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
.vare{display:flex;gap:10px;align-items:center;padding:7px 0;border-top:1px solid var(--l);font-weight:600;font-size:15px;cursor:pointer}
.vare span{flex:1}q{quotes:none;color:var(--m);font-size:14px;text-align:right}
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
li label{display:block;position:relative;padding-left:30px;cursor:pointer}li label input{position:absolute;left:0;top:2px}
ul.kryss{list-style:none;padding-left:0}
.vake{position:fixed;left:max(16px,env(safe-area-inset-left));bottom:max(16px,env(safe-area-inset-bottom));min-height:40px;border:1px solid var(--l);border-radius:999px;padding:0 14px;background:var(--c);color:var(--t);font-family:inherit;font-weight:800;font-size:13px;box-shadow:0 4px 16px rgba(0,0,0,.2);cursor:pointer}
.vake[hidden]{display:none}.vake[aria-pressed=true]{background:var(--t);color:var(--bg)}
.antall{display:flex;align-items:center;gap:12px;margin-top:14px;font-weight:800}
.antall button{width:44px;height:44px;border:0;border-radius:50%;background:var(--t);color:var(--bg);font:inherit;font-size:22px;cursor:pointer;touch-action:manipulation}
li b{font-weight:inherit}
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


def les_bibliotek(path):
    """oppskrifter.json er fasiten. Returnerer {nr: oppskrift}."""
    lib = {}
    for r in json.load(open(path, encoding="utf-8")):
        if r["nr"] in lib:
            raise SystemExit(f"Nr. {r['nr']} er brukt på to oppskrifter")
        lib[r["nr"]] = r
    return lib


def hent_uke(path, lib):
    """Fyller ut hver dag i uken med oppskriften den viser til."""
    w = json.load(open(path, encoding="utf-8"))
    for i, d in enumerate(w["dager"]):
        if d["nr"] not in lib:
            raise SystemExit(f"{path}: finner ikke oppskrift nr. {d['nr']}")
        r = lib[d["nr"]]
        w["dager"][i] = {**r, **d, "oppskrift_for": r["personer"]}
    return w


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


def antall(tekst):
    """"2 voksne, 1 barn" -> 3."""
    return sum(map(int, re.findall(r"\d+", tekst)))


def innhold(r):
    """Ingredienser og steg med avkryssingsbokser. Med "justerbar" kan antall personer endres."""
    punkter = lambda x: "".join(f"<li><label><input type='checkbox'><span>{t}</span></label></li>" for t in x)
    ingredienser = [e(t) for t in r["ingredienser"]]
    velger = ""
    if r.get("justerbar"):
        grunn = antall(r.get("oppskrift_for", r["personer"]))  # mengdene i oppskriften gjelder for dette
        valgt = antall(r["personer"])
        ingredienser = [re.sub(r"\d+(?:,\d+)?", lambda m: f"<b data-m='{m[0].replace(',', '.')}'>"
                               f"{skaler(m[0], valgt / grunn)}</b>", t) for t in ingredienser]
        velger = (f"<div class='antall' data-grunn='{grunn}'><button type='button' data-d='-1' aria-label='Færre personer'>−</button>"
                  f"<span><output>{valgt}</output> personer</span>"
                  "<button type='button' data-d='1' aria-label='Flere personer'>+</button></div>")
    return (velger + "<h4>Ingredienser</h4><ul class='kryss'>" + punkter(ingredienser)
            + "</ul><h4>Fremgangsmåte</h4><ol>" + punkter(e(t) for t in r["steg"]) + "</ol>")


def skaler(tall, faktor):
    return f"{round(float(tall.replace(',', '.')) * faktor, 1):g}".replace(".", ",")


ANTALL_JS = ("addEventListener('click',function(ev){var k=ev.target.closest('.antall button');if(!k)return;"
             "var v=k.parentNode,o=v.querySelector('output'),n=Math.min(12,Math.max(1,+o.textContent+ +k.dataset.d));o.textContent=n;"
             "v.parentNode.querySelectorAll('[data-m]').forEach(function(m){"
             "m.textContent=String(Math.round(m.dataset.m*n/v.dataset.grunn*10)/10).replace('.',',')})});")


# Knapp som holder skjermen våken mens man lager mat. Skjules der nettleseren ikke støtter det.
# Låsen slippes når siden skjules, så den hentes på nytt når siden vises igjen.
VAKE_KNAPP = '<button class="vake" id="vake" type="button" aria-pressed="false" hidden>Skjerm alltid på</button>'

VAKE_JS = ("(function(){var b=document.getElementById('vake'),on=false,l=null;if(!('wakeLock' in navigator))return;"
           "var r=document.querySelector('.rec');function syn(){b.hidden=r.getBoundingClientRect().top>innerHeight*.6}"
           "addEventListener('scroll',syn,{passive:true});addEventListener('resize',syn);syn();"
           "function vis(){b.setAttribute('aria-pressed',on);b.textContent=on?'✓ Skjerm alltid på':'Skjerm alltid på'}"
           "function hent(){navigator.wakeLock.request('screen').then(function(x){if(!on||l){x.release();return}l=x;"
           "x.addEventListener('release',function(){l=null})}).catch(function(){on=false;vis()})}"
           "b.onclick=function(){on=!on;vis();if(on)hent();else if(l)l.release()};"
           "document.addEventListener('visibilitychange',function(){if(on&&!l&&document.visibilityState==='visible')hent()})})();")


UP_JS = ("var u=document.getElementById('up');function v(){u.classList.toggle('vis',scrollY>500)}"
         "addEventListener('scroll',v,{passive:true});v();u.onclick=function(){scrollTo({top:0,behavior:'smooth'})};")

UP_KNAPP = f'<button class="up" id="up" type="button" aria-label="Til toppen">{UP}</button>'


def oppskrift_side(lib):
    """Alle oppskriftene, sortert på nummer, med søk."""
    R = [lib[n] for n in sorted(lib)]
    star = lambda r: STAR if r["stjerne"] else ""
    liste = "".join(
        f"<a class='card' href='#nr{r['nr']}' data-s='{e(str(r['nr']) + ' ' + r['rett'].lower())}'>"
        f"<b>{r['nr']}</b><span>{e(r['rett'])}{star(r)}</span></a>" for r in R)
    kort = "".join(
        f"<article class='card c{(r['nr'] - 1) % 7}' id='nr{r['nr']}'><span class='tag'>Nr. {r['nr']}</span>"
        f"<h3>{e(r['rett'])}{star(r)}</h3><p class='meta'>{e(r['tid'])} · {e(r['personer'])}</p>"
        + (f"<p class='meta'>Alternativ: {e(r['alternativ'])}</p>" if r["alternativ"] != "Samme" else "")
        + ("<p class='meta'>Barna likte ikke denne</p>" if r["likte_ikke"] else "")
        + innhold(r) + "<a class='opp' href='#top'>↑ Til listen</a></article>"
        for r in R)
    js = ("var q=document.getElementById('sok');q.oninput=function(){var t=q.value.trim().toLowerCase();"
          "document.querySelectorAll('[data-s]').forEach(function(a){"
          "a.hidden=/^[0-9]+$/.test(t)?a.dataset.s.split(' ')[0]!==t:!a.dataset.s.includes(t)})};"
          + UP_JS + VAKE_JS + ANTALL_JS + "if('serviceWorker' in navigator)navigator.serviceWorker.register('../sw.js');")
    return (head("Ukemeny – oppskrifter", "../")
            + '<header class="top" id="top"><img class="logo" src="../icon.svg" alt="">'
            f'<div><h1>Oppskrifter</h1><p class="sub">{len(R)} retter</p></div>'
            '<nav><a href="../">Ukas middager →</a><a href="../bakst/">Bakst →</a></nav></header>'
            '<input type="search" id="sok" placeholder="Søk på nummer eller navn" aria-label="Søk på nummer eller navn">'
            f'<div class="nrliste">{liste}</div><div class="rec">{kort}</div>'
            f'</main>{VAKE_KNAPP}{UP_KNAPP}<script>{js}</script></body></html>')


def bakst_side(bakst):
    """Egen side for bakst, fra bakst.json."""
    kort = "".join(
        f"<article class='card c{i % 7}'><h3>{e(r['rett'])}</h3>"
        f"<p class='meta'>{e(r['tid'])} · {e(r['antall'])}</p>" + innhold(r) + "</article>"
        for i, r in enumerate(bakst))
    return (head("Ukemeny – bakst", "../")
            + '<header class="top"><img class="logo" src="../icon.svg" alt="">'
            '<div><h1>Bakst</h1></div>'
            '<nav><a href="../">Ukas middager →</a><a href="../oppskrifter/">Oppskrifter →</a></nav></header>'
            f'<div class="rec" style="margin-top:20px">{kort}</div>'
            f"</main>{VAKE_KNAPP}<script>{VAKE_JS}{ANTALL_JS}"
            "if('serviceWorker' in navigator)navigator.serviceWorker.register('../sw.js');</script></body></html>")


def week_page(w, slug, p, alle, uker=""):
    D = w["dager"]; S = w["handleliste"]
    alle_p = [d.get("personer", w.get("personer", "")) for d in D]
    felles = max(set(alle_p), key=alle_p.count)  # vanligste antall personer, vises i toppen
    avvik = lambda d: d.get("personer", w.get("personer", "")) != felles
    dato = w["tittel"].removeprefix("Ukemeny ").strip()
    alt = lambda d: d.get("alternativ", "Samme") != "Samme"
    star = lambda d: STAR if d["stjerne"] else ""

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
            shop += f"<div class='vare'><span>{e(a)}</span><q>{e(q)}</q></div>"; n += 1
        shop += "</div>"

    rec = "".join(
        f"<article class='card c{i % 7}' id='d{i}'><span class='tag'>{e(d['dag'])}</span>"
        f"<h3>{e(d['rett'])}{star(d)}</h3>"
        f"<p class='meta'><a href='{p}oppskrifter/#nr{d['nr']}'>Nr. {d['nr']}</a> · {e(d['tid'])}"
        + (f" · {e(d['personer'])}" if avvik(d) else "") + "</p>"
        + (f"<p class='meta'>Mengdene er for {e(d['oppskrift_for'])}</p>" if d["oppskrift_for"] != d["personer"] else "")
        + (f"<p class='meta'>Alternativ: {e(d['alternativ'])}</p>" if alt(d) else "")
        + innhold(d)
        + "<a class='opp' href='#top'>↑ Til ukeplanen</a></article>"
        for i, d in enumerate(D))

    js = ("function o(){if(location.hash==='#handle')document.getElementById('handle').open=true}"
          "addEventListener('hashchange',o);o();"
          + UP_JS + VAKE_JS + ANTALL_JS +
          f"if('serviceWorker' in navigator)navigator.serviceWorker.register('{p}sw.js');")

    n_cls = " n7" if len(D) > 5 else ""
    return (head("Ukemeny – " + dato, p)
            + f'<header class="top" id="top"><img class="logo" src="{p}icon.svg" alt="">'
            f'<div><h1>Ukas middager</h1><p class="sub"><span>{e(dato)}</span>' + (f" · <span>{e(felles)}</span>" if felles else "") + '</p></div>'
            f'<nav><a href="{p}oppskrifter/">Oppskrifter →</a><a href="{p}bakst/">Bakst →</a><a href="{alle}">Alle uker →</a></nav></header>'
            f'<div class="days{n_cls}" style="--n:{len(D)}">{tiles}</div>'
            f'<details class="card" id="handle"><summary>Handleliste {CHEVRON}</summary><div class="exp"><a class="btn" href="https://api.getbring.com/rest/bringrecipes/deeplink?url={BASE}{slug}/handleliste/&amp;source=web&amp;baseQuantity=1&amp;requestedQuantity=1">Send til Bring!</a></div><div class="shop">{shop}</div></details>'
            f'<h2>Oppskrifter</h2><div class="rec">{rec}</div>{uker}'
            f'</main>{VAKE_KNAPP}{UP_KNAPP}<script>{js}</script></body></html>')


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
    lib = les_bibliotek(os.path.join(root, "oppskrifter.json"))
    weeks = [(os.path.splitext(os.path.basename(f))[0], hent_uke(f, lib)) for f in files]
    links = "".join(f'<a class="card" href="{s}/">{e(w["tittel"].removeprefix("Ukemeny ").strip())}</a>'
                    for s, w in weeks)
    uker = f'<h2 id="uker">Alle uker</h2><div class="uker">{links}</div>'

    for slug, w in weeks:
        os.makedirs(os.path.join(out, slug), exist_ok=True)
        open(os.path.join(out, slug, "index.html"), "w", encoding="utf-8").write(
            week_page(w, slug, "../", "../#uker"))
        os.makedirs(os.path.join(out, slug, "handleliste"), exist_ok=True)
        open(os.path.join(out, slug, "handleliste", "index.html"), "w", encoding="utf-8").write(bring_page(w, slug))
    # Forsiden (og hjemskjerm-appen) viser nyeste uke, med alle uker nederst.
    slug, w = weeks[0]
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(week_page(w, slug, "", "#uker", uker))
    os.makedirs(os.path.join(out, "oppskrifter"), exist_ok=True)
    open(os.path.join(out, "oppskrifter", "index.html"), "w", encoding="utf-8").write(oppskrift_side(lib))
    os.makedirs(os.path.join(out, "bakst"), exist_ok=True)
    open(os.path.join(out, "bakst", "index.html"), "w", encoding="utf-8").write(
        bakst_side(json.load(open(os.path.join(root, "bakst.json"), encoding="utf-8"))))
    open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8").write(
        json.dumps(MANIFEST, ensure_ascii=False, indent=1))
    open(os.path.join(out, "sw.js"), "w", encoding="utf-8").write(SW)
    open(os.path.join(out, ".nojekyll"), "w").close()
    print(f"Bygget {len(weeks)} uker og {len(lib)} oppskrifter")


if __name__ == "__main__":
    main()
