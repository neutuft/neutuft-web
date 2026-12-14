# microCMS スキーマ

サービス `neutuft`（https://neutuft.microcms.io）の API スキーマ。
API を作り直すときは「APIを作成 → 自分で決める → 3/3 ステップの『ファイルインポート』」でこの JSON を読み込む。

- `news.json` … おしらせ（リスト形式、エンドポイント `news`）。表示日は `publishedAt`（管理画面の公開日時で変更できる）。
- `projects.json` … プロジェクト（リスト形式、エンドポイント `projects`）。コンテンツID = URL のスラッグ（例 `mokuhari`）。
