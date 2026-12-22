# neutuft-web

www.neutuft.jp と biz.neutuft.jp のソース。Firebase Hosting に置く静的サイトです。

| フォルダ | 中身 |
| --- | --- |
| `design-system/` | Neutuft デザインシステムの正本（tokens.json、bundle.css、フォント、ロゴ）。直すときはここを直す。Claude のアーティファクト「Neutuftデザインシステム」は、ここから写した見本 |
| `styleguide/` | デザインシステムのガイドライン（`ds-README.md`）、コンポーネントID一覧（`modules.json`）、スタイルガイドのページを作る `build.py` |
| `www/` | www.neutuft.jp（Astro）。おしらせとプロジェクトはビルド時に microCMS から取り込む |
| `works/public/` | biz.neutuft.jp（事業案内の1ページ、静的HTML）。公開は保留中 |
| `templates/` | スライドとA4ドキュメントのレイアウト見本の正本。サイトには公開しない（`templates/README.md`） |
| `docs/` | サイトの運用ルール。`utm-rules.md` は3サイト共通のUTM計測URLの決まりの正本 |
| `scripts/` | tokens.json から tokens.css を作る（`works/public/css/tokens.css` にも書き出す）、デザインシステムを www に写す、資料の見本に値を書き出す（`npm run templates`） |

## 手元で動かす

```sh
npm --prefix www install
npm run dev     # http://localhost:4321
npm run build   # www/dist に書き出し
```

microCMS の値（`MICROCMS_SERVICE_DOMAIN`、`MICROCMS_API_KEY`）が無いときは、見本のおしらせとプロジェクトで組みます。

## 公開の流れ

`main` に入る、microCMS で記事を公開する、毎朝5時、のどれかで GitHub Actions がビルドし、Firebase Hosting に反映します（`.github/workflows/deploy.yml`）。
