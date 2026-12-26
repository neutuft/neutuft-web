#!/usr/bin/env python3
"""デザインシステム＋スタイルガイドの統合ページを作る。

  python3 styleguide/build.py <www の dist フォルダ>

出力: works/public/design.html と works/public/design-assets/（すべてルートからの絶対パス）。
モジュールは画面写真ではなく実物の HTML と CSS を iframe で載せる。写真は placehold.jp に置き換える。
"""
import subprocess, copy, hashlib, html, json, re, shutil, sys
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
    "works": [f"{A}/works/tokens.css", f"{A}/works/neutuft.css", f"{A}/works/site.css"],
    "store": [f"{A}/ds/tokens.css", f"{A}/ds/bundle.css", f"{A}/store/store.css"],
}
SHOW = {"works": "biz"}  # 表示名（内部キーは works のまま）
SITE_LABEL = {"www": "www.neutuft.jp", "works": "biz.neutuft.jp", "store": "store.neutuft.jp"}

# 見本の中だけで効かせる調整（画面いっぱいの高さ・固定配置を外す）
SAMPLE_FIX = """
html,body{min-height:0!important;height:auto!important;overflow-x:hidden}
.nt-hero.is-type,.pt-kv{min-height:560px!important}
.nt-header,.pt-head,.pp-header{position:relative!important;top:auto!important}
dialog[open]{position:relative!important;inset:auto!important;margin:24px auto!important;max-height:none!important}
.site-staging{display:none!important}
.nt-wsdock{position:relative!important;inset:auto!important;right:auto!important;bottom:auto!important;margin:24px!important}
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
  var orig=null;
  addEventListener('message',function(e){
    var m=e.data&&e.data.sgMode; if(!m) return;
    var els=[document.documentElement].concat([].slice.call(document.querySelectorAll('[data-theme]')));
    if(!orig) orig=els.map(function(x){return x.getAttribute('data-theme');});
    els.forEach(function(x,i){ if(m==='site'){ if(orig[i]===null) x.removeAttribute('data-theme'); else x.setAttribute('data-theme',orig[i]); } else x.setAttribute('data-theme',m); });
    setTimeout(h,50);
  });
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
<style>{SAMPLE_FIX}
/* C・A・F の見本は2カラムの右列に入る前提：祖先のレイアウト余白を消す */
.sg-flat [data-sg-target] {{ margin-left: 0 !important; }}
.sg-flat :has([data-sg-target]) {{ padding-top: 0 !important; padding-bottom: 0 !important; margin-top: 0 !important; margin-left: 0 !important; border-top: 0 !important; min-height: 0 !important; }}
.sg-flat .nt-grid:has([data-sg-target]) > *, .sg-flat [class*="grid"]:has([data-sg-target]) > * {{ grid-column: 1 / -1 !important; }}
</style>
</head>
<body {battrs}>
<div id="sg-root" class="{'sg-flat' if sid[:1] in 'CAF' else ''}" style="display:flow-root">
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
        print(f"[skip] {mid} {u['site']} {u['page']}: {u['sel']} が見つからない")
        return None
    el = found[u.get("nth", 0)]
    el["data-sg-target"] = ""
    frag = wrap_chain(el)
    del el["data-sg-target"]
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
    make_brand()
    copytree(WWW / "ds", OUT / "ds")
    # スライドとA4の見本（正本は templates/。ここでは写すだけ：2026-12-20）
    for sub, files in (("slides", ("index.html", "deck.css")), ("a4", ("index.html",))):
        (OUT / "templates" / sub).mkdir(parents=True)
        for fn in files:
            shutil.copy(ROOT / "templates" / sub / fn, OUT / "templates" / sub / fn)
    # biz は cleanUrls・trailingSlash:false なので …/slides/index.html は …/slides に転送され、
    # 相対の deck.css が /design-assets/templates/deck.css を指して読めなくなる。絶対パスに書き換える
    deck = OUT / "templates" / "slides" / "deck.css"
    sp = OUT / "templates" / "slides" / "index.html"
    st = sp.read_text(encoding="utf-8")
    assert 'href="deck.css"' in st
    sp.write_text(st.replace('href="deck.css"', f'href="{A}/templates/slides/deck.css?v={hashlib.md5(deck.read_bytes()).hexdigest()[:8]}"'), encoding="utf-8")
    shutil.copy(ROOT / "design-system" / "bundle.css", OUT / "ds" / "bundle.css")  # このブランチの原本を使う
    # biz（このページ）と store には演出を入れない（Hisato 2026-12-26）。www の「ページの出入り」の演出を、写しの末尾で打ち消す
    with open(OUT / "ds" / "bundle.css", "a", encoding="utf-8") as f:
        f.write("\n/* biz・store の見本では演出を出さない（build.py が追加。原本の design-system/bundle.css には入れない） */\n"
                "@keyframes nt-mist-in { from { opacity: 1; } to { opacity: 1; } }\n"
                "@keyframes nt-mist-out { from { opacity: 1; } to { opacity: 1; } }\n"
                ".nt-reveal { opacity: 1 !important; filter: none !important; transform: none !important; }\n")
    subprocess.run(["node", str(ROOT / "scripts" / "build-tokens.mjs")], check=True, capture_output=True)
    shutil.copy(ROOT / "design-system" / "tokens.css", OUT / "ds" / "tokens.css")
    (OUT / "www").mkdir()
    # www は 2026-12-15 から DS の CSS だけで組まれ、固有の CSS を持たない（無ければ空にする）
    base_css = next((WWW / "_astro").glob("Base.*.css"), None) if (WWW / "_astro").exists() else None
    (OUT / "www" / "base.css").write_text(base_css.read_text(encoding="utf-8").replace("/ds/", f"{A}/ds/") if base_css else "", encoding="utf-8")
    # works の見本は、本番の works の CSS ではなくこの版の写しを読む（DS だけを公開できるように）
    (OUT / "works").mkdir()
    for c in ("tokens.css", "neutuft.css", "site.css"):
        t = (PUB / "css" / c).read_text(encoding="utf-8").replace('url("../fonts/', 'url("/fonts/')
        (OUT / "works" / c).write_text(t, encoding="utf-8")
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
                html_attrs = {"lang": "ja", "data-theme": "neutral"}  # store のライトモードは Neutral（2026-12-20）
                body_attrs = {"id": t.get("data-body-id", "shopTopPage"), "class": "shop"}
            else:
                r = build_from_site(mid, u)
                if r is None:
                    continue
                frag, html_attrs, body_attrs = r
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
    # CDN キャッシュ対策：bundle.css / tokens.css に内容のハッシュを付ける
    for css in ("bundle.css", "tokens.css"):
        cp = OUT / "ds" / css
        if cp.exists():
            hv = hashlib.md5(cp.read_bytes()).hexdigest()[:8]
            for f in [PUB / "design.html", *OUT.rglob("*.html")]:
                t = f.read_text(encoding="utf-8")
                t2 = re.sub(r'(ds/' + css.replace(".", r"\.") + r')(\?v=[0-9a-f]+)?"', rf'\1?v={hv}"', t)
                if t2 != t:
                    f.write_text(t2, encoding="utf-8")
    # 見本 iframe のキャッシュ対策：参照先 HTML の内容ハッシュを ?v= に付ける
    dp = PUB / "design.html"
    def _v(m):
        f = PUB / m.group(1).lstrip("/")
        return f'src="{m.group(1)}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}"' if f.exists() else m.group(0)
    dp.write_text(re.sub(r'src="(/design-assets/[^"?]+\.html)(?:\?v=[0-9a-f]+)?"', _v, dp.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"modules {len(reg['modules'])}, samples {n}, ds components {sum(len(v) for v in comps.values())}")


BRAND_PHOTOS = [
    ("workshop-kv.webp", "絨毯づくりの技法で座布団をつくるワークショップ（図案カードと作品）"),
    ("workshop-participants-02.webp", "ワークショップの様子（制作中の参加者）"),
    ("venue.webp", "会場の工作室 もくもくはりねずみ（文京区水道）"),
    ("tufting.webp", "タフティングの技法（タフティングガンで糸を打ち込む様子）"),
    ("cushion-01.webp", "ワークショップの作品（座布団）1"),
    ("cushion-02.webp", "ワークショップの作品（座布団）2"),
    ("cushion-03.webp", "ワークショップの作品（座布団）3"),
    ("profile-portrait.webp", "代表 土屋 恒人（肖像）Photo：Tsunaki Mizunoya"),
    ("profile-full.webp", "代表 土屋 恒人（全身）Photo：Tsunaki Mizunoya"),
]
CONTACT_NOTE = ('<p class="ba-note">ご使用の際は、事前にお問い合わせフォームから「ブランドアセット利用申請」としてご連絡ください。</p>'
                '<ul class="ba-links"><li><a href="https://forms.gle/FD72Z1HgcTcabWZb6" target="_blank" rel="noopener">お問い合わせフォーム ↗</a></li></ul>')


def make_brand():
    """ブランドアセット（ロゴ・写真・紹介テキスト）を design-assets/brand に置き、まとめた zip も作る。"""
    import zipfile
    src = SG / "brand"
    dst = OUT / "brand"
    (dst / "logos").mkdir(parents=True)
    (dst / "photos").mkdir()
    for f in sorted((src / "logos").iterdir()):
        shutil.copy(f, dst / "logos" / f.name)
    for fn, _ in BRAND_PHOTOS:
        own = src / "photos" / fn
        shutil.copy(own if own.exists() else PUB / "images" / fn, dst / "photos" / fn)
    t = json.loads((src / "texts.json").read_text(encoding="utf-8"))
    lines = ["Neutuft 紹介テキスト", "ご使用の際は、事前にお問い合わせフォーム（https://forms.gle/FD72Z1HgcTcabWZb6）から「ブランドアセット利用申請」としてご連絡ください。", ""]
    lines += [f"{k}：{v}" for k, v in t["names"]] + [""]
    for sk, sv in t["subjects"].items():
      lines += [f"【{sv}】", ""]
      for x in [y for y in t["texts"] if y["subject"] == sk]:
        lines += [f"■ {x['label']}（{len(x['text'].replace(chr(10), ''))}字）", f"用途：{x['use']}", x["text"], ""]
    (dst / "neutuft-texts.txt").write_text("\n".join(lines), encoding="utf-8")
    with zipfile.ZipFile(dst / "neutuft-brand-assets.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(dst.rglob("*")):
            if f.is_file() and f.suffix != ".zip":
                z.write(f, "neutuft-brand-assets/" + str(f.relative_to(dst)))


def brand_html():
    t = json.loads((SG / "brand" / "texts.json").read_text(encoding="utf-8"))
    B = f"{A}/brand"
    logos = []
    for kind, label in (("logo", "シンボル＋名前"), ("symbol", "シンボル")):
        for col, cl, bg in (("ink", "オリーブ", "#f3f1ea"), ("white", "白", "#42443f")):
            n = f"neutuft-{kind}-{col}"
            logos.append(f'<figure class="ba-logo"><div style="background:{bg}"><img src="{B}/logos/{n}.svg" alt="{label}（{cl}）"></div>'
                         f'<figcaption>{label}（{cl}）<span><a href="{B}/logos/{n}.svg" download>SVG</a><a href="{B}/logos/{n}.png" download>PNG</a></span></figcaption></figure>')
    photos = "".join(f'<figure class="ba-photo"><img src="{B}/photos/{fn}" alt="{esc(alt)}" loading="lazy"><figcaption>{esc(alt)}<span><a href="{B}/photos/{fn}" download>ダウンロード</a></span></figcaption></figure>' for fn, alt in BRAND_PHOTOS)
    names = "".join(f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in t["names"])
    def cell(x):
        n = len(x["text"].replace(chr(10), ""))
        return (f'<dd><p class="ba-body" id="bt-{x["id"]}">{esc(x["text"]).replace(chr(10), "<br>")}</p>'
                f'<p class="ba-meta">{n}字<button type="button" class="ba-copy" data-target="bt-{x["id"]}">コピー</button></p></dd>')
    AUD = (("c", "toC 向け"), ("b", "toB 向け"))
    def table(sk, sv):
        by = {x["id"]: x for x in t["texts"]}
        VER = (("n", "通常版"), ("s", "ショート版（80字以内）"))
        rows = "".join(f'<dt>{lab}・{vl}</dt>{cell(by[f"{sk}-{a}-{v}"])}' for a, lab in AUD for v, vl in VER)
        return (f'<h5 class="ba-sub">{esc(sv)}</h5><dl class="nt-spec ba-table" data-module="C-09">{rows}</dl>')
    texts = "".join(table(sk, sv) for sk, sv in t["subjects"].items())
    return badge(
        '<div class="dg-text"><p>Neutuft の紹介に用いる素材です。協業パートナー、取材・イベント等で Neutuft を紹介される方を対象としています。</p>'
        f'{CONTACT_NOTE}'
        f'<p><a class="nt-btn nt-btn-primary" href="{B}/neutuft-brand-assets.zip" download>一括ダウンロード（zip）</a></p></div>'
        '<h4 class="ba-h">ロゴ</h4><div class="dg-text"><p>SVG が正本です。PNG は SVG から書き出したもので、SVG を扱えない場合に用います。形状・比率の変更は不可です。色はオリーブと白の2種で、明るい背景にはオリーブ、暗い背景および写真上には白を用います。</p></div>'
        f'<div class="ba-grid">{"".join(logos)}</div>'
        '<h4 class="ba-h">写真</h4><div class="dg-text"><p>文字・フィルターを重ねず、無加工で使用してください。参加者が写った写真は、掲載の許諾を得たものです。</p></div>'
        f'<div class="ba-grid">{photos}</div>'
        '<h4 class="ba-h">紹介テキスト</h4><div class="dg-text"><p>題材（Neutuft・ワークショップ・代表者）ごとに、toC 向け／toB 向け、通常版／ショート版（80字以内）の4種を用意しています。用途と文字数に応じて選択してください。文言の変更を希望される場合はご相談ください。</p>'
        f'<ul class="ba-links"><li><a href="{B}/neutuft-texts.txt" download>テキストファイルをダウンロード</a></li></ul>'
        f'<table class="tk">{names}</table></div>{texts}'
        '<script>document.querySelectorAll(".ba-copy").forEach(function(b){b.addEventListener("click",function(){var t=document.getElementById(b.dataset.target).innerText;navigator.clipboard.writeText(t).then(function(){b.textContent="コピーしました";setTimeout(function(){b.textContent="コピー"},1500)})})});</script>'
    )


def esc(s):
    return html.escape(str(s))


STATUS = {"案": "is-draft", "未定": "is-open", "確定": "is-ready"}


def badge(h):
    return re.sub(r"〔(案|未定|確定)〕", lambda m: f'<span class="st-badge {STATUS[m.group(1)]}">{m.group(1)}</span>', h)


def md(s):
    s = re.sub(r"^### (.*)$", r"#### \1", s, flags=re.M)
    return badge(markdown.markdown(s, extensions=["tables", "fenced_code"]).replace("<table>", "<table class=\"tk\">"))


def frame(src, sid, mobile=False, label=""):
    cls = "sg-frame is-mobile" if mobile else "sg-frame"
    cap = f'<figcaption>{esc(label)}{"（スマホ幅）" if mobile else ""}</figcaption>' if label else ""
    return f'<figure class="{cls}">{cap}<div class="sg-box"><iframe src="{src}" data-sg="{sid}" title="{esc(sid)}" loading="lazy" height="160"></iframe></div></figure>'


# デジタル庁デザインシステムのコンポーネントのうち、まだ Neutuft にないもの（2026-12-15 時点）
DADS_GAP = [
    ("緊急時バナー", "おしらせ帯（G-05）はあるが、休講などの緊急用の型はない。"),
    ("テーブルコントロール", ""),
    ("ボトムナビゲーション", ""),
    ("メニューリストボックス", ""),
    ("ユーティリティリンク", ""),
    ("リソースリスト", "リスト（C-08）が近い。"),
]


def render(reg, samples, comps, tokens):
    readme = (SG / "ds-README.md").read_text(encoding="utf-8")
    parts = re.split(r"^## ", readme, flags=re.M)
    intro_md = parts[0].strip()
    sec = {}
    for p in parts[1:]:
        head, _, body = p.partition("\n")
        sec[head.strip()] = body.strip()
    comp_src = {n: (src, sid) for g in comps.values() for n, src, sid in g}

    toc = []  # (level, id, label, number)
    cnt = [0, 0]

    def h2(i, t):
        cnt[0] += 1; cnt[1] = 0
        n = str(cnt[0])
        toc.append((1, i, t, n))
        return ("H2", i, t, n)

    def h3(i, t):
        cnt[1] += 1
        n = f"{cnt[0]}-{cnt[1]}"
        toc.append((2, i, t, n))
        return ("H3", i, t, n)

    out = []
    # ---- はじめに ----
    out.append(h2("introduction", "はじめに"))
    out.append(f'<div class="dg-text">{md(intro_md)}</div>')
    out.append(h3("design-system", "デザインシステムとは"))
    out.append('<div class="dg-text"><p>制作者・媒体を問わず、一貫した Neutuft の表現を実現するための共通基盤です。目的は次の3点です。</p>'
               '<ul><li>一貫性：全ての媒体で同一のブランドとして認識される表現を保つ。</li>'
               '<li>協業：協業パートナーが都度の確認なしに判断・制作できる状態をつくる。</li>'
               '<li>継続性：判断の工数を減らし、小規模な体制でも品質を保った発信を続ける。</li></ul>'
               '<p>規則は網羅性より判断の明確さを優先し、必要が生じた時点で追加します。</p></div>')
    out.append(h3("how-to-use", "使い方"))
    out.append('<div class="dg-text"><h4>対象者</h4><ul>'
               '<li>Neutuft の代表（制作・運営の当事者）</li>'
               '<li>協業パートナー（デザイナー、エンジニア、印刷・映像の制作者）</li>'
               '<li>取材・イベント等で Neutuft を紹介する方</li>'
               '<li>文章・コードを生成する生成AI（指示に添える基準として）</li></ul>'
               '<h4>対象ワークフロー</h4><ul>'
               '<li>ウェブサイト（www・biz・store）のページ新設・改修</li>'
               '<li>チラシ・冊子・名刺など印刷物の制作</li>'
               '<li>SNS の投稿画像・映像の制作</li>'
               '<li>紹介文・告知文・案内文の執筆</li>'
               '<li>外部への素材（ロゴ・写真・紹介文）の提供</li></ul>'
               '<h4>使用するシーン例</h4><ul>'
               '<li>新しいワークショップのページを作る：ページ構成をコンポーネントIDで指定し、既存の部品で組む。</li>'
               '<li>チラシのデザインを外部に依頼する：本ページのURLを渡し、「ブランド」「基本デザイン」を参照してもらう。</li>'
               '<li>イベント主催者が Neutuft を紹介する：「ブランドアセット」からロゴ・写真・紹介文を取得してもらう。</li>'
               ''
               '<li>生成AIで案内文を下書きする：「トーン・オブ・ボイス」を指示に添え、公開前に人が確認する。</li></ul></div>')

    out.append(h3("resource-management", "ブランドリソース管理"))
    out.append('<div class="dg-text"><p>デザインシステムの正本は、GitHub の非公開リポジトリ neutuft/neutuft-web で一元管理しています。各サイトと本ページは、このリポジトリから生成・公開します。</p>'
               '<h4>正本の所在</h4>'
               '<table class="tk"><thead><tr><th>リソース</th><th>場所（リポジトリ内）</th></tr></thead><tbody>'
               '<tr><td>デザイントークン（色・文字・余白・モーション）</td><td>design-system/tokens.json</td></tr>'
               '<tr><td>コンポーネントのスタイル</td><td>design-system/bundle.css</td></tr>'
               '<tr><td>フォント</td><td>design-system/fonts（ライセンスは design-system/licenses）</td></tr>'
               '<tr><td>コンポーネントID台帳</td><td>styleguide/modules.json</td></tr>'
               '<tr><td>ロゴ・写真・紹介文</td><td>styleguide/brand（ロゴは SVG が正本、PNG は SVG から書き出し）</td></tr>'
               '<tr><td>本ページ</td><td>styleguide/build.py で生成し、biz.neutuft.jp/design に公開</td></tr>'
               '</tbody></table>'
               '<h4>更新の流れ</h4><ol>'
               '<li>変更は作業用ブランチで行い、テスト環境で表示を確認します。</li>'
               '<li>代表が承認した変更のみを main ブランチに統合します。統合と同時に、各サイトと本ページへ自動で反映されます。</li>'
               '<li>新しい部品は、先に modules.json へIDを登録してから実装します。</li></ol>'
               '<h4>変更履歴と権限</h4>'
               '<p>変更履歴は Git のコミット履歴で管理し、過去の状態に戻せます。リポジトリの閲覧・編集が必要な協業パートナーには、個別に権限を付与します。</p></div>')

    out.append('<div class="dg-text"><h4>そのほかのファイル</h4><ul>'
               '<li>デザイントークン：<code>design-system/tokens.json</code>（CSS は <code>design-system/tokens.css</code>）</li>'
               '<li>部品の CSS：<code>design-system/bundle.css</code>（クラス名の接頭辞は <code>nt-</code>）</li>'
               '<li>コンポーネントIDの一覧：<code>styleguide/modules.json</code></li>'
               '<li>store（BASE）の見本：<code>styleguide/store/</code></li>'
               '<li>原本：Claude の Artifact「Neutuftデザインシステム」</li>'
               '<li>Figma：ファイル「ウェブサイト」（スケッチ用、任意）</li>'
               '<li>本ページの生成手順：<code>styleguide/README.md</code></li>'
               '</ul><p>パスはいずれもリポジトリ neutuft/neutuft-web 内のものです。</p></div>')
    out.append(h3("references", "リファレンス"))
    out.append('<div class="dg-text"><p>形式の模倣ではなく、設計思想と Neutuft の規模に適合する部分のみを採用しています。</p>'
               '<table class="tk"><thead><tr><th>リファレンス</th><th>採用した部分</th></tr></thead><tbody>'
               '<tr><td>ヘルムート・シュミットによる大塚製薬の仕事</td><td>文字と余白のみで構成するタイポグラフィ、非対称の配置、和欧・縦横の併用（「ブランド > デザインの考え方」）。</td></tr>'
               '<tr><td><a href="https://design.digital.go.jp/dads/" target="_blank" rel="noopener">デジタル庁デザインシステム</a></td><td>章立て（はじめに／基本デザイン／コンポーネント／リソース）、基本デザインの項目立て、不足部品を洗い出すチェックリストとしてのコンポーネント一覧。</td></tr>'
               '<tr><td><a href="https://francfranc.io/design-system-guidelines/design-system/" target="_blank" rel="noopener">フランフラン デザインシステム</a></td><td>ウェブに限らず紙・SNS・映像を含むブランド表現全体を対象とする範囲設定、部品の前にブランドの章を置く構成、推奨・禁止表現の明文化。</td></tr>'
               '<tr><td><a href="https://storage.googleapis.com/prd-about-asset-2020/2020/05/a19a69ad-mercari_guidelines.pdf" target="_blank" rel="noopener">メルカリ ブランドガイドライン</a></td><td>Tone of Voice。ユーザーとの関係性の理想像を共有するために、あるべき「言葉遣い」までをブランドガイドラインの範囲に含めている点。</td></tr>'
               '</tbody></table></div>')

    # ---- ブランド ----
    out.append(h2("brand", "ブランド"))
    out.append(h3("identity", "アイデンティティ"))
    out.append(f'<div class="dg-text">{md(sec["アイデンティティ"])}</div>')
    out.append('<div class="logos">' + "".join(
        f'<figure class="logo {cls}"><img src="{A}/ds/logos/{fn}" alt="" width="64" height="64"><figcaption>{fn}</figcaption></figure>'
        for fn, cls in [("neutuft-symbol-ink.svg", "on-paper"), ("neutuft-symbol-white.svg", "on-olive")]) + '</div>')
    out.append(h3("principles", "デザインの考え方"))
    out.append(f'<div class="dg-text">{md(sec["考え方"])}</div>')
    out.append(h3("brand-image", "ブランドイメージ"))
    out.append(f'<div class="dg-text">{md(sec["ブランドイメージ"])}</div>')
    out.append(h3("voice", "トーン・オブ・ボイス"))
    out.append(f'<div class="dg-text">{md(sec["トーン・オブ・ボイス"])}</div>')

    # ---- 基本デザイン ----
    out.append(h2("foundations", "基本デザイン"))
    # テーマは tokens.json の themes から並べる（3テーマ以上に対応：2026-12-20）
    _order = {"neutral": 0, "paper": 1, "olive": 2}  # Neutral を先頭（初期表示）に：2026-12-20
    themes = sorted(tokens["color"]["themes"], key=lambda th: _order.get(th["id"], 9))
    theme_label = lambda th: re.sub(r"^.*（(.+)）$", r"\1", th["name"])
    out.append(h3("mode", "モード"))
    out.append(f'<div class="dg-text">{md(sec["モード"])}<p>「コンポーネント」の各見本は、タブでテーマを切り替えて確認できます。</p></div>')
    out.append(h3("color", "カラー"))
    cols = "、".join(theme_label(th) for th in themes)
    out.append(f'<div class="dg-text">{md(sec["色"])}<p>左から {cols} の値です。</p></div>')
    sw = []
    for t in tokens["color"]["tokens"]:
        cells = "".join(
            f'<div class="sw-cell"><span class="sw-chip" style="background:{t["value"][th["id"]]}"></span><span class="sw-hex">{th["id"]} {t["value"][th["id"]]}</span></div>'
            for th in themes)
        sw.append(f'<li class="sw"><div class="sw-cells">{cells}</div><b>--{esc(t["name"])}</b><p>{esc(t.get("usage", ""))}</p></li>')
    out.append(f'<ul class="sws">{"".join(sw)}</ul>')

    out.append(h3("typography", "タイポグラフィ"))
    out.append(f'<div class="dg-text">{md(sec["文字"])}</div>')
    ty = []
    for g in tokens["type"]["groups"]:
        fam = tokens["type"]["families"][g["family"]]
        for st in g["styles"]:
            style = f'font-family:{esc(fam)};font-size:{st["fontSize"]};line-height:{st["lineHeight"]};font-weight:{st["fontWeight"]};letter-spacing:{st.get("letterSpacing", "0")}'
            ty.append(f'<li class="ty"><div class="ty-meta"><b>{esc(st["name"])}</b><span>{esc(g["name"])} / {st["fontSize"]} / {st["fontWeight"]}</span></div><p class="ty-sample" style="{style}">{esc(st.get("sample", ""))}</p><p class="ty-use">{esc(st.get("usage", ""))}</p></li>')
    out.append(f'<ul class="tys">{"".join(ty)}</ul>')

    out.append(h3("icons", "アイコン"))
    out.append(f'<div class="dg-text">{md(sec["アイコン"])}</div>')

    out.append(h3("layout", "レイアウト"))
    grid_md = "\n".join(l for l in sec["段組と形"].splitlines() if any(k in l for k in ("12列", "セクションは", "左3列を空けず", "ページID", "連番", "カードは")))
    out.append(f'<div class="dg-text">{md(grid_md)}</div>')
    rows = "".join(f'<tr><td><code>--{esc(t["name"])}</code></td><td>{esc(t["value"])}</td><td>{esc(t.get("usage", ""))}</td></tr>'
                   for k in ("layout", "breakpoint") for t in tokens[k]["tokens"])
    out.append(f'<table class="tk">{rows}</table>')

    out.append(h3("link-text", "リンクテキスト"))
    out.append('<div class="dg-text"><ul>'
               '<li>文中リンクは禁止します。リンクは文から分離し、単独の行（リンク一覧またはボタン）として配置します。</li>'
               '<li>リンクは下線と矢印で示します。下線はリンクテキストのみに付け、矢印には付けません。</li>'
               '<li>矢印はリンク先で使い分けます。サイト内・外部ページへは「→」、同じページ内の見出しへは「↓」、別サイトを別タブで開く場合は「↗」です。</li>'
               '<li>言語切替は「English」の文字で示します。</li>'
               '<li>部品は P-02 テキストリンクを用います。</li></ul></div>')

    out.append(h3("spacing", "余白"))
    sp_md = "\n".join(l for l in sec["段組と形"].splitlines() if "余白は" in l and "カードは" not in l)
    out.append(f'<div class="dg-text">{md(sp_md)}</div>')
    out.append('<ul class="sps">' + "".join(
        f'<li class="sp"><span><span class="sp-bar" style="width:{t["value"]}"></span></span><b>--{esc(t["name"])}</b><span>{t["value"]}</span><span>{esc(t.get("usage", ""))}</span></li>'
        for t in tokens["spacing"]["tokens"]) + '</ul>')

    out.append(h3("corner-shape", "角の形状"))
    sh_md = "\n".join(l for l in sec["段組と形"].splitlines() if any(k in l for k in ("角は", "線は")))
    out.append(f'<div class="dg-text">{md(sh_md)}</div>')
    rows = "".join(f'<tr><td><code>--{esc(t["name"])}</code></td><td>{esc(t["value"])}</td><td>{esc(t.get("usage", ""))}</td></tr>'
                   for k in ("radius", "borderWidth") for t in tokens[k]["tokens"])
    out.append(f'<table class="tk">{rows}</table>')

    out.append(h3("elevation", "エレベーション"))
    el_md = "\n".join(l for l in sec["色"].splitlines() if "影" in l)
    out.append(f'<div class="dg-text">{md(el_md)}</div>')

    # グラデーション：定義したものだけを使う（Hisato 2026-12-26）
    out.append(h3("gradient", "グラデーション"))
    gr_md = "\n".join(l for l in sec["色"].splitlines() if "グラデーション" in l)
    grows = "".join(f'<tr><td><code>--{esc(t["name"])}</code></td><td>{esc(t["usage"])}</td></tr>' for t in tokens["gradient"]["tokens"])
    out.append(f'<div class="dg-text">{md(gr_md)}</div><table class="tk">{grows}</table>')

    out.append(h3("motion", "モーション"))
    out.append(f'<div class="dg-text">{md(sec["モーション"])}</div>')

    # ---- コンポーネント ----
    out.append(h2("components", "コンポーネント"))
    out.append('<div class="dg-text"><p>コンポーネントは、共通パーツ・カラム・ヒーローセクション・コンテンツ・パーツの5つに分け、それぞれにIDを付与しています。IDの英字は区分を表します（G 共通パーツ、L カラム、H ヒーローセクション、C コンテンツ、P パーツ）。どのコンポーネントもサイトを問わず使用できます。見た目ではなく、目的に合ったコンポーネントを使用してください。</p></div>')
    idx = "".join(
        f'<tr><td><a href="#{m["id"]}">{m["id"]}</a></td><td>{esc(m["name"])}</td><td class="en">{esc(" / ".join(m.get("ds", [])))}</td></tr>'
        for m in reg["modules"])
    out.append(f'<details class="dg-fold"><summary>IDの一覧を開く（{len(reg["modules"])}個）</summary><table class="sg-index"><thead><tr><th>ID</th><th>名前</th><th>原本の名前</th></tr></thead><tbody>{idx}</tbody></table></details>')
    groups = {g["key"]: g for g in reg["groups"]}
    shown = {}
    for key, g in groups.items():
        mods = [m for m in reg["modules"] if m.get("group") == key]
        if not mods:
            continue
        out.append(h3(f"group-{key}", g["name"]))
        out.append(f'<p class="g-note">{esc(g.get("note", ""))}</p>')
        for m in mods:
            dsn = m.get("ds", [])
            tags = "".join(f'<span class="site-tag is-{s}">{SHOW.get(s, s)}</span>' for s in sorted({u["site"] for u in m["use"]}))
            en = f'<span class="mod-en">{esc(" / ".join(dsn))}</span>' if dsn else ""
            body = []
            orig = []
            for n in dsn:
                if n not in comp_src:
                    continue
                if n in shown:
                    orig.append(f'<p class="mod-ref"><a href="#{shown[n]}">{esc(n)} を見る（{shown[n]}）</a></p>')
                else:
                    shown[n] = m["id"]
                    src, sid = comp_src[n]
                    orig.append(frame(src, sid))
            if not orig:
                # 原本がない部品は、サイトの実装を1つだけ見本として載せる（使用例は載せない：2026-12-15）
                first = samples.get(m["id"], [])[:1]
                orig = [frame(src, sid, mob) for site, src, mob, sid in first]
            if orig:
                body.append('<div class="mod-orig">' + "".join(orig) + "</div>")
            tabs = '<div class="mod-tabs" role="tablist" aria-label="テーマ">' + "".join(
                f'<button type="button" role="tab" data-mode="{th["id"]}" aria-selected="{str(i == 0).lower()}">{esc(theme_label(th))}</button>'
                for i, th in enumerate(themes)) + '</div>'
            out.append(f'<article class="mod" id="{m["id"]}" data-mode="{themes[0]["id"]}"><header class="mod-head"><a class="mod-id" href="#{m["id"]}">{m["id"]}</a><h4>{esc(m["name"])}{en}</h4><p>{esc(m.get("note", ""))}</p></header>{tabs}{"".join(body)}</article>')


    # ---- 資料の型（スライドとA4の見本。正本は templates/：2026-12-20） ----
    out.append(h2("templates", "資料の型"))
    out.append('<div class="dg-text"><p>スライドとA4ドキュメントの型です。色と明朝の書体はサイトと同じ design-system/tokens.json から、文字サイズや余白などの資料に固有の値は templates/tokens.json から取っています。各見本の上のボタンで、テーマを Neutral・Paper・Olive に切り替えられます。</p></div>')
    for tid, name, desc in (
        ("slides", "スライド", "1920×1080px、全18枚。表紙と中表紙は2カラム、本文のページは1カラムです。"),
        ("a4", "A4ドキュメント", "A4縦、全9ページ。余白は天15・地18・左右15mmです。表紙と中表紙は2カラム、本文のページは1カラムです。"),
    ):
        src = f"{A}/templates/{tid}/index.html"
        out.append(h3(f"templates-{tid}", name))
        out.append(f'<div class="dg-text"><p>{desc}</p><p><a href="{src}" target="_blank" rel="noopener">{name}の見本を全画面で開く</a></p></div>')
        out.append(f'<div class="tpl-box"><iframe src="{src}" title="{name}の見本" loading="lazy"></iframe></div>')

    # ---- 用字用語（ブランドではなく品質の補足のため、リソースの前に独立。2026-12-16） ----
    out.append(h2("wording", "用字用語"))
    _w = re.split(r"^### ", sec["用字用語"], flags=re.M)
    out.append(f'<div class="dg-text">{md(_w[0])}</div>')
    for j, part in enumerate(_w[1:]):
        head, _, body = part.partition("\n")
        out.append(h3(f"wording-{j + 1}", head.strip()))
        out.append(f'<div class="dg-text">{md(body)}</div>')

    # ---- リソース ----
    out.append(h2("brand-assets", "ブランドアセット"))
    out.append(h3("downloads", "ロゴ・写真・紹介テキスト"))
    out.append(brand_html())

    # C-01（ParentSection）= h2、L-03（SplitSection）= h3 で組む
    html_out, in_parent, in_split, in_lead = [], False, False, False

    def close_split():
        nonlocal in_split, in_lead
        if in_split or in_lead:
            html_out.append('</div></section>' if in_split else '</div></div>')
        in_split = in_lead = False

    for item in out:
        if isinstance(item, tuple):
            kind, i, t, n = item
            close_split()
            if kind == "H2":
                if in_parent:
                    html_out.append('</div></section>')
                html_out.append(f'<section class="nt-parent dg-sec" id="{i}"><div class="nt-parent-head"><h2><span class="dg-n">{n}</span>{esc(t)}</h2>'
                                f'<span class="nt-word">{esc(i)}</span></div><div class="dg-parent-body">')
                in_parent = True
            else:
                word = "" if re.match(r"(group|media)-", i) else f'<span class="nt-word">{esc(i.replace("-", " "))}</span>'
                html_out.append(f'<section class="nt-split nt-grid dg-split" id="{i}"><div class="nt-side"><h3 class="dg-h3 nt-split-head"><span class="nt-split-n">{n}</span>{badge(esc(t))}</h3>{word}</div><div class="nt-main">')
                in_split = True
        else:
            if not in_split and not in_lead:
                html_out.append('<div class="nt-grid dg-lead"><div class="nt-main">')
                in_lead = True
            html_out.append(item)
    close_split()
    if in_parent:
        html_out.append('</div></section>')

    nav = []
    for lv, i, t, n in toc:
        lab = f'<a href="#{i}"><span class="dg-n">{n}</span>{esc(re.sub(r"〔[^〕]*〕", "", t))}</a>'
        if lv == 1:
            if nav:
                nav.append('</ul></details></li>')
            nav.append(f'<li class="lv1"><details class="dg-acc" open><summary>{lab}</summary><ul>')
        else:
            nav.append(f'<li class="lv2">{lab}</li>')
    if nav:
        nav.append('</ul></details></li>')
    return PAGE.format(A=A, nav="".join(nav), body="".join(html_out))


PAGE = """<!doctype html>
<html lang="ja" data-theme="neutral">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Neutuft デザインシステム</title>
<link rel="stylesheet" href="{A}/ds/tokens.css">
<link rel="stylesheet" href="{A}/ds/bundle.css">
<style>
body{{margin:0;background:var(--surface);color:var(--ink);font-family:var(--font-serif)}}
.dg-top{{position:sticky;top:0;z-index:10;background:var(--brand-olive);color:#fff}}
.dg-top .in{{max-width:1400px;margin:0 auto;padding:0 24px;display:flex;align-items:center;gap:16px;height:56px}}
.dg-top b{{font-size:16px;font-weight:500;letter-spacing:.04em;display:flex;gap:12px;align-items:center}}
.dg-top img{{width:24px;height:24px}}
.dg-top span{{font-size:13px;opacity:.75;font-family:var(--font-sans)}}
.dg-wrap{{max-width:1400px;margin:0 auto;padding:0 24px;display:grid;grid-template-columns:240px minmax(0,1fr);gap:48px}}
.dg-nav{{position:sticky;top:56px;align-self:start;box-sizing:border-box;max-height:calc(100vh - 56px);max-height:calc(100dvh - 56px);overflow:auto;overscroll-behavior:contain;padding:32px 0 64px;font-size:14px}}
.dg-nav ul{{list-style:none;margin:0;padding:0}}
.dg-n{{margin-right:.6em;font-feature-settings:"tnum"}} .dg-nav .dg-n{{color:var(--ink-muted)}} .nt-parent-head h2 .dg-n{{margin-right:.5em}}
.dg-nav li.lv1{{margin-top:16px;font-weight:500}} .dg-nav li.lv1:first-child{{margin-top:0}}
.dg-nav li.lv2{{padding-left:12px;font-size:13px}}
.dg-nav a{{display:block;padding:3px 0;color:var(--ink-muted);text-decoration:none}} .dg-nav li.lv1 a{{color:var(--ink)}}
.dg-nav a:hover,.dg-nav a.is-on{{color:var(--ink);text-decoration:underline;text-underline-offset:4px}}
.dg-navbtn{{display:none}}
.dg-acc summary{{list-style:none;display:block}} .dg-acc summary::-webkit-details-marker{{display:none}}
.dg-navicon{{position:relative;display:block;width:24px;height:15px;border-top:1px solid #fff;border-bottom:1px solid #fff;box-sizing:border-box}}
.dg-navicon::after{{content:"";position:absolute;left:0;right:0;top:6px;border-top:1px solid #fff}}
body.nav-open .dg-navicon{{border-color:transparent}} body.nav-open .dg-navicon::after{{transform:rotate(45deg)}}
body.nav-open .dg-navicon::before{{content:"";position:absolute;left:0;right:0;top:6px;border-top:1px solid #fff;transform:rotate(-45deg)}}
.pt-vh{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}}
main{{padding:32px 0 160px;min-width:0}}
.dg-sec,.dg-split{{scroll-margin-top:56px}}
.dg-sec:first-child{{padding-top:0}}
.dg-split .nt-side .dg-h3{{margin:0;font-size:18px;font-weight:500;line-height:1.6;letter-spacing:.04em}}
.dg-split .nt-side{{gap:var(--space-1)}} .dg-split .nt-side .nt-word{{color:var(--ink-muted)}}
.dg-parent-body > .dg-split:first-child{{padding-top:0}}
.dg-lead{{margin-bottom:var(--space-2)}}
.dg-sec .nt-main{{align-items:stretch;min-width:0}}
.dg-sec .nt-main > *{{margin-top:0}}
.dg-h4,.dg-text h4{{font-size:16px;font-weight:500;margin:72px 0 12px}} .dg-text > h4:first-child,.nt-main > .dg-h4:first-child{{margin-top:0}} .dg-text h4 + *,.dg-h4 + *{{margin-top:0}}
.st-badge{{display:inline-block;font-family:var(--font-sans);font-size:11px;font-weight:400;line-height:1;padding:4px 6px;margin-right:8px;vertical-align:.2em;border:1px solid var(--line-soft);letter-spacing:.04em}}
.st-badge.is-draft{{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}} .st-badge.is-open{{color:var(--ink-subtle)}}
.ba-note{{padding:12px 16px;border:1px solid var(--line);font-size:14px}} .ba-links{{list-style:none;padding:0!important;margin:8px 0 16px;display:flex;flex-wrap:wrap;gap:8px 24px}} .ba-links a::after{{content:none}} .dg-split.nt-split > .nt-main > h4.ba-h{{font-size:16px;font-weight:500;margin:72px 0 12px}} .ba-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:24px;margin:16px 0 8px}} .ba-grid figure{{margin:0}} .ba-logo div{{display:flex;align-items:center;justify-content:center;aspect-ratio:16/9;border:1px solid var(--line-soft)}} .ba-logo img{{max-width:60%;max-height:40%}} .ba-photo img{{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}} .ba-grid figcaption{{display:flex;justify-content:space-between;gap:8px;font-size:13px;padding-top:8px;color:var(--ink-muted)}} .ba-grid figcaption span{{display:flex;gap:12px;font-family:var(--font-sans);white-space:nowrap}} .ba-texts{{display:grid;gap:16px}} .dg-split.nt-split > .nt-main > h5.ba-sub{{font-size:15px;font-weight:500;margin:48px 0 12px}} .dg-split.nt-split > .nt-main > h4.ba-h + *, .dg-split.nt-split > .nt-main > h5.ba-sub + *{{margin-top:0}} .ba-table .ba-body{{margin:0;font-size:14px;line-height:1.9}} .ba-meta{{display:flex;align-items:center;gap:12px;margin:8px 0 0;font:12px var(--font-sans);color:var(--ink-subtle)}} .ba-meta .ba-copy{{margin-left:0}} .ba-text{{border-top:1px solid var(--line-soft);padding-top:12px}} .ba-text-head{{display:flex;align-items:baseline;gap:12px}} .ba-text-head span{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle)}} .ba-copy{{margin-left:auto;font:12px var(--font-sans);background:none;color:var(--ink);border:1px solid var(--line-soft);padding:2px 10px;cursor:pointer}} .ba-use{{margin:4px 0;font-size:13px;color:var(--ink-muted)}} .ba-body{{margin:8px 0 0;font-size:15px;line-height:1.9}}
.dg-text{{font-size:15px;line-height:1.9}} .dg-text ul{{padding-left:1.2em}} .dg-text li{{margin:4px 0}}
.dg-text code,.tk code{{font-family:ui-monospace,monospace;font-size:.86em;background:var(--surface-sunken);padding:1px 4px}}
details.dg-fold{{margin:16px 0}} details.dg-fold > summary{{cursor:pointer;font-family:var(--font-sans);font-size:14px;color:var(--ink-muted)}}
ul.sws,ul.tys,ul.sps{{list-style:none;margin:24px 0 0;padding:0;display:grid;gap:16px}}
ul.sws{{grid-template-columns:repeat(auto-fill,minmax(240px,1fr))}}
.sw b{{display:block;font-family:ui-monospace,monospace;font-size:13px;font-weight:400;margin-top:8px}} .sw p{{margin:4px 0 0;font-size:13px;color:var(--ink-muted);line-height:1.7}}
.sw-cells{{display:flex}} .sw-cell{{flex:1}} .sw-chip{{display:block;height:56px;border:1px solid var(--line-soft)}} .sw-hex{{font-family:ui-monospace,monospace;font-size:11px;color:var(--ink-subtle)}}
.ty{{border-top:1px solid var(--line-soft);padding-top:12px;display:grid;grid-template-columns:200px 1fr;gap:4px 24px}}
.ty-meta b{{display:block;font-family:ui-monospace,monospace;font-weight:400;font-size:13px}} .ty-meta span{{font-size:12px;color:var(--ink-subtle);font-family:var(--font-sans)}}
.ty-sample{{margin:0}} .ty-use{{grid-column:2;margin:0;font-size:13px;color:var(--ink-muted)}}
.sp{{display:grid;grid-template-columns:140px 110px 60px 1fr;align-items:center;gap:16px;font-size:13px}} .sp-bar{{display:block;height:12px;background:var(--brand-olive)}} .sp b{{font-family:ui-monospace,monospace;font-weight:400}} .sp span:last-child{{color:var(--ink-muted)}}
table.tk{{border-collapse:collapse;font-size:14px;margin:16px 0;width:100%}} .tk td,.tk th{{border-top:1px solid var(--line-soft);padding:6px 16px 6px 0;text-align:left;vertical-align:top;font-weight:400}} .tk th{{color:var(--ink-subtle);font-family:var(--font-sans);font-size:12px}}
.logos{{display:flex;gap:16px;margin-top:16px}} .logo{{margin:0;padding:32px;display:grid;justify-items:center;gap:12px;font-size:12px;font-family:var(--font-sans)}} .logo.on-paper{{background:var(--surface-raised);border:1px solid var(--line-soft)}} .logo.on-olive{{background:var(--brand-olive);color:#fff}}
.g-note{{margin:-8px 0 16px;color:var(--ink-muted);font-size:14px}}
.sg-frame{{margin:0}} .sg-frame figcaption{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle);margin:0 0 6px;letter-spacing:.04em}}
.sg-box{{position:relative;overflow:hidden;border:1px solid var(--line-soft);background:#fff;height:160px}}
.sg-box iframe{{display:block;width:1280px;border:0;transform-origin:0 0}}
.sg-frame.is-mobile .sg-box{{width:390px;max-width:100%}} .sg-frame.is-mobile iframe{{width:390px}}
.mod{{border-top:1px solid var(--line);padding:24px 0 40px;scroll-margin-top:64px}}
.mod-head{{display:grid;grid-template-columns:72px 1fr;gap:4px 16px;align-items:baseline;margin-bottom:16px}}
.mod-id{{font-family:"EB Garamond",serif;font-size:28px;color:var(--ink);text-decoration:none;grid-row:span 3}}
.mod-head h4{{margin:0;font-size:18px;font-weight:500}}
.mod-en{{font-family:"EB Garamond",serif;font-weight:400;font-size:15px;color:var(--ink-muted);margin-left:12px}}
.mod-sites{{display:flex;gap:6px;min-height:4px}}
.mod-head p{{margin:4px 0 0;font-size:14px;color:var(--ink-muted);max-width:720px}}
.mod-ref{{font-size:13px;color:var(--ink-subtle);font-family:var(--font-sans);margin:8px 0}}
.mod-orig{{display:grid;grid-template-columns:minmax(0,1fr);gap:12px;margin-bottom:24px}}
.site-tag{{font-family:var(--font-sans);font-size:11px;padding:1px 8px;border:1px solid var(--line-soft);letter-spacing:.04em}}
.site-tag.is-www{{background:#42443f;color:#fff;border-color:#42443f}} .site-tag.is-store{{background:var(--surface-raised)}}
.tpl-box{{margin:0 0 48px;border:1px solid var(--line-soft)}} .tpl-box iframe{{display:block;width:100%;height:720px;border:0}}
.mod-tabs{{display:flex;gap:0;margin:0 0 16px;border-bottom:1px solid var(--line-soft)}}
.mod-tabs button{{all:unset;cursor:pointer;padding:8px 16px;font-family:var(--font-sans);font-size:13px;letter-spacing:.04em;color:var(--ink-muted);border-bottom:2px solid transparent;margin-bottom:-1px}}
.mod-tabs button[aria-selected=true]{{color:var(--ink);border-bottom-color:var(--ink)}}
.mod-tabs button:focus-visible{{outline:2px solid var(--focus-ring);outline-offset:2px}}
.mod-frames{{display:grid;grid-template-columns:minmax(0,1fr);gap:24px}} .sg-frame{{min-width:0}}
.sg-index{{border-collapse:collapse;font-size:14px;width:100%;margin-top:12px}} .sg-index td,.sg-index th{{border-top:1px solid var(--line-soft);padding:6px 12px 6px 0;text-align:left;font-weight:400}} .sg-index th{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle)}} .sg-index td:first-child a{{font-family:"EB Garamond",serif;font-size:16px}} .sg-index .en{{font-family:"EB Garamond",serif;color:var(--ink-muted)}} .sg-index .st{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle)}}
@media (max-width:959px){{
 .dg-wrap{{grid-template-columns:1fr;gap:0}} .dg-top b + span{{display:none}} .dg-mode span{{display:none}} .dg-top b{{white-space:nowrap}} .mod-head{{grid-template-columns:1fr}} .mod-id{{grid-row:auto}}
 .dg-navbtn{{all:unset;display:block;margin-left:auto;cursor:pointer;padding:12px 0 12px 12px}}
 .dg-nav{{display:none;position:fixed;top:56px;left:0;right:0;bottom:0;height:auto;align-self:stretch;z-index:9;background:var(--surface);padding:0 24px 96px;max-height:none;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}}
 body.nav-open{{overflow:hidden}} body.nav-open .dg-nav{{display:block}}
 .dg-nav li.lv1{{margin:0;border-bottom:1px solid var(--line-soft)}}
 .dg-acc summary{{display:grid;grid-template-columns:1fr 24px;align-items:center;padding:12px 0;cursor:pointer}}
 .dg-acc summary::after{{content:"+";text-align:right;font-weight:400}} .dg-acc[open] summary::after{{content:"−"}}
 .dg-acc summary a{{padding:0;pointer-events:none}}
 .dg-acc ul{{padding:0 0 12px}} .dg-nav li.lv2 a{{padding:8px 0}}
 .ty{{grid-template-columns:1fr}} .ty-use{{grid-column:1}} .sp{{grid-template-columns:140px 1fr}}
}}
</style>
<!-- GA4 (Neutuft - GA4; only on *.neutuft.jp) --><script>(function(i){{if(!/(^|\\.)neutuft\\.jp$/.test(location.hostname))return;var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id="+i;document.head.appendChild(s);window.dataLayer=window.dataLayer||[];window.gtag=function(){{dataLayer.push(arguments)}};gtag("js",new Date());gtag("config",i)}})("G-89N89RFT4Q");</script>
</head>
<body>
<div class="dg-top"><div class="in"><b><img src="{A}/ds/logos/neutuft-symbol-white.svg" alt="">Neutuft デザインシステム</b><span>www・biz・store</span><button class="dg-navbtn" type="button" aria-expanded="false"><span class="dg-navicon"></span><span class="pt-vh">目次を開く</span></button></div></div>
<div class="dg-wrap">
<nav class="dg-nav" aria-label="目次"><ul>{nav}</ul></nav>
<main><section class="nt-hero is-type dg-kv" data-module="H-02"><div class="nt-hero-text"><p class="nt-hero-kana">［ノイタフト］</p><p class="nt-hero-en">Neutuft</p><p class="nt-hero-catch">デザインシステム</p><p>ブランド ／ 基本デザイン ／ コンポーネント ／ 用字用語 ／ ブランドアセット</p></div></section>{body}</main>
</div>
<script>
(function(){{
  var btn=document.querySelector('.dg-navbtn');
  btn.addEventListener('click',function(){{var o=document.body.classList.toggle('nav-open');btn.setAttribute('aria-expanded',o);}});
  document.querySelectorAll('.dg-nav a').forEach(function(a){{a.addEventListener('click',function(){{document.body.classList.remove('nav-open');btn.setAttribute('aria-expanded','false');}});}});
  var mq=matchMedia('(max-width: 959px)'), accs=[].slice.call(document.querySelectorAll('.dg-acc'));
  function accMode(){{accs.forEach(function(d){{if(mq.matches)d.removeAttribute('open');else d.setAttribute('open','');}});}}
  accMode(); mq.addEventListener('change',accMode);
  accs.forEach(function(d){{d.querySelector('summary').addEventListener('click',function(e){{if(mq.matches)return; if(e.target.closest('a'))setTimeout(function(){{d.setAttribute('open','');}},0); else e.preventDefault();}});}});
  if(location.hash==='#ds') history.replaceState(null,'','#introduction');
  if(location.hash==='#sg') {{ history.replaceState(null,'','#components'); setTimeout(function(){{document.getElementById('components').scrollIntoView();}},50); }}
  function modeOf(f){{var a=f.closest('.mod');return a?a.getAttribute('data-mode'):null;}}
  document.querySelectorAll('.mod-tabs button').forEach(function(b){{b.addEventListener('click',function(){{
    var a=b.closest('.mod'), m=b.getAttribute('data-mode'); a.setAttribute('data-mode',m);
    a.querySelectorAll('.mod-tabs button').forEach(function(x){{x.setAttribute('aria-selected',x===b);}});
    a.querySelectorAll('iframe[data-sg]').forEach(function(f){{try{{f.contentWindow.postMessage({{sgMode:m}},'*');told.set(f.contentWindow,m);}}catch(e){{}}}});
  }});}});
  var told=new Map();
  addEventListener('message',function(e){{
    var d=e.data; if(!d||!d.sg) return;
    var fr=[].slice.call(document.querySelectorAll('iframe[data-sg]')).filter(function(f){{return f.contentWindow===e.source;}})[0];
    var mm=fr&&modeOf(fr); if(mm && told.get(e.source)!==mm){{ told.set(e.source,mm); e.source.postMessage({{sgMode:mm}},'*'); }}
    document.querySelectorAll('iframe[data-sg="'+d.sg+'"]').forEach(function(f){{
      var h=Math.min(Math.max(d.h,40),4000); if(Math.abs((+f.getAttribute('height'))-h)>2) f.setAttribute('height',h);
      fit(f);
    }});
  }});
  function fit(f){{
    var box=f.parentNode, mob=box.parentNode.classList.contains('is-mobile');
    var w=mob?390:1280, k=Math.min(1,box.clientWidth/w);
    f.style.transform=k<1?'scale('+k+')':''; box.style.height=Math.ceil((+f.getAttribute('height'))*k)+'px';
  }}
  addEventListener('resize',function(){{document.querySelectorAll('iframe[data-sg]').forEach(fit);}});
  var links=[].slice.call(document.querySelectorAll('.dg-nav a'));
  var heads=links.map(function(a){{return document.getElementById(a.getAttribute('href').slice(1));}});
  function spy(){{var cur=0;heads.forEach(function(h,i){{if(h&&h.getBoundingClientRect().top<120)cur=i;}});links.forEach(function(a,i){{a.classList.toggle('is-on',i===cur);}});}}
  addEventListener('scroll',spy,{{passive:true}}); spy();
}})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
