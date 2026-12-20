# デザインシステム＋スタイルガイド（www / works / store 共通）

見る場所：works のテスト環境 `/design`（1ページ。コンポーネントは原本と各サイトの使用例を同じIDで並べる）。noindex。

- `modules.json`：モジュールの一覧（ID・名前・説明・どのサイトのどの要素か）。ID はこの3サイトで共通。
- `store/fragments.html`・`store/store.css`：store（BASE）の見本の HTML と、テーマから抜き出した CSS。BASE は外から読めないので手で写している。
- `ds-README.md`：デザインシステムのガイドライン（正本）。トークンと部品の CSS の正本は `design-system/`。
- `ds-previews/`：部品の見本。
- Claude の Artifact「Neutuftデザインシステム」は、ここと `design-system/` から写した見本。直すときはこちらを直してから Artifact に写す。
- `build.py`：上のものと www の build 結果・works のページから、`works/public/design.html`（目次はデジタル庁デザインシステムにならう：はじめに／ブランド／基本デザイン／コンポーネント／リソース）と `works/public/design-assets/` を作る。
  モジュールは画面写真ではなく、実サイトの HTML と CSS をそのまま iframe で表示する。写真は placehold.jp のダミーに置き換える。

更新するとき：www を build（`cd www && npm run build`）→ `python3 styleguide/build.py www/dist`（bs4 と markdown が必要）。
www と works のページの HTML には `data-module="C-11"` のように同じ ID を入れている。新しいモジュールを作ったら、`modules.json` に ID を足してから使う。
