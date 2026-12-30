"""Build index.html and one page per recipe from data/*.json."""
import json, pathlib
from html import escape as e
R = pathlib.Path(__file__).parent
cfg = json.loads((R/"config.json").read_text())
base = cfg["base_url"].rstrip("/")
CSS = """:root{--bg:#fbf6ee;--panel:#f3eadc;--ink:#2b211c;--mute:#6b5b51;--green:#34522c;--line:#e0d2bd}
@media(prefers-color-scheme:dark){:root{--bg:#1d1916;--panel:#2a2420;--ink:#f5ede2;--mute:#c0b1a3;--green:#a9c78f;--line:#463c34}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.55 -apple-system,system-ui,sans-serif}
main{max-width:760px;margin:auto;padding:24px 20px 60px}h1{font:700 2.2rem/1.15 Georgia,serif;margin:.4em 0 .2em}
h2{font:700 1.4rem Georgia,serif;color:var(--green);margin:1.6em 0 .5em}a{color:var(--green)}
img{width:100%;height:auto;border-radius:14px;display:block}.sub,.credit{color:var(--mute)}
.facts{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}.facts li{background:var(--panel);border-radius:8px;padding:6px 12px;font-size:.9rem}
.ing{background:var(--panel);border-radius:14px;padding:8px 20px;list-style:none;margin:0}.ing li{padding:9px 0;border-bottom:1px solid var(--line)}.ing li:last-child{border:0}
ol li{margin-bottom:14px;padding-left:6px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px;margin-top:24px}
.card{background:var(--panel);border-radius:14px;overflow:hidden;text-decoration:none;color:var(--ink)}.card img{border-radius:0}.card b{display:block;padding:12px 16px 2px;font-family:Georgia,serif;font-size:1.15rem}.card span{display:block;padding:0 16px 14px;color:var(--mute);font-size:.9rem}
"""
def page(title, desc, body, head=""):
    robots = "" if cfg["search_engines"] else '<meta name="robots" content="noindex">\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}{head}<style>{CSS}</style>
</head>
<body><main>
{body}
</main></body>
</html>
'''
cards = []
for f in sorted((R/"data").glob("*.json")):
    r = json.loads(f.read_text()); slug = f.stem
    url = f"{base}/{slug}/" if base else ""
    img = f"{base}/images/{r['image']}" if base else f"../images/{r['image']}"
    ld = {"@context":"https://schema.org","@type":"Recipe","name":r["title"],"description":r["description"],"image":[img],
          "author":{"@type":"Organization","name":cfg["site_name"]},"recipeCategory":r["category"],
          "recipeYield":f"{r['servings']} servings","cookTime":f"PT{r['cook_minutes']}M","recipeIngredient":r["ingredients"],
          "recipeInstructions":[{"@type":"HowToStep","position":i,"name":n,"text":t,**({"url":f"{url}#step-{i}"} if url else {})} for i,(n,t) in enumerate(r["steps"],1)]}
    head = (f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n' if url else "")
    head += f'<meta property="og:title" content="{e(r["title"])}">\n<meta property="og:image" content="{img}">\n'
    head += '<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False).replace("</","<\\/")+"</script>\n"
    body = f'''<p><a href="../">All recipes</a></p>
<article>
<img src="../images/{r['image']}" alt="Drawing of {e(r['title'])}" width="1200" height="800">
<h1>{e(r['title'])}</h1>
<p class="sub">{e(r['description'])}</p>
<ul class="facts">{"".join(f"<li>{e(x)}</li>" for x in r["facts"])}</ul>
<h2>Ingredients</h2>
<ul class="ing">{"".join(f"<li>{e(x)}</li>" for x in r["ingredients"])}</ul>
<h2>Instructions</h2>
<ol>{"".join(f'<li id="step-{i}"><strong>{e(n)}.</strong> {e(t)}</li>' for i,(n,t) in enumerate(r["steps"],1))}</ol>
<p><strong>Tip:</strong> {e(r["note"])}</p>
<p class="credit">{e(r["credit"])}</p>
</article>'''
    (R/slug).mkdir(exist_ok=True); (R/slug/"index.html").write_text(page(r["title"],r["description"],body,head))
    cards.append(f'<a class="card" href="{slug}/"><img src="images/{r["image"]}" alt="" width="1200" height="800"><b>{e(r["title"])}</b><span>{e(r["category"])}</span></a>')
(R/"index.html").write_text(page(cfg["site_name"],"Our family recipes",f'<h1>{e(cfg["site_name"])}</h1>\n<div class="grid">{"".join(cards)}</div>'))
print(len(cards),"recipe(s) built")
