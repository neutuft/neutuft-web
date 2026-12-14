#!/usr/bin/env python3
"""統合案の見比べページを作る：works/public/unify.html と works/public/unify/。
build.py を先に実行しておく（/design-assets を使う）。"""
import hashlib
import shutil
from pathlib import Path
from bs4 import BeautifulSoup
import build as B

SRC = B.SG / "unify"
OUT = B.PUB / "unify"
VER = hashlib.md5((Path(__file__).parent / "unify" / "proposal.css").read_bytes()).hexdigest()[:8]
CSS = ["/design-assets/ds/tokens.css", "/design-assets/ds/bundle.css", f"/unify/proposal.css?v={VER}"]
VER2 = hashlib.md5((Path(__file__).parent / "unify" / "samples.html").read_bytes() + VER.encode()).hexdigest()[:8]

# 項目：(id, 見出し, 今の見本ID（design-assets/sg のファイル名）, 案の見本, 説明)
ITEMS = [
    ("u1", "1〜3. 外枠・ロゴ・ヘッダー", ["L-01-www", "L-01-works", "L-01-store"], ["header-www", "header-works", "header-store"],
     "左端を本文と同じ外枠にそろえ、ロゴは3つともシンボル＋名前。上端の緑の線はなくし、ナビの右端に Instagram のアイコン。今いるページは下線（www の例では「ワークショップ」）。"),
    ("u4", "4. モバイルメニュー", ["L-02-www", "L-02-works", "L-02-store"], ["mm-www", "mm-works", "mm-store"],
     "ロゴはヘッダーと同じ。項目は 16px、下の階層は字下げ。いちばん下に Instagram のアイコン。"),
    ("u5", "5. フッター", ["L-03-www", "L-03-works", "L-03-store"], ["foot-www", "foot-works", "foot-store"],
     "左にロゴと Instagram、右にそのサイトのリンクと関連サイト（3つのサイトがお互いを載せる）。いちばん下の行に、左は法的なリンク、右は ©。"),
    ("u6", "6. SNS へのリンク", ["C-21-www", "C-22-works"], [],
     "ヘッダー・メニュー・フッターでは、アイコン（C-21）にそろえる。案の見え方は 1〜3・4・5 を参照。C-22 はなくす。"),
    ("u7", "7. 導入文", ["C-02-www", "C-02-works"], ["lead-www", "lead-works"],
     "右の列（4列目）から始め、本文と同じ 16px で色だけ薄くする。引用符はつけない。"),
    ("u8", "8. カード", ["C-09-works", "C-10-www", "P-01-store"], ["card-n1", "card-n2", "card-n3"],
     "冒頭に上の線つきの見出しを置き、その下にカードを並べる。カードは1つで、カラム数（1・2・3）で並べ方が変わる。出す要素はどれも同じ（写真、タグ、名前、説明、線の下に補足と価格・年など）。1カラムは左に写真、右に文のブロック。2カラムと3カラムは上に写真、下に文のブロックで、2カラムは50%ずつ、3カラムは1/3ずつ並べる。左の見出しエリアがあるかどうかは中身の階層で決まるので、ここでは決めない。"),
    ("u9", "9. 売り切れの表示", ["A-04-www", "A-06-store"], ["chips"],
     "A-06 をなくし、チップ（A-04）の「終了」の形（薄い文字）で、満席・売り切れ・受付終了を表す。"),
    ("u10", "10. お問い合わせ", ["C-20-works"], ["cta-works", "cta-www"],
     "連絡手段はそのまま（works はメール、www は LINE）。左に見出し、右に一言・ボタン・補足の順にそろえる。"),
    ("u11", "11. セクションの見出し", ["S-01-works", "S-02-www"], [],
     "見え方の違いではなく見出しの階層の違いなので、2つとも残す（案は今のまま）。"),
]


LBL = {"www": "www.neutuft.jp", "works": "works.neutuft.jp", "store": "store.neutuft.jp", "n1": "1カラム", "n2": "2カラム", "n3": "3カラム", "chips": "チップ"}


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copy(SRC / "proposal.css", OUT / "proposal.css")
    soup = BeautifulSoup((SRC / "samples.html").read_text(encoding="utf-8"), "html.parser")
    mobile = {}
    for t in soup.find_all("template"):
        frag = BeautifulSoup(t.decode_contents(), "html.parser")
        B.fix_media(frag, "unify")
        sid = "U-" + t["data-id"]
        page = B.sample_page(sid, "store", str(frag), {"lang": "ja", "data-theme": "olive"}, {}, False)
        for h in B.SITE_CSS["store"]:
            page = page.replace(f'<link rel="stylesheet" href="{h}">\n', "").replace(f'<link rel="stylesheet" href="{h}">', "")
        page = page.replace("<style>", "".join(f'<link rel="stylesheet" href="{h}">' for h in CSS) + "<style>", 1)
        (OUT / f"{t['data-id']}.html").write_text(page, encoding="utf-8")
        mobile[t["data-id"]] = t.has_attr("data-mobile")

    sg_mobile = {"L-02-www", "L-02-works", "L-02-store"}
    body = ['<h2 class="dg-h2" id="top">モジュール統合の案</h2><div class="dg-text"><p>3つのサイトで見え方がずれているパーツを、1つのデザインにまとめる案です。項目ごとに「今」と「案」を並べています。'
            'どの項目も、タブでダークとライトを切り替えられます。案の見本は仮の HTML で、まだどのサイトにも入れていません。</p>'
            '<p>方針の文書：<a href="https://claude.ai/artifact/38xGcjtvVdQDdbKGAjfuot">モジュール統合の方針</a>／部品の一覧：<a href="/design">デザインシステム</a></p></div>']
    nav = [(1, "top", "はじめに")]
    tabs = '<div class="mod-tabs" role="tablist" aria-label="モード"><button type="button" role="tab" data-mode="olive" aria-selected="true">ダーク</button><button type="button" role="tab" data-mode="paper" aria-selected="false">ライト</button></div>'
    for iid, title, now, plan, note in ITEMS:
        nav.append((2, iid, title))
        now_f = "".join(B.frame(f"/design-assets/sg/{s}.html", s, s in sg_mobile, "今：" + B.SITE_LABEL[s.rsplit("-", 1)[1]]) for s in now)
        plan_f = "".join(B.frame(f"/unify/{p}.html?v={VER2}", "U-" + p, mobile[p], "案：" + LBL.get(p.split("-", 1)[-1], p)) for p in plan)
        cols = f'<div class="u-cols"><div><h4 class="u-h">今</h4><div class="mod-frames">{now_f}</div></div>' + \
               (f'<div><h4 class="u-h is-plan">案</h4><div class="mod-frames">{plan_f}</div></div>' if plan_f else "") + "</div>"
        body.append(f'<article class="mod" id="{iid}" data-mode="olive"><header class="mod-head" style="grid-template-columns:1fr"><h4 style="font-size:20px">{B.esc(title)}</h4><p>{B.esc(note)}</p></header>{tabs}{cols}</article>')
    navh = "".join(f'<li class="lv{lv}"><a href="#{i}">{B.esc(t)}</a></li>' for lv, i, t in nav)
    page = B.PAGE.format(A=B.A, nav=navh, body="".join(body))
    page = page.replace("<title>Neutuft デザインシステム</title>", "<title>Neutuft モジュール統合の案</title>")
    page = page.replace("Neutuft デザインシステム</b>", "Neutuft モジュール統合の案</b>")
    page = page.replace("</style>", ".u-cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:32px}.u-h{font-size:14px;font-weight:500;margin:0 0 12px;padding:4px 10px;display:inline-block;border:1px solid var(--line-soft);font-family:var(--font-sans)}.u-h.is-plan{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}@media(max-width:959px){.u-cols{grid-template-columns:1fr}}</style>", 1)
    (B.PUB / "unify.html").write_text(page, encoding="utf-8")
    print("unify", len(ITEMS), "items")


if __name__ == "__main__":
    main()
