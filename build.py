#!/usr/bin/env python3
"""Bygger docs/ fra uker/*.json. Kjør: python3 build.py"""
import json, glob, os, html, shutil

e = html.escape
CSS = """
:root{--bg:#f6f5f1;--c:#fff;--t:#1f2421;--m:#626a65;--l:#e2e0d8;--a:#2f6b4f}
@media(prefers-color-scheme:dark){:root{--bg:#141715;--c:#1e2320;--t:#e8ece9;--m:#9da8a1;--l:#323a35;--a:#7fc4a0}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--t);font:16px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:auto;padding:20px 16px 60px}h1{margin:0;font-size:1.6rem}h2{margin:32px 0 12px;color:var(--a)}h3{margin:0 0 6px}h4{margin:14px 0 4px}
nav{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}nav a{border:1px solid var(--a);color:var(--a);border-radius:20px;padding:6px 14px;text-decoration:none}
.card,.day{background:var(--c);border:1px solid var(--l);border-radius:12px;padding:14px;margin-bottom:10px}
.day{display:block;color:inherit;text-decoration:none}.day b{display:block}.day em{display:block;color:var(--a);font-size:.9rem}
.w,.meta,small{color:var(--m);font-size:.85rem;margin:0}.w{display:flex;justify-content:space-between}
label{display:flex;gap:10px;padding:8px 0;border-top:1px solid var(--l);align-items:center}label span{flex:1}q{quotes:none;color:var(--m);font-size:.9rem;text-align:right}
input{width:20px;height:20px;accent-color:var(--a)}input:checked+span{text-decoration:line-through;color:var(--m)}
details{margin-top:32px}summary{cursor:pointer;color:var(--a);font-size:1.5rem;font-weight:700;margin-bottom:12px}
main>p>a{color:var(--a)}
ul,ol{margin:0;padding-left:22px}li{margin-bottom:4px}"""

def head(title):
    return (f'<!DOCTYPE html><html lang="no"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title><style>{CSS}</style></head><body><main>')

def week_page(w, slug):
    D = w["dager"]; S = w["handleliste"]
    default_p = w.get("personer", "")
    rows = "".join(
        f'<a class="day" href="#d{i}"><span class="w">{e(d["dag"])}<small>{e(d.get("personer", default_p))}</small></span>'
        f'<b>{e(d["rett"])}</b>'
        + (f'<em>Alternativ: {e(d["alternativ"])}</em>' if d.get("alternativ", "Samme") != "Samme" else "")
        + "</a>" for i, d in enumerate(D))
    shop = ""; n = 0
    for k, v in S.items():
        shop += f"<div class='card'><h3>{e(k)}</h3>"
        for a, q in v:
            shop += f"<label><input type='checkbox' id='c{n}'><span>{e(a)}</span><q>{e(q)}</q></label>"; n += 1
        shop += "</div>"
    rec = "".join(
        f"<article class='card' id='d{i}'><p class='meta'>{e(d['dag'])} · {e(d.get('personer', default_p))} · {e(d['tid'])}</p>"
        f"<h3>{e(d['rett'])}</h3>"
        + (f"<p class='meta'>Alternativ: {e(d['alternativ'])}</p>" if d.get("alternativ", "Samme") != "Samme" else "")
        + "<h4>Ingredienser</h4><ul>" + "".join(f"<li>{e(x)}</li>" for x in d["ingredienser"])
        + "</ul><h4>Fremgangsmåte</h4><ol>" + "".join(f"<li>{e(x)}</li>" for x in d["steg"]) + "</ol></article>"
        for i, d in enumerate(D))
    js = ("function o(){if(location.hash==='#handle')document.getElementById('handle').open=true}"
          "addEventListener('hashchange',o);o();"
          "document.querySelector('a[href=\"#handle\"]').onclick=function(){document.getElementById('handle').open=true};"
          f"var K='meny-{slug}';var s={{}};try{{s=JSON.parse(localStorage.getItem(K))||{{}}}}catch(e){{}}"
          "document.querySelectorAll('input').forEach(function(b){b.checked=!!s[b.id];b.onchange=function(){s[b.id]=b.checked;"
          "try{localStorage.setItem(K,JSON.stringify(s))}catch(e){}}});")
    return (head(w["tittel"]) + f'<p><a href="../">← Alle uker</a></p><h1>{e(w["tittel"])}</h1>'
            '<nav><a href="#oversikt">Oversikt</a><a href="#handle">Handleliste</a><a href="#oppskrifter">Oppskrifter</a></nav>'
            f'<h2 id="oversikt">Oversikt</h2>{rows}'
            f'<details id="handle"><summary>Handleliste</summary>{shop}</details>'
            f'<h2 id="oppskrifter">Oppskrifter</h2>{rec}</main><script>{js}</script></body></html>')

def main():
    root = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(root, "docs")
    for d in glob.glob(os.path.join(out, "*/")):
        shutil.rmtree(d)
    files = sorted(glob.glob(os.path.join(root, "uker", "*.json")), reverse=True)
    links = ""
    for f in files:
        slug = os.path.splitext(os.path.basename(f))[0]
        w = json.load(open(f, encoding="utf-8"))
        os.makedirs(os.path.join(out, slug), exist_ok=True)
        open(os.path.join(out, slug, "index.html"), "w", encoding="utf-8").write(week_page(w, slug))
        links += f'<a class="day" href="{slug}/"><b>{e(w["tittel"])}</b></a>'
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
        head("Ukemeny") + f"<h1>Ukemeny</h1><h2>Uker</h2>{links}</main></body></html>")
    open(os.path.join(out, ".nojekyll"), "w").close()
    print(f"Bygget {len(files)} uker")

if __name__ == "__main__":
    main()
