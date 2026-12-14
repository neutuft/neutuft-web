# スタイルガイド（www / works / store 共通）

- `modules.json`：モジュールの一覧（ID・名前・説明・どのサイトのどの要素か）。ID はこの3サイトで共通。
- `img/store-*.png`：store（BASE）の見本。BASE のページは手で撮って置く。
- `build.mjs`：www と works の見本を実際のページから撮り、`works/public/styleguide/index.html` を作る。

更新するとき：`npm run build`（www を build）→ `node styleguide/build.mjs`（playwright と google-chrome が必要）。
www と works のページの HTML には `data-module="C-09"` のように同じ ID を入れている。新しいモジュールを作ったら、`modules.json` に ID を足してから使う。
