# neutuft-web

www.neutuft.jp と works.neutuft.jp のソース。Firebase Hosting に置く静的サイトです。

| フォルダ | 中身 |
| --- | --- |
| `design-system/` | Neutuft デザインシステムの写し（tokens.json、bundle.css、フォント、ロゴ）。元はデザインシステムのアーティファクト。ここを直接いじらず、元を直してから写す |
| `www/` | www.neutuft.jp（Astro）。おしらせとプロジェクトはビルド時に microCMS から取り込む |
| `works/public/` | works.neutuft.jp（事業案内の1ページ、静的HTML）。公開は保留中 |
| `scripts/` | tokens.json から tokens.css を作る、デザインシステムを www に写す |

## 手元で動かす

```sh
npm --prefix www install
npm run dev     # http://localhost:4321
npm run build   # www/dist に書き出し
```

microCMS の値（`MICROCMS_SERVICE_DOMAIN`、`MICROCMS_API_KEY`）が無いときは、見本のおしらせとプロジェクトで組みます。

## 公開の流れ

`main` に入る、microCMS で記事を公開する、毎朝5時、のどれかで GitHub Actions がビルドし、Firebase Hosting に反映します（`.github/workflows/deploy.yml`）。
