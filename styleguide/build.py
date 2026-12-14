#!/usr/bin/env python3
"""デザインシステム＋スタイルガイドの統合ページを作る。

  python3 styleguide/build.py <www の dist フォルダ>

出力: works/public/design.html と works/public/design-assets/（すべてルートからの絶対パス）。
モジュールは画面写真ではなく実物の HTML と CSS を iframe で載せる。写真は placehold.jp に置き換える。
"""
import copy, html, json, re, shutil, sys
from pathlib import Path

import markdown
from bs4 import BeautifulSoup, Tag

ROOT = Path(__file__).resolve().parent.parent
SG = ROOT / "styleguide"
PUB = ROOT / "works" / "public"
OUT = PUB / "design-assets"
WWW = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/wwwb/www/dist").resolve()
A = "/design-assets"

PH_BG, PH_FG = "e8e5dc", "6b6d66"


def ph(w, h):
    return f"https://placehold.jp/{PH_BG}/{PH_FG}/{int(w)}x{int(h)}.png"


SITE_CSS = {
    "www": [f"{A}/ds/tokens.css", f"{A}/ds/bundle.css", f"{A}/www/base.css"],
    "works": ["/css/tokens.css", "/css/neutuft.css", "/css/site.css"],
    "store": [f"{A}/ds/tokens.css", f"{A}/ds/bundle.css", f"{A}/store/store.css"],
}
SITE_LABEL = {"www": "www.neutuft.jp", "works": "works.neutuft.jp", "store": "store.neutuft.jp"}

# 見本の中だけで効かせる調整（画面いっぱいの高さ・固定配置を外す）
SAMPLE_FIX = """
html,body{min-height:0!important;height:auto!important;overflow-x:hidden}
.nt-hero.is-type,.pt-kv{min-height:560px!important}
.nt-header,.pt-head,.pp-header{position:relative!important;top:auto!important}
dialog[open]{position:relative!important;inset:auto!important;margin:24px auto!important;max-height:none!important}
.site-staging{display:none!important}
"""

REPORT = """<script>
(function(){
  var id=document.documentElement.getAttribute('data-sg-id');
  function h(){
    var r=document.getElementById('sg-root'); if(!r) return;
    var b=r.getBoundingClientRect(); var cs=getComputedStyle(r);
    var v=Math.ceil(b.bottom+window.scrollY+parseFloat(cs.marginBottom||0));
    parent.postMessage({sg:id,h:v},'*');
  }
  addEventListener('load',h); setTimeout(h,300); setTimeout(h,1500);
  if(window.ResizeObserver) new ResizeObserver(h).observe(document.body);
  document.addEventListener('click',function(e){var a=e.target.closest('a,button[type=submit]'); if(a) e.preventDefault();},true);
  document.addEventListener('submit',function(e){e.preventDefault();},true);
})();
</script>"""


def fix_media(node, site):
    """画像を placehold.jp に、動画・地図の iframe を同じ大きさの画像に置き換える。"""
    for s in node.find_all("source"):
        s.decompose()
    for img in node.find_all("img"):
        src = img.get("src", "")
        if src.startswith("/ds/"):
            img["src"] = A + src
            continue
        if src.endswith(".svg") or "placehold.jp" in src:
            if src.endswith(".svg") and not src.startswith(("/", "http", "data:")):
                img["src"] = "/" + src
            continue
        w = img.get("width") or 1200
        h = img.get("height")
        if not h:
            h = int(int(w) * 0.66)
        img["src"] = ph(w, h)
        for k in ("srcset", "sizes", "loading"):
            img.attrs.pop(k, None)
    for fr in node.find_all("iframe"):
        src = fr.get("src", "") or fr.get("data-src", "")
        if "youtube" in src:
            w, h = 360, 640
        else:
            w, h = 1200, 675
        new = BeautifulSoup("", "html.parser").new_tag("img", src=ph(w, h), alt="")
        new["style"] = "display:block;width:100%;height:100%;object-fit:cover"
        if fr.get("class"):
            new["class"] = fr["class"]
        fr.replace_with(new)
    for el in node.find_all(style=True):
        el["style"] = re.sub(r"url\([^)]*\)", f"url({ph(1200, 800)})", el["style"])
    for a in node.find_all("a", href=True):
        if a["href"].startswith("/ds/"):
            a["href"] = A + a["href"]


def wrap_chain(el):
    """要素を、祖先（属性だけ写したもの）の入れ子でくるむ。body は除く。"""
    node = copy.copy(el)
    outer = node
    p = el.parent
    while p is not None and isinstance(p, Tag) and p.name not in ("body", "html", "[document]"):
        shell = BeautifulSoup("", "html.parser").new_tag(p.name, attrs=dict(p.attrs))
        shell.append(outer)
        outer = shell
        p = p.parent
    return outer


def sample_page(sid, site, frag_html, html_attrs, body_attrs, mobile=False):
    css = "\n".join(f'<link rel="stylesheet" href="{h}">' for h in SITE_CSS[site])
    hattrs = " ".join(f'{k}="{html.escape(" ".join(v) if isinstance(v, list) else v)}"' for k, v in html_attrs.items())
    battrs = " ".join(f'{k}="{html.escape(" ".join(v) if isinstance(v, list) else v)}"' for k, v in body_attrs.items())
    return f"""<!doctype html>
<html {hattrs} data-sg-id="{sid}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>{sid}</title>
{css}
<style>{SAMPLE_FIX}</style>
</head>
<body {battrs}>
<div id="sg-root" style="display:flow-root">
{frag_html}
</div>
{REPORT}
</body>
</html>
"""


_soups = {}


def load(site, page):
    key = (site, page)
    if key not in _soups:
        base = WWW if site == "www" else PUB
        _soups[key] = BeautifulSoup((base / page).read_text(encoding="utf-8"), "html.parser")
    return _soups[key]


def build_from_site(mid, u):
    soup = load(u["site"], u["page"])
    found = soup.select(u["sel"])
    if not found:
        raise SystemExit(f"{mid} {u['site']}: {u['sel']} が見つからない")
    el = found[u.get("nth", 0)]
    frag = wrap_chain(el)
    fix_media(frag, u["site"])
    for d in frag.find_all("details") + ([frag] if frag.name == "details" else []):
        if u.get("mobile") or u.get("open"):
            d["open"] = ""
    if u.get("open") == "dialog":
        for d in frag.find_all("dialog") + ([frag] if frag.name == "dialog" else []):
            d["open"] = ""
    html_attrs = {k: v for k, v in soup.html.attrs.items()}
    if u["site"] == "www":
        html_attrs["data-theme"] = html_attrs.get("data-theme", "olive")
    body_attrs = dict(soup.body.attrs) if soup.body else {}
    return str(frag), html_attrs, body_attrs


def store_templates():
    soup = BeautifulSoup((SG / "store" / "fragments.html").read_text(encoding="utf-8"), "html.parser")
    out = {}
    for t in soup.find_all("template"):
        out[t["data-module"]] = t
    return out


def copytree(src, dst):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def main():
    reg = json.loads((SG / "modules.json").read_text(encoding="utf-8"))
    tokens = json.loads((ROOT / "design-system" / "tokens.json").read_text(encoding="utf-8"))

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "sg").mkdir(parents=True)
    (OUT / "dsc").mkdir(parents=True)
    copytree(WWW / "ds", OUT / "ds")
    (OUT / "www").mkdir()
    base_css = next((WWW / "_astro").glob("Base.*.css"))
    (OUT / "www" / "base.css").write_text(base_css.read_text(encoding="utf-8").replace("/ds/", f"{A}/ds/"), encoding="utf-8")
    (OUT / "store").mkdir()
    shutil.copy(SG / "store" / "store.css", OUT / "store" / "store.css")

    # ---- スタイルガイド：モジュールの見本 ----
    stores = store_templates()
    samples = {}  # mid -> list of (site, file, mobile)
    for m in reg["modules"]:
        mid = m["id"]
        for i, u in enumerate(m["use"]):
            site = u["site"]
            mobile = bool(u.get("mobile"))
            if site == "store":
                t = stores.get(mid)
                if t is None:
                    continue
                frag = t.decode_contents()
                mobile = t.has_attr("data-mobile")
                html_attrs = {"lang": "ja", "data-theme": "paper"}
                body_attrs = {"id": t.get("data-body-id", "shopTopPage"), "class": "shop"}
            else:
                frag, html_attrs, body_attrs = build_from_site(mid, u)
            sid = f"{mid}-{site}"
            fn = f"{sid}.html"
            (OUT / "sg" / fn).write_text(sample_page(sid, site, frag, html_attrs, body_attrs, mobile), encoding="utf-8")
            samples.setdefault(mid, []).append((site, f"{A}/sg/{fn}", mobile, sid))

    # ---- デザインシステム：部品の見本 ----
    comps = {}
    blobs = {
        "/_blob/fad8476b22712ce8a6ea053d4639f1a8": f"{A}/ds/logos/neutuft-symbol-white.svg",
        "/_blob/ab9d5e221c29bf08f1e1c114ebf5667a": f"{A}/ds/logos/neutuft-symbol-ink.svg",
    }
    for d in sorted((SG / "ds-previews").iterdir()):
        f = d / "preview.html"
        if not f.exists():
            continue
        src = f.read_text(encoding="utf-8")
        mg = re.search(r'@dsCard group="([^"]+)"', src)
        group = mg.group(1) if mg else "Other"
        for k, v in blobs.items():
            src = src.replace(k, v)
        s = BeautifulSoup(src, "html.parser")
        fix_media(s, "ds")
        body = s.body.decode_contents() if s.body else str(s)
        theme = "olive"
        if s.html and s.html.get("data-theme"):
            theme = s.html["data-theme"]
        extra_head = "".join(str(x) for x in (s.head.find_all(["style", "script"]) if s.head else []))
        sid = f"ds-{d.name}"
        page = sample_page(sid, "store", body, {"lang": "ja", "data-theme": theme}, {}, False)
        page = page.replace(f'<link rel="stylesheet" href="{A}/store/store.css">', "")
        page = page.replace("</head>", extra_head + "</head>")
        page = page.replace("min-height:560px!important", "min-height:420px!important")
        (OUT / "dsc" / f"{d.name}.html").write_text(page, encoding="utf-8")
        comps.setdefault(group, []).append((d.name, f"{A}/dsc/{d.name}.html", sid))

    (PUB / "design.html").write_text(render(reg, samples, comps, tokens), encoding="utf-8")
    n = sum(len(v) for v in samples.values())
    print(f"modules {len(reg['modules'])}, samples {n}, ds components {sum(len(v) for v in comps.values())}")


def esc(s):
    return html.escape(str(s))


def frame(src, sid, mobile=False, label=""):
    cls = "sg-frame is-mobile" if mobile else "sg-frame"
    cap = f'<figcaption>{esc(label)}{"（スマホ幅）" if mobile else ""}</figcaption>' if label else ""
    return f'<figure class="{cls}">{cap}<iframe src="{src}" data-sg="{sid}" title="{esc(sid)}" loading="lazy" height="160"></iframe></figure>'


def render(reg, samples, comps, tokens):
    # ---- DS タブ ----
    readme = (SG / "ds-README.md").read_text(encoding="utf-8")
    guide_html = markdown.markdown(readme, extensions=["tables", "fenced_code"])
    themes = tokens["color"]["themes"]
    swatches = []
    for t in tokens["color"]["tokens"]:
        cells = "".join(
            f'<div class="sw-cell"><span class="sw-chip" style="background:{t["value"][th["id"]]}"></span><span class="sw-hex">{th["id"]} {t["value"][th["id"]]}</span></div>'
            for th in themes)
        swatches.append(f'<li class="sw"><div class="sw-cells">{cells}</div><b>--{esc(t["name"])}</b><p>{esc(t.get("usage", ""))}</p></li>')
    types = []
    for g in tokens["type"]["groups"]:
        fam = tokens["type"]["families"][g["family"]]
        for st in g["styles"]:
            style = f'font-family:{esc(fam)};font-size:{st["fontSize"]};line-height:{st["lineHeight"]};font-weight:{st["fontWeight"]};letter-spacing:{st.get("letterSpacing", "0")}'
            types.append(f'<li class="ty"><div class="ty-meta"><b>{esc(st["name"])}</b><span>{esc(g["name"])} / {st["fontSize"]} / {st["fontWeight"]}</span></div><p class="ty-sample" style="{style}">{esc(st.get("sample", ""))}</p><p class="ty-use">{esc(st.get("usage", ""))}</p></li>')
    spaces = "".join(
        f'<li class="sp"><span><span class="sp-bar" style="width:{t["value"]}"></span></span><b>--{esc(t["name"])}</b><span>{t["value"]}</span><span>{esc(t.get("usage", ""))}</span></li>'
        for t in tokens["spacing"]["tokens"])
    logos = "".join(
        f'<figure class="logo {cls}"><img src="{A}/ds/logos/{fn}" alt="" width="64" height="64"><figcaption>{fn}</figcaption></figure>'
        for fn, cls in [("neutuft-symbol-ink.svg", "on-paper"), ("neutuft-symbol-white.svg", "on-olive")])
    order = ["Layout", "Navigation", "Content", "Media", "Actions", "Forms", "Status", "Typography", "Other"]
    comp_html = []
    comp_nav = []
    for g in sorted(comps, key=lambda x: order.index(x) if x in order else 99):
        comp_nav.append(f'<a href="#dsc-{g}">{g}</a>')
        items = "".join(f'<section class="dsc" id="dsc-{n}"><h4>{n}</h4>{frame(src, sid)}</section>' for n, src, sid in comps[g])
        comp_html.append(f'<section class="dsc-group" id="dsc-{g}"><h3>{g}<span>{len(comps[g])}</span></h3>{items}</section>')

    # ---- SG タブ ----
    groups = {g["key"]: g for g in reg["groups"]}
    sg_html, sg_nav = [], []
    for key, g in groups.items():
        mods = [m for m in reg["modules"] if m["id"].startswith(key + "-")]
        sg_nav.append(f'<a href="#sg-{key}">{key} {esc(g["name"])}</a>')
        cards = []
        for m in mods:
            sites = "".join(f'<span class="site-tag is-{u["site"]}">{u["site"]}</span>' for u in m["use"])
            frames = "".join(frame(src, sid, mob, SITE_LABEL[site]) for site, src, mob, sid in samples.get(m["id"], []))
            cards.append(f'<article class="mod" id="{m["id"]}"><header class="mod-head"><a class="mod-id" href="#{m["id"]}">{m["id"]}</a><h4>{esc(m["name"])}</h4><div class="mod-sites">{sites}</div><p>{esc(m.get("note", ""))}</p></header><div class="mod-frames">{frames}</div></article>')
        sg_html.append(f'<section class="sg-group" id="sg-{key}"><h3>{key}<span class="g-name">{esc(g["name"])}</span></h3><p class="g-note">{esc(g.get("note", ""))}</p>{"".join(cards)}</section>')
    index_rows = "".join(
        f'<tr><td><a href="#{m["id"]}">{m["id"]}</a></td><td>{esc(m["name"])}</td><td>{" ".join(sorted({u["site"] for u in m["use"]}))}</td></tr>'
        for m in reg["modules"])

    return f"""<!doctype html>
<html lang="ja" data-theme="paper">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Neutuft デザインシステム／スタイルガイド</title>
<link rel="stylesheet" href="{A}/ds/tokens.css">
<link rel="stylesheet" href="{A}/ds/bundle.css">
<style>
body{{margin:0;background:var(--surface);color:var(--ink);font-family:var(--font-serif)}}
.dg-top{{position:sticky;top:0;z-index:10;background:var(--brand-olive);color:#fff}}
.dg-top .in{{max-width:1280px;margin:0 auto;padding:0 24px;display:flex;align-items:center;gap:24px;height:64px}}
.dg-top h1{{font-size:16px;font-weight:500;margin:0;letter-spacing:.04em;display:flex;gap:12px;align-items:center}}
.dg-top h1 img{{width:24px;height:24px}}
.dg-tabs{{display:flex;gap:0;margin-left:auto;height:100%}}
.dg-tabs button{{all:unset;cursor:pointer;padding:0 20px;font-family:var(--font-sans);font-size:14px;letter-spacing:.06em;color:rgba(255,255,255,.7);border-bottom:2px solid transparent;display:flex;align-items:center}}
.dg-tabs button[aria-selected=true]{{color:#fff;border-bottom-color:#fff}}
.dg-sub{{background:var(--surface-sunken);border-bottom:1px solid var(--line-soft)}}
.dg-sub .in{{max-width:1280px;margin:0 auto;padding:10px 24px;display:flex;flex-wrap:wrap;gap:6px 18px;font-family:var(--font-sans);font-size:13px}}
.dg-sub a{{color:var(--ink-muted);text-decoration:none}} .dg-sub a:hover{{color:var(--ink);text-decoration:underline}}
main{{max-width:1280px;margin:0 auto;padding:32px 24px 128px}}
[role=tabpanel][hidden]{{display:none}}
h2.dg-h{{font-size:24px;font-weight:500;margin:64px 0 8px;padding-top:24px;border-top:1px solid var(--line)}}
h2.dg-h:first-child{{margin-top:16px}}
.dg-lead{{color:var(--ink-muted);margin:0 0 32px;font-size:14px}}
.dg-guide{{max-width:760px;font-size:15px;line-height:1.9}}
.dg-guide h1{{font-size:24px;font-weight:500}} .dg-guide h2{{font-size:20px;font-weight:500;margin-top:48px}} .dg-guide h3{{font-size:17px;font-weight:500;margin-top:32px}}
.dg-guide table{{border-collapse:collapse;font-size:14px;margin:16px 0}} .dg-guide td,.dg-guide th{{border-top:1px solid var(--line-soft);padding:6px 12px 6px 0;text-align:left;vertical-align:top}}
.dg-guide code{{font-family:ui-monospace,monospace;font-size:.88em;background:var(--surface-sunken);padding:1px 4px}}
details.dg-fold > summary{{cursor:pointer;font-family:var(--font-sans);font-size:14px;color:var(--ink-muted);margin-bottom:16px}}
ul.sws,ul.tys,ul.sps{{list-style:none;margin:0;padding:0;display:grid;gap:16px}}
ul.sws{{grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}}
.sw b{{display:block;font-family:ui-monospace,monospace;font-size:13px;font-weight:400;margin-top:8px}} .sw p{{margin:4px 0 0;font-size:13px;color:var(--ink-muted);line-height:1.7}}
.sw-cells{{display:flex}} .sw-cell{{flex:1}} .sw-chip{{display:block;height:56px;border:1px solid var(--line-soft)}} .sw-hex{{font-family:ui-monospace,monospace;font-size:11px;color:var(--ink-subtle)}}
.ty{{border-top:1px solid var(--line-soft);padding-top:12px;display:grid;grid-template-columns:220px 1fr;gap:4px 24px}}
.ty-meta b{{display:block;font-family:ui-monospace,monospace;font-weight:400;font-size:13px}} .ty-meta span{{font-size:12px;color:var(--ink-subtle);font-family:var(--font-sans)}}
.ty-sample{{margin:0}} .ty-use{{grid-column:2;margin:0;font-size:13px;color:var(--ink-muted)}}
.sp{{display:grid;grid-template-columns:140px 110px 60px 1fr;align-items:center;gap:16px;font-size:13px}} .sp-bar{{display:block;height:12px;background:var(--brand-olive)}} .sp b{{font-family:ui-monospace,monospace;font-weight:400}} .sp span:last-child{{color:var(--ink-muted)}}
.logos{{display:flex;gap:16px}} .logo{{margin:0;padding:32px;display:grid;justify-items:center;gap:12px;font-size:12px;font-family:var(--font-sans)}} .logo.on-paper{{background:var(--surface-raised);border:1px solid var(--line-soft)}} .logo.on-olive{{background:var(--brand-olive);color:#fff}}
.dsc-group h3,.sg-group h3{{font-size:20px;font-weight:500;margin:56px 0 16px;display:flex;align-items:baseline;gap:12px}}
.dsc-group h3 span{{font-size:13px;color:var(--ink-subtle);font-family:var(--font-sans)}}
.dsc{{margin:0 0 24px}} .dsc h4{{font-family:ui-monospace,monospace;font-weight:400;font-size:13px;margin:0 0 6px;color:var(--ink-muted)}}
.sg-frame{{margin:0}} .sg-frame figcaption{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle);margin:0 0 6px;letter-spacing:.04em}}
.sg-frame iframe{{display:block;width:100%;border:1px solid var(--line-soft);background:#fff}}
.sg-frame.is-mobile iframe{{width:390px;max-width:100%}}
.g-name{{font-size:20px}} .g-note{{margin:-8px 0 24px;color:var(--ink-muted);font-size:14px}}
.mod{{border-top:1px solid var(--line);padding:24px 0 40px}}
.mod-head{{display:grid;grid-template-columns:auto 1fr;gap:4px 16px;align-items:baseline;margin-bottom:16px}}
.mod-id{{font-family:"EB Garamond",serif;font-size:28px;color:var(--ink);text-decoration:none;grid-row:span 2}}
.mod-head h4{{margin:0;font-size:18px;font-weight:500}}
.mod-sites{{grid-column:2;display:flex;gap:6px}}
.mod-head p{{grid-column:2;margin:4px 0 0;font-size:14px;color:var(--ink-muted);max-width:720px}}
.site-tag{{font-family:var(--font-sans);font-size:11px;padding:1px 8px;border:1px solid var(--line-soft);letter-spacing:.04em}}
.site-tag.is-www{{background:#42443f;color:#fff;border-color:#42443f}} .site-tag.is-store{{background:#fff}}
.mod-frames{{display:grid;gap:24px}}
.sg-index{{border-collapse:collapse;font-size:14px;width:100%;max-width:640px}} .sg-index td{{border-top:1px solid var(--line-soft);padding:6px 12px 6px 0}} .sg-index td:first-child a{{font-family:"EB Garamond",serif;font-size:16px}} .sg-index td:last-child{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle)}}
@media (max-width:700px){{.dg-top h1 span{{display:none}} .ty{{grid-template-columns:1fr}} .ty-use{{grid-column:1}} .sp{{grid-template-columns:140px 1fr}}}}
</style>
</head>
<body>
<div class="dg-top"><div class="in">
<h1><img src="{A}/ds/logos/neutuft-symbol-white.svg" alt="">Neutuft<span>デザインシステム／スタイルガイド</span></h1>
<div class="dg-tabs" role="tablist">
<button role="tab" id="tab-ds" aria-controls="ds" aria-selected="true">デザインシステム</button>
<button role="tab" id="tab-sg" aria-controls="sg" aria-selected="false">スタイルガイド</button>
</div></div></div>
<div class="dg-sub" data-for="ds"><div class="in"><a href="#ds-guide">ガイドライン</a><a href="#ds-color">カラー</a><a href="#ds-type">文字</a><a href="#ds-space">余白</a><a href="#ds-logo">ロゴ</a>{"".join(comp_nav)}</div></div>
<div class="dg-sub" data-for="sg" hidden><div class="in"><a href="#sg-index">ID一覧</a>{"".join(sg_nav)}</div></div>
<main>
<section role="tabpanel" id="ds" aria-labelledby="tab-ds">
<h2 class="dg-h" id="ds-guide">ガイドライン</h2>
<p class="dg-lead">デザインシステムの考え方と決まりごと。全文は開いて読む。</p>
<details class="dg-fold"><summary>ガイドラインの全文を開く</summary><div class="dg-guide">{guide_html}</div></details>
<h2 class="dg-h" id="ds-color">カラー</h2>
<p class="dg-lead">テーマは {" / ".join(esc(t["name"]) for t in themes)}。左がそれぞれのテーマでの値。</p>
<ul class="sws">{"".join(swatches)}</ul>
<h2 class="dg-h" id="ds-type">文字</h2>
<ul class="tys">{"".join(types)}</ul>
<h2 class="dg-h" id="ds-space">余白・角</h2>
<p class="dg-lead">{esc(tokens["spacing"].get("note", ""))} {esc(tokens["radius"].get("note", ""))}</p>
<ul class="sps">{spaces}</ul>
<h2 class="dg-h" id="ds-logo">ロゴ</h2>
<div class="logos">{logos}</div>
<h2 class="dg-h" id="ds-components">コンポーネント</h2>
<p class="dg-lead">デザインシステムの部品をそのまま表示している。写真はダミー画像。</p>
{"".join(comp_html)}
</section>
<section role="tabpanel" id="sg" aria-labelledby="tab-sg" hidden>
<h2 class="dg-h" id="sg-index">ID一覧</h2>
<p class="dg-lead">www・works・store で共通のモジュールID。ページの構成は「L-01 → H-03 → S-02（C-06）…」のようにIDで指定する。各モジュールは実サイトの HTML と CSS をそのまま表示している（写真は placehold.jp のダミー）。</p>
<table class="sg-index">{index_rows}</table>
{"".join(sg_html)}
</section>
</main>
<script>
(function(){{
  var tabs=document.querySelectorAll('[role=tab]');
  function show(id,scroll){{
    tabs.forEach(function(t){{var on=t.getAttribute('aria-controls')===id;t.setAttribute('aria-selected',on);document.getElementById(t.getAttribute('aria-controls')).hidden=!on;}});
    document.querySelectorAll('.dg-sub').forEach(function(s){{s.hidden=s.getAttribute('data-for')!==id;}});
  }}
  function fromHash(){{
    var h=location.hash.slice(1); if(!h) return show('ds');
    var el=document.getElementById(h); if(!el) return;
    var p=el.closest('[role=tabpanel]'); if(p) show(p.id);
    if(h!=='ds'&&h!=='sg') setTimeout(function(){{el.scrollIntoView();}},50);
  }}
  tabs.forEach(function(t){{t.addEventListener('click',function(){{var id=t.getAttribute('aria-controls');history.replaceState(null,'','#'+id);show(id);window.scrollTo(0,0);}});}});
  addEventListener('hashchange',fromHash); fromHash();
  addEventListener('message',function(e){{
    var d=e.data; if(!d||!d.sg) return;
    document.querySelectorAll('iframe[data-sg="'+d.sg+'"]').forEach(function(f){{
      var h=Math.min(Math.max(d.h,40),4000); if(Math.abs((+f.getAttribute('height'))-h)>2) f.setAttribute('height',h);
    }});
  }});
}})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
