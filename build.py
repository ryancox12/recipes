"""Build index.html and one page per recipe from data/*.json."""
import json, pathlib
from html import escape as e
R = pathlib.Path(__file__).parent
cfg = json.loads((R/"config.json").read_text()); base = cfg["base_url"].rstrip("/"); site = cfg["site_name"]
CATS = ["Chicken","Beef & Pork","Pasta","Seafood & Meatless","Soups & Stews","Sides & Salads","Breakfast & Drinks","Desserts & Snacks"]
CSS = """:root{--bg:#fbf6ee;--panel:#fffdf8;--soft:#f3eadc;--ink:#2b211c;--mute:#6b5b51;--green:#34522c;--hero:#44663a;--gold:#d9a441;--line:#e0d2bd}
@media(prefers-color-scheme:dark){:root{--bg:#1d1916;--panel:#2a2420;--soft:#2f2823;--ink:#f5ede2;--mute:#c0b1a3;--green:#b2cf99;--hero:#2f4a28;--line:#463c34}}
*{box-sizing:border-box}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.55 -apple-system,system-ui,sans-serif}
h1,h2,h3{font-family:Georgia,serif;line-height:1.15}a{color:var(--green)}img{display:block;width:100%;height:auto}:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""
MENU = """header{background:var(--hero);color:#fff;border-bottom:5px solid var(--gold);padding:44px 20px 36px;text-align:center}
header h1{font-size:clamp(2.1rem,6vw,3.4rem);margin:0}header p{margin:8px 0 0;font:italic 1.15rem Georgia,serif;color:#e6eeda}
nav{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line)}
nav div{max-width:1180px;margin:auto;display:flex;gap:10px;overflow-x:auto;padding:12px 20px;scrollbar-width:none}nav div::-webkit-scrollbar{display:none}
nav a{flex:none;min-height:44px;display:flex;align-items:center;padding:0 18px;border-radius:22px;background:var(--soft);text-decoration:none;font-weight:600;font-size:1rem}
main{max-width:1180px;margin:auto;padding:8px 20px 70px}section{scroll-margin-top:76px}h2{font-size:1.8rem;color:var(--green);margin:38px 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:18px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:var(--ink)}.card img{aspect-ratio:1.12;object-fit:cover}
.card b{display:block;padding:12px 14px 0;font:700 1.15rem/1.25 Georgia,serif}.card span{display:block;padding:3px 14px 14px;color:var(--mute);font-size:.95rem}
@media(min-width:900px){nav div{gap:7px;justify-content:center;flex-wrap:wrap}nav a{padding:0 13px;font-size:.95rem}}
@media(max-width:520px){.grid{grid-template-columns:1fr 1fr;gap:12px}.card b{font-size:1.02rem;padding:10px 11px 0}.card span{padding:3px 11px 12px;font-size:.88rem}main{padding-inline:14px}}
"""
REC = """main{max-width:960px;margin:auto;padding:18px 20px 60px}.back{display:inline-flex;align-items:center;min-height:44px;font-weight:600;text-decoration:none}
.top{display:grid;grid-template-columns:1fr 1fr;gap:28px;align-items:center}.top img{border-radius:18px}h1{font-size:clamp(2rem,5vw,2.9rem);margin:0 0 10px}h2{font-size:1.5rem;color:var(--green);margin:30px 0 10px}h3{font-size:1.1rem;margin:16px 0 0}
.sub{color:var(--mute);margin:0 0 16px}.facts{display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:0;list-style:none}.facts li{background:var(--soft);border-radius:9px;padding:6px 12px;font-size:.95rem}
.cols{display:grid;grid-template-columns:5fr 7fr;gap:36px}.ing{background:var(--soft);border-radius:16px;padding:6px 20px 12px}.ing ul{list-style:none;margin:0;padding:0}.ing li{padding:9px 0;border-bottom:1px solid var(--line)}.ing li:last-child{border:0}
ol{padding-left:1.5em;margin:0}ol li{margin-bottom:15px;padding-left:6px}ol li::marker{font-weight:700;color:var(--green)}.note{border-left:4px solid var(--gold);padding:2px 0 2px 16px;margin-top:22px}.note ul{margin:4px 0;padding-left:1.2em}.credit{color:var(--mute);font-size:.95rem;margin-top:26px}
@media(max-width:700px){.top,.cols{grid-template-columns:1fr;gap:16px}}
"""
def page(title, desc, css, body, up, head=""):
    robots = "" if cfg["search_engines"] else '<meta name="robots" content="noindex">\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="apple-mobile-web-app-title" content="{e(site)}">
<link rel="apple-touch-icon" href="{up}images/icon.png">
<link rel="icon" href="{up}images/icon.png">
{robots}{head}<style>{CSS}{css}</style>
</head>
<body>
{body}
</body>
</html>
'''
by = {c: [] for c in CATS}
for f in sorted((R/"data").glob("*.json")):
    r = json.loads(f.read_text()); slug = f.stem; url = f"{base}/{slug}/"; img = f"{base}/images/{r['image']}"
    ld = {"@context":"https://schema.org","@type":"Recipe","name":r["title"],"description":r["description"],"image":[img],"url":url,
          "author":{"@type":"Organization","name":r["author"] or site},"recipeCategory":r["category"],
          "recipeIngredient":[x for _,g in r["ingredients"] for x in g],
          "recipeInstructions":[{"@type":"HowToStep","position":i,"name":n,"text":t,"url":f"{url}#step-{i}"} for i,(n,t) in enumerate(r["steps"],1)]}
    if r["servings"]: ld["recipeYield"] = r["servings"] + (" servings" if r["servings"][-1].isdigit() else "")
    for k,p in (("prep","prepTime"),("cook","cookTime"),("total","totalTime")):
        if r[k]: ld[p] = r[k]
    head = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<meta property="og:title" content="{e(r["title"])}">\n<meta property="og:image" content="{img}">\n'
    head += '<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False).replace("</","<\\/")+"</script>\n"
    ing = "".join((f"<h3>{e(h)}</h3>" if h else "")+"<ul>"+"".join(f"<li>{e(x)}</li>" for x in g)+"</ul>" for h,g in r["ingredients"])
    extra = f'<div class="note"><strong>{e(r["tip_label"])}:</strong> {e(r["tip"])}</div>' if r["tip"] else ""
    if r["notes"]: extra += '<div class="note"><strong>Family notes</strong><ul>'+"".join(f"<li>{e(x)}</li>" for x in r["notes"])+"</ul></div>"
    if r["credit"]: extra += f'<p class="credit">{e(r["credit"])}</p>'
    body = f'''<main>
<a class="back" href="../">‹ All recipes</a>
<article>
<div class="top"><div><h1>{e(r["title"])}</h1>
<p class="sub">{e(r["description"])}</p>
<ul class="facts">{"".join(f"<li>{e(x)}</li>" for x in r["facts"])}</ul></div>
<img src="../images/{r["image"]}" alt="Drawing of {e(r["title"])}"></div>
<div class="cols"><div><h2>Ingredients</h2><div class="ing">{ing}</div></div>
<div><h2>Instructions</h2>
<ol>{"".join(f'<li id="step-{i}"><strong>{e(n)}.</strong> {e(t)}</li>' for i,(n,t) in enumerate(r["steps"],1))}</ol>
{extra}</div></div>
</article></main>'''
    (R/slug).mkdir(exist_ok=True); (R/slug/"index.html").write_text(page(r["title"],r["description"],REC,body,"../",head))
    by[r["category"]].append((r["title"],f'<a class="card" href="{slug}/"><img src="images/{r["image"]}" alt="" loading="lazy" width="1000" height="904"><b>{e(r["title"])}</b><span>{e(r["style"])}</span></a>'))
sid = lambda c: c.lower().replace(" & ","-").replace(" ","-")
used = [c for c in CATS if by[c]]
body = f'<header><h1>{e(site)}</h1><p>{e(cfg["tagline"])}</p></header>\n<nav aria-label="Recipe categories"><div>'+"".join(f'<a href="#{sid(c)}">{e(c)}</a>' for c in used)+"</div></nav>\n<main>\n"
body += "\n".join(f'<section id="{sid(c)}"><h2>{e(c)}</h2><div class="grid">{"".join(x for _,x in sorted(by[c]))}</div></section>' for c in used)+"\n</main>"
(R/"index.html").write_text(page(site,cfg["tagline"],MENU,body,""))
print(sum(map(len,by.values())),"recipes built")
