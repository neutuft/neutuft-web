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
    make_brand()
    copytree(WWW / "ds", OUT / "ds")
    shutil.copy(ROOT / "design-system" / "bundle.css", OUT / "ds" / "bundle.css")  # このブランチの原本を使う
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


BRAND_PHOTOS = [
    ("mokuhari.webp", "工作室もくもくはりねずみのブランドツール"),
    ("pile.webp", "Pile（タフティングの本）"),
    ("pile-extra.webp", "個展「Pile EXTRA」の展示"),
    ("bcf2023.webp", "文京クラフトフェスティバル2023のワークショップ"),
]
CONTACT_NOTE = ('<p class="ba-note">使用の際は、メールまたは LINE でご連絡ください。</p>'
                '<ul class="ba-links"><li><a href="mailto:info@neutuft.jp">info@neutuft.jp にメールする</a></li>'
                '<li><a href="https://lin.ee/ZUmjWSy" target="_blank" rel="noopener">LINE で連絡する ↗</a></li></ul>')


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
        shutil.copy(PUB / "images" / fn, dst / "photos" / fn)
    t = json.loads((src / "texts.json").read_text(encoding="utf-8"))
    lines = ["Neutuft 紹介テキスト", "使用の際は、メール（info@neutuft.jp）または LINE（https://lin.ee/ZUmjWSy）でご連絡ください。", ""]
    lines += [f"{k}：{v}" for k, v in t["names"]] + [""]
    for x in t["texts"]:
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
    texts = "".join(
        f'<div class="ba-text"><div class="ba-text-head"><b>{esc(x["label"])}</b><span>{len(x["text"].replace(chr(10), ""))}字</span>'
        f'<button type="button" class="ba-copy" data-target="bt-{x["id"]}">コピー</button></div><p class="ba-use">用途：{esc(x["use"])}</p>'
        f'<p class="ba-body" id="bt-{x["id"]}">{esc(x["text"]).replace(chr(10), "<br>")}</p></div>' for x in t["texts"])
    return badge(
        '<div class="dg-text"><p>Neutuft を紹介するときに使える素材です。協業パートナーの方や、取材・イベントでご紹介いただく方は、ここからダウンロードしてください。</p>'
        f'{CONTACT_NOTE}'
        f'<p><a class="nt-btn nt-btn-primary" href="{B}/neutuft-brand-assets.zip" download>すべてまとめてダウンロード（zip）</a></p></div>'
        '<h4 class="ba-h">ロゴ</h4><div class="dg-text"><p>形と比率は変えずに使ってください。色はオリーブと白の2つです。明るい背景にはオリーブ、暗い背景や写真の上には白を使います。</p></div>'
        f'<div class="ba-grid">{"".join(logos)}</div>'
        '<h4 class="ba-h">写真</h4><div class="dg-text"><p>写真に文字やフィルターを重ねず、そのまま使ってください。ワークショップの写真は、これから追加します。</p></div>'
        f'<div class="ba-grid">{photos}</div>'
        '<h4 class="ba-h">紹介テキスト 〔案〕</h4><div class="dg-text"><p>用途と長さに合わせて選んでください。文の一部を変えたいときは、ご相談ください。</p>'
        f'<ul class="ba-links"><li><a href="{B}/neutuft-texts.txt" download>テキストファイルでダウンロード</a></li></ul>'
        f'<table class="tk">{names}</table></div><div class="ba-texts">{texts}</div>'
        '<script>document.querySelectorAll(".ba-copy").forEach(function(b){b.addEventListener("click",function(){var t=document.getElementById(b.dataset.target).innerText;navigator.clipboard.writeText(t).then(function(){b.textContent="コピーしました";setTimeout(function(){b.textContent="コピー"},1500)})})});</script>'
    )


def esc(s):
    return html.escape(str(s))


STATUS = {"案": "is-draft", "未定": "is-open", "確定": "is-ready"}


def badge(h):
    return re.sub(r"〔(案|未定|確定)〕", lambda m: f'<span class="st-badge {STATUS[m.group(1)]}">{m.group(1)}</span>', h)


def md(s):
    s = re.sub(r"^### (.*)$", r"#### \1", s, flags=re.M)
    return badge(markdown.markdown(s, extensions=["tables", "fenced_code"]))


def frame(src, sid, mobile=False, label=""):
    cls = "sg-frame is-mobile" if mobile else "sg-frame"
    cap = f'<figcaption>{esc(label)}{"（スマホ幅）" if mobile else ""}</figcaption>' if label else ""
    return f'<figure class="{cls}">{cap}<div class="sg-box"><iframe src="{src}" data-sg="{sid}" title="{esc(sid)}" loading="lazy" height="160"></iframe></div></figure>'


# デジタル庁デザインシステムのコンポーネントのうち、まだ Neutuft にないもの（2026-12-15 時点）
DADS_GAP = [
    ("緊急時バナー", "おしらせ帯（L-04）はあるが、休講などの緊急用の型はない。"),
    ("テーブルコントロール", ""),
    ("ボトムナビゲーション", ""),
    ("メニューリストボックス", ""),
    ("ユーティリティリンク", ""),
    ("リソースリスト", "リンクリスト（C-14）が近い。"),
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

    toc = []  # (level, id, label)

    def h2(i, t):
        toc.append((1, i, t))
        return f'<h2 class="dg-h2" id="{i}">{esc(t)}</h2>'

    def h3(i, t):
        toc.append((2, i, t))
        return f'<h3 class="dg-h3" id="{i}">{badge(esc(t))}</h3>'

    out = []
    # ---- はじめに ----
    out.append(h2("introduction", "はじめに"))
    out.append(f'<div class="dg-text">{md(intro_md)}'
               '<p>このページは、デザインシステム（部品の原本と決まりごと）と、www・works・store の3つのサイトでの使われ方（スタイルガイド）を1つにまとめたものです。'
               '構成はデジタル庁デザインシステムにならい、はじめに／ガイダンス／基本デザイン／コンポーネント／リソースの順に並べています。</p>'
               '<p>コンポーネントには3サイト共通のIDを振っています。見本はすべて実際の HTML と CSS で表示していて、写真は placehold.jp のダミー画像です。</p></div>')

    # ---- ガイダンス ----
    out.append(h2("guidance", "ガイダンス"))
    out.append(h3("design-system", "デザインシステムとは"))
    out.append(f'<div class="dg-text">{md(sec["考え方"])}</div>')
    out.append(h3("how-to-use", "使い方"))
    out.append('<div class="dg-text"><p>ページの構成は、コンポーネントのIDを上から順に並べて指定します。例：「L-01 → H-04 → S-02（C-01, C-15）→ C-20 → L-03」。'
               '新しい部品が要るときは、先にIDを決めて <code>styleguide/modules.json</code> に足してから作ります。</p>'
               f'{md(sec["部品の組み立て"])}</div>')
    idx = "".join(
        f'<tr><td><a href="#{m["id"]}">{m["id"]}</a></td><td>{esc(m["name"])}</td><td class="en">{esc(" / ".join(m.get("ds", [])))}</td><td class="st">{" ".join(sorted({u["site"] for u in m["use"]})) or "—"}</td></tr>'
        for m in reg["modules"])
    out.append(f'<details class="dg-fold"><summary>IDの一覧を開く（{len(reg["modules"])}個）</summary><table class="sg-index"><thead><tr><th>ID</th><th>名前</th><th>原本の名前</th><th>使っているサイト</th></tr></thead><tbody>{idx}</tbody></table></details>')
    out.append(h3("local-design-system", "ローカルデザインシステム（スタイルガイド）"))
    out.append('<div class="dg-text"><p>このシステムを、3つのサイトに当てはめたものです。どのサイトも同じ部品と同じIDで組み、サイトごとの見本は「コンポーネント」の使用例に載せています。</p>'
               '<table class="tk"><tr><td>www.neutuft.jp</td><td>ワークショップのサイト</td></tr><tr><td>works.neutuft.jp</td><td>事業案内（1ページ）</td></tr><tr><td>store.neutuft.jp</td><td>オンラインストア（BASE のテーマ）</td></tr></table>'
               '<p>ウェブ以外の媒体での使い方は「媒体ごとの使い方」にまとめています。</p></div>')

    out.append(h3("references", "参考にしたデザインシステム"))
    out.append('<div class="dg-text"><p>このデザインシステムは、2つのデザインシステムを参考にしています。どちらも、そのまま写すのではなく、Neutuft の規模に合う部分だけを取り入れています。</p>'
               '<table class="tk"><thead><tr><th>参考にしたもの</th><th>参考にした部分</th><th>どう取り入れたか</th></tr></thead><tbody>'
               '<tr><td rowspan="4"><a href="https://design.digital.go.jp/dads/" target="_blank" rel="noopener">デジタル庁デザインシステム（DADS）</a></td>'
               '<td>文書の構成（もくじ）</td><td>はじめに／ガイダンス／基本デザイン／コンポーネント／リソースの順を、このページの構成にそのまま使っています。</td></tr>'
               '<tr><td>デザインシステムとローカルデザインシステムの役割分担</td><td>全体で共通のルールと部品を「デザインシステム」、3つのサイトへの当てはめを「ローカルデザインシステム（スタイルガイド）」として分けています。</td></tr>'
               '<tr><td>基本デザインの項目</td><td>カラー、タイポグラフィ、アイコン、レイアウト、リンクテキスト、余白、角の形状、エレベーションの見出しを借りています。中身は Neutuft で決めているものだけを書き、無理に埋めていません。</td></tr>'
               '<tr><td>コンポーネントの一覧</td><td>足りない部品を洗い出すための点検表として使っています。2026年12月に、ここからイメージスライダーやタブなど12個を足しました。まだ無いものは「コンポーネント」の末尾に一覧にしています。</td></tr>'
               '<tr><td rowspan="3"><a href="https://francfranc.io/design-system-guidelines/design-system/" target="_blank" rel="noopener">Francfranc のデザインシステム</a></td>'
               '<td>扱う範囲の取り方</td><td>ウェブの部品だけでなく、ブランドそのものの表現を扱う考え方を取り入れ、紙・SNS・映像も範囲に入れています（「媒体ごとの使い方」）。</td></tr>'
               '<tr><td>ブランドの考え方を先に置く構成</td><td>部品より先に「ブランド」（アイデンティティ、ブランドイメージ、言葉づかい）を置き、見た目の判断の拠りどころにしています。</td></tr>'
               '<tr><td>好ましい表現・避ける表現を言葉で示すこと</td><td>写真や言葉づかいについて、「こうする／こうしない」を短く書いています。まだ案のものには〔案〕をつけています。</td></tr>'
               '</tbody></table></div>')

    # ---- ブランド ----
    out.append(h2("brand", "ブランド"))
    out.append(h3("identity", "アイデンティティ"))
    out.append(f'<div class="dg-text">{md(sec["アイデンティティ"])}</div>')
    out.append('<div class="logos">' + "".join(
        f'<figure class="logo {cls}"><img src="{A}/ds/logos/{fn}" alt="" width="64" height="64"><figcaption>{fn}</figcaption></figure>'
        for fn, cls in [("neutuft-symbol-ink.svg", "on-paper"), ("neutuft-symbol-white.svg", "on-olive")]) + '</div>')
    out.append(h3("brand-image", "ブランドイメージ"))
    out.append(f'<div class="dg-text">{md(sec["ブランドイメージ"])}</div>')
    out.append(h3("voice", "言葉づかい"))
    out.append(f'<div class="dg-text">{md(sec["言葉づかい"])}</div>')

    # ---- 基本デザイン ----
    out.append(h2("foundations", "基本デザイン"))
    themes = tokens["color"]["themes"]
    out.append(h3("mode", "モード"))
    out.append(f'<div class="dg-text">{md(sec["モード"])}<p>「コンポーネント」では、それぞれの見本をタブでダークとライトに切り替えて確認できます。</p></div>')
    out.append(h3("color", "カラー"))
    out.append(f'<div class="dg-text">{md(sec["色"])}<p>左がダークモード、右がライトモードでの値です。</p></div>')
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
    if "TypeSpecimen" in comp_src:
        src, sid = comp_src["TypeSpecimen"]
        out.append('<h4 class="dg-h4">和文の見え方</h4>' + frame(src, sid))

    out.append(h3("icons", "アイコン"))
    out.append(f'<div class="dg-text">{md(sec["アイコン"])}</div>')

    out.append(h3("layout", "レイアウト"))
    grid_md = "\n".join(l for l in sec["段組と形"].splitlines() if any(k in l for k in ("12列", "セクションは", "動きは")))
    out.append(f'<div class="dg-text">{md(grid_md)}</div>')
    rows = "".join(f'<tr><td><code>--{esc(t["name"])}</code></td><td>{esc(t["value"])}</td><td>{esc(t.get("usage", ""))}</td></tr>'
                   for k in ("layout", "breakpoint") for t in tokens[k]["tokens"])
    out.append(f'<table class="tk">{rows}</table>')

    out.append(h3("link-text", "リンクテキスト"))
    out.append('<div class="dg-text"><p>ガイドラインの中から、リンクに関する決まりを集めたもの。</p><ul>'
               '<li>〔確定〕文中リンクは使いません。リンクは文から切り離し、それだけで1行（リンクの一覧やボタン）にします。文の中では、リンク先の名前を地の文で書くだけにします。</li>'
               '<li>リンクは下線と「→」で示します（アイコンは使いません）。</li>'
               '<li>緑を文字に使うのは、リンクのホバーと「必須」表示（<code>accent-ink</code>）だけです。</li>'
               '<li>別のサイトを別タブで開くリンクには「↗」を添えます。</li>'
               '<li>言語切替は「English」の文字で示します。</li></ul>'
               '<p>部品は A-03 テキストリンクを使います。</p></div>')

    out.append(h3("spacing", "余白"))
    sp_md = "\n".join(l for l in sec["段組と形"].splitlines() if "余白は" in l)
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
    out.append(f'<div class="dg-text">{md(el_md)}<p>使う色は <code>--surface-raised</code>（一段浮かせる）と <code>--surface-sunken</code>（沈める）の2つです（カラーを参照）。</p></div>')

    # ---- コンポーネント ----
    out.append(h2("components", "コンポーネント"))
    out.append('<div class="dg-text"><p>どのコンポーネントにも、3サイト共通のIDがついています。それぞれ「原本」と「各サイトでの使用例」を載せています。原本はデザインシステムで定めた部品で、中身はサンプルの文言です。使用例は、各サイトの実際の HTML と CSS です。原本の名前（英語）が同じものは、同じ部品の別の使い方です。</p></div>')
    groups = {g["key"]: g for g in reg["groups"]}
    shown = {}
    for key, g in groups.items():
        mods = [m for m in reg["modules"] if m["id"].startswith(key + "-")]
        if not mods:
            continue
        out.append(h3(f"group-{key}", f"{key}　{g['name']}"))
        out.append(f'<p class="g-note">{esc(g.get("note", ""))}</p>')
        for m in mods:
            dsn = m.get("ds", [])
            tags = "".join(f'<span class="site-tag is-{s}">{s}</span>' for s in sorted({u["site"] for u in m["use"]}))
            en = f'<span class="mod-en">{esc(" / ".join(dsn))}</span>' if dsn else ""
            body = []
            orig = []
            for n in dsn:
                if n not in comp_src:
                    continue
                if n in shown:
                    orig.append(f'<p class="mod-ref"><a href="#{shown[n]}">原本 {esc(n)} を見る（{shown[n]}）</a></p>')
                else:
                    shown[n] = m["id"]
                    src, sid = comp_src[n]
                    orig.append(frame(src, sid, label=f"原本：{n}"))
            if orig:
                body.append('<div class="mod-orig">' + "".join(orig) + "</div>")
            elif not dsn:
                body.append('<p class="mod-ref">原本：なし（サイトだけにある組み方）</p>')
            ex = "".join(frame(src, sid, mob, "使用例：" + SITE_LABEL[site]) for site, src, mob, sid in samples.get(m["id"], []))
            body.append(f'<div class="mod-frames">{ex}</div>' if ex else '<p class="mod-ref">使用例：まだどのサイトでも使っていません。</p>')
            tabs = '<div class="mod-tabs" role="tablist" aria-label="モード"><button type="button" role="tab" data-mode="olive" aria-selected="true">ダーク</button><button type="button" role="tab" data-mode="paper" aria-selected="false">ライト</button></div>'
            out.append(f'<article class="mod" id="{m["id"]}" data-mode="olive"><header class="mod-head"><a class="mod-id" href="#{m["id"]}">{m["id"]}</a><h4>{esc(m["name"])}{en}</h4><div class="mod-sites">{tags}</div><p>{esc(m.get("note", ""))}</p></header>{tabs}{"".join(body)}</article>')

    out.append(h3("missing", "デジタル庁デザインシステムにあって、まだないもの"))
    gap = "".join(f'<tr><td>{esc(n)}</td><td>{esc(note) or "—"}</td></tr>' for n, note in DADS_GAP)
    out.append(f'<div class="dg-text"><p>デジタル庁デザインシステムのコンポーネント49個と比べて、対応するものがない {len(DADS_GAP)}個。必要になったときにIDを振って足します（2026-12-15 に12個を足しました）。</p></div><table class="tk gap"><thead><tr><th>コンポーネント</th><th>メモ</th></tr></thead><tbody>{gap}</tbody></table>')

    # ---- 媒体ごとの使い方 ----
    out.append(h2("application", "媒体ごとの使い方"))
    out.append('<div class="dg-text"><p>ウェブ以外も含めて、媒体ごとの決まりです。〔案〕はたたき台、〔未定〕はまだ決めていないものです。</p></div>')
    for j, part in enumerate(re.split(r"^### ", sec["媒体ごとの使い方"], flags=re.M)[1:]):
        head, _, body = part.partition("\n")
        out.append(h3(f"media-{j + 1}", head.strip()))
        out.append(f'<div class="dg-text">{md(body)}</div>')

    # ---- リソース ----
    out.append(h2("resources", "リソース"))
    out.append(h3("brand-assets", "ブランドアセット"))
    out.append(brand_html())
    out.append(h3("files", "ファイルの場所"))
    out.append('<div class="dg-text"><ul>'
               '<li>デザイントークン：<code>design-system/tokens.json</code>（CSS は <code>design-system/tokens.css</code>）</li>'
               '<li>部品の CSS：<code>design-system/bundle.css</code>（クラス名は <code>nt-</code> ではじまる）</li>'
               '<li>コンポーネントIDの一覧：<code>styleguide/modules.json</code></li>'
               '<li>store（BASE）の見本：<code>styleguide/store/</code></li>'
               '<li>原本：Claude の Artifact「Neutuftデザインシステム」</li>'
               '<li>Figma：ファイル「ウェブサイト」（任意のスケッチ用）</li>'
               '<li>このページの作り方：<code>styleguide/README.md</code></li>'
               '</ul><p>上のパスは、すべてリポジトリ neutuft/neutuft-web の中のものです。</p></div>')

    nav = []
    for lv, i, t in toc:
        nav.append(f'<li class="lv{lv}"><a href="#{i}">{esc(re.sub(r"〔[^〕]*〕", "", t))}</a></li>')
    return PAGE.format(A=A, nav="".join(nav), body="".join(out))


PAGE = """<!doctype html>
<html lang="ja" data-theme="paper">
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
.dg-nav{{position:sticky;top:56px;align-self:start;max-height:calc(100vh - 56px);overflow:auto;padding:32px 0 64px;font-size:14px}}
.dg-nav ul{{list-style:none;margin:0;padding:0}}
.dg-nav li.lv1{{margin-top:16px;font-weight:500}} .dg-nav li.lv1:first-child{{margin-top:0}}
.dg-nav li.lv2{{padding-left:12px;font-size:13px}}
.dg-nav a{{display:block;padding:3px 0;color:var(--ink-muted);text-decoration:none}} .dg-nav li.lv1 a{{color:var(--ink)}}
.dg-nav a:hover,.dg-nav a.is-on{{color:var(--ink);text-decoration:underline;text-underline-offset:4px}}
.dg-navbtn{{display:none}}
main{{padding:32px 0 160px;min-width:0}}
.dg-h2{{font-size:24px;font-weight:500;margin:96px 0 24px;padding-top:24px;border-top:1px solid var(--line);scroll-margin-top:72px}}
.dg-h2:first-child{{margin-top:0}}
.dg-h3{{font-size:20px;font-weight:500;margin:64px 0 16px;scroll-margin-top:72px}}
.dg-h4,.dg-text h4{{font-size:16px;font-weight:500;margin:32px 0 8px}}
.st-badge{{display:inline-block;font-family:var(--font-sans);font-size:11px;font-weight:400;line-height:1;padding:4px 6px;margin-right:8px;vertical-align:.2em;border:1px solid var(--line-soft);letter-spacing:.04em}}
.st-badge.is-draft{{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}} .st-badge.is-open{{color:var(--ink-subtle)}}
.ba-note{{padding:12px 16px;border:1px solid var(--line);font-size:14px}} .ba-links{{list-style:none;padding:0!important;margin:8px 0 16px;display:flex;flex-wrap:wrap;gap:8px 24px}} .ba-links a::after{{content:none}} .ba-h{{font-size:16px;font-weight:500;margin:40px 0 8px}} .ba-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:24px;margin:16px 0 8px}} .ba-grid figure{{margin:0}} .ba-logo div{{display:flex;align-items:center;justify-content:center;aspect-ratio:16/9;border:1px solid var(--line-soft)}} .ba-logo img{{max-width:60%;max-height:40%}} .ba-photo img{{display:block;width:100%;height:auto}} .ba-grid figcaption{{display:flex;justify-content:space-between;gap:8px;font-size:13px;padding-top:8px;color:var(--ink-muted)}} .ba-grid figcaption span{{display:flex;gap:12px;font-family:var(--font-sans);white-space:nowrap}} .ba-texts{{display:grid;gap:16px;max-width:720px}} .ba-text{{border-top:1px solid var(--line-soft);padding-top:12px}} .ba-text-head{{display:flex;align-items:baseline;gap:12px}} .ba-text-head span{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle)}} .ba-copy{{margin-left:auto;font:12px var(--font-sans);background:none;color:var(--ink);border:1px solid var(--line-soft);padding:2px 10px;cursor:pointer}} .ba-use{{margin:4px 0;font-size:13px;color:var(--ink-muted)}} .ba-body{{margin:8px 0 0;font-size:15px;line-height:1.9}}
.dg-text{{max-width:720px;font-size:15px;line-height:1.9}} .dg-text ul{{padding-left:1.2em}} .dg-text li{{margin:4px 0}}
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
table.tk{{border-collapse:collapse;font-size:14px;margin:16px 0;max-width:900px}} .tk td,.tk th{{border-top:1px solid var(--line-soft);padding:6px 16px 6px 0;text-align:left;vertical-align:top;font-weight:400}} .tk th{{color:var(--ink-subtle);font-family:var(--font-sans);font-size:12px}}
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
.mod-tabs{{display:flex;gap:0;margin:0 0 16px;border-bottom:1px solid var(--line-soft)}}
.mod-tabs button{{all:unset;cursor:pointer;padding:8px 16px;font-family:var(--font-sans);font-size:13px;letter-spacing:.04em;color:var(--ink-muted);border-bottom:2px solid transparent;margin-bottom:-1px}}
.mod-tabs button[aria-selected=true]{{color:var(--ink);border-bottom-color:var(--ink)}}
.mod-tabs button:focus-visible{{outline:2px solid var(--focus-ring);outline-offset:2px}}
.mod-frames{{display:grid;grid-template-columns:minmax(0,1fr);gap:24px}} .sg-frame{{min-width:0}}
.sg-index{{border-collapse:collapse;font-size:14px;width:100%;max-width:760px;margin-top:12px}} .sg-index td,.sg-index th{{border-top:1px solid var(--line-soft);padding:6px 12px 6px 0;text-align:left;font-weight:400}} .sg-index th{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle)}} .sg-index td:first-child a{{font-family:"EB Garamond",serif;font-size:16px}} .sg-index .en{{font-family:"EB Garamond",serif;color:var(--ink-muted)}} .sg-index .st{{font-family:var(--font-sans);font-size:12px;color:var(--ink-subtle)}}
@media (max-width:959px){{
 .dg-wrap{{grid-template-columns:1fr;gap:0}} .dg-top b + span{{display:none}} .dg-mode span{{display:none}} .dg-top b{{white-space:nowrap}} .mod-head{{grid-template-columns:1fr}} .mod-id{{grid-row:auto}}
 .dg-navbtn{{display:block;margin-left:auto;all:unset;cursor:pointer;margin-left:auto;font-family:var(--font-sans);font-size:13px;padding:6px 10px;border:1px solid rgba(255,255,255,.5)}}
 .dg-nav{{display:none;position:fixed;top:56px;left:0;right:0;bottom:0;z-index:9;background:var(--surface);padding:16px 24px 64px;max-height:none}}
 body.nav-open .dg-nav{{display:block}}
 .ty{{grid-template-columns:1fr}} .ty-use{{grid-column:1}} .sp{{grid-template-columns:140px 1fr}}
}}
</style>
</head>
<body>
<div class="dg-top"><div class="in"><b><img src="{A}/ds/logos/neutuft-symbol-white.svg" alt="">Neutuft デザインシステム</b><span>www・works・store・SNS・紙・映像</span><button class="dg-navbtn" type="button" aria-expanded="false">目次</button></div></div>
<div class="dg-wrap">
<nav class="dg-nav" aria-label="目次"><ul>{nav}</ul></nav>
<main>{body}</main>
</div>
<script>
(function(){{
  var btn=document.querySelector('.dg-navbtn');
  btn.addEventListener('click',function(){{var o=document.body.classList.toggle('nav-open');btn.setAttribute('aria-expanded',o);}});
  document.querySelectorAll('.dg-nav a').forEach(function(a){{a.addEventListener('click',function(){{document.body.classList.remove('nav-open');btn.setAttribute('aria-expanded','false');}});}});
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
