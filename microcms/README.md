# microCMS スキーマ

サービス `neutuft`（https://neutuft.microcms.io）の API スキーマ。
API を作り直すときは「APIを作成 → 自分で決める → 3/3 ステップの『ファイルインポート』」でこの JSON を読み込む。

- `news.json` … おしらせ（リスト形式、エンドポイント `news`）。表示日は `publishedAt`（管理画面の公開日時で変更できる）。

`news.json` の `date` は任意。入れると公開日時の代わりにその日付で表示・並べ替えする（STUDIOから移した記事は元の日付を入れてある）。
プロジェクトは事業案内（works）に載せるので、www からは廃止した（/project 以下は works へ301）。
