# 資料のレイアウト見本（スライド・A4）

スライドとA4ドキュメントの型の正本です。biz のスタイルガイドのページ（/design.html#templates）に載せて公開します。公開する写しは `styleguide/build.py` が `works/public/design-assets/templates/` に書き出すので、直すのはこのフォルダーだけです。

| ファイル | 中身 |
| --- | --- |
| `slides/index.html` | スライドの見本（1920×1080px、全18枚）。ブラウザで開くと、縮小して並べて表示する |
| `slides/deck.css` | スライドの型の CSS |
| `a4/index.html` | A4ドキュメントの見本（A4縦、全9ページ）。型の CSS もこのファイルの中にある |
| `tokens.json` | スライドとA4に固有の値（文字サイズ、余白、使うテーマ、欧文書体、印刷の色） |

## 見るとき

`slides/index.html` と `a4/index.html` をブラウザで開きます（ダブルクリックでよい）。上のボタンでテーマを Neutral・Paper・Olive に切り替えられます。印刷やPDF書き出しでは、スライドは1枚、A4は1ページずつ用紙に収まる設定です。

## 値の元

値は次の2か所にだけ書きます。CSS には直接書きません。

- **色と明朝の書体**：`design-system/tokens.json`（サイトと共通の正本）。Neutral・Olive・Paper の値もここから取る
- **文字サイズ・余白など、資料に固有の値**：`templates/tokens.json`

`slides/deck.css` と `a4/index.html` の中にある `/* tokens:start */` から `/* tokens:end */` までの区間は、この2つから書き出したものです。手では直しません。

## 直すとき

1. 値を変えるときは `design-system/tokens.json` か `templates/tokens.json` を直す。型（組み方）を変えるときは、`deck.css` か `a4/index.html` の区間の外を直す
2. `npm run templates` を実行して、区間を書き出し直す（Node だけで動く。追加のパッケージは要らない）
3. ブラウザで見本を開いて確かめる
4. `cd www && npm run build` のあと `python3 styleguide/build.py www/dist` を実行して、スタイルガイドのページの写しを書き出し直す
5. ブランチで commit し、プルリクエストにする

`npm run templates -- --check` は、区間が値の元と食い違っていないかを確かめるだけで、ファイルは書き換えません。

## 気をつけること

- `design-system/tokens.json` の色を変えると、サイトと資料の両方が変わります
- ルールのページ（スライドの「文字サイズと余白」、A4の「文字サイズと余白」など）と、A4の上部の説明文に書いた数値は文章なので、値を変えたら手で合わせます
- アクセントカラーは情報の強調だけに使い、装飾には使いません。スライドもA4も、表紙と中表紙だけ2カラム、本文のページは1カラムです
- Claude の artifact「スライドのレイアウト見本」「A4ドキュメントのレイアウト見本」は2026年12月20日時点の写しで、今後は更新しません。正本はこのフォルダです
