# UTM計測URLの作り方（neutuft 3サイト共通）

このファイルがUTMルールの正本。Claudeのスキル utm-builder と内容をそろえる。

## 前提
- 対象サイト: www.neutuft.jp（本体）、store.neutuft.jp（書籍ショップ、BASE）、biz.neutuft.jp（業務）。3サイトともGA4で計測済み。
- どのサイトへの流入かはUTMではなく、GA4の「ホスト名」（page_location）で見分ける。UTMは「どこから来たか」だけを表す。
- 自分のサイト同士のリンク（www → store など）にはUTMを付けない。付けるとセッションの流入元が上書きされ、元の流入元（SNSなど）が消える。
- 3サイトは同じGA4プロパティ「Neutuft - GA4」（測定ID G-89N89RFT4Q）で計測している（3サイトとも2026年12月19日に確認済み）。管理画面の「除外する参照（不要な参照）」に「neutuft.jp で終わる」を設定済みで、サイト間の移動は流入元として数えられない。BASE（neutuft.base.shop）とのクロスドメイン設定も入っている。購入（purchase）が計測できるかは最初の注文で確認する。

## 書式の決まり
- すべて半角英小文字。単語の区切りはアンダースコア（_）。日本語、スペース、ハイフン区切りは使わない。
- パラメータの順番は source → medium → campaign → content。
- 元のURLに ? があれば & でつなぐ。# 以降（ページ内リンク）はUTMの後ろに置く。
- 4つとも必ず付ける。

## utm_source（どこから）
| 流入元 | source |
|---|---|
| X（旧Twitter） | x |
| Instagram | instagram |
| LINE公式アカウント | line |
| note | note |
| Googleビジネスプロフィール | googlebp |
| ストアカ | street-academy.com |
| その他の外部サイト | そのサイトのドメイン（例: example.com） |
| メール配信 | 配信ツール名か newsletter |
| 印刷物のQR | 印刷物の名前: flyer（チラシ）、stand（スタンド）、shopcard（ショップカード）、book（本の奥付など） |

## utm_medium（どんな経路で）。この一覧以外は使わない
| medium | 使う場面 | GA4のチャネル |
|---|---|---|
| social | 自分のSNSの投稿、プロフィール、ストーリー、LINEの配信とリッチメニュー | Organic Social |
| paid_social | SNS広告 | Paid Social |
| referral | noteの記事、外部サイト、ストアカ | Referral |
| email | メール配信 | Email |
| organic | Googleビジネスプロフィール | Organic Search |
| qr | 印刷物のQRコード | Unassigned（必要ならカスタムチャネルグループで「Offline」にまとめる） |

## utm_campaign（何のために）
- 形式: {プロジェクト}_{目的}_{yymm}。例: mojitojutan_launch_2612
- 常設のリンク（プロフィール、リッチメニュー、チラシなど）は日付を付けず evergreen: 例 neutuft_evergreen
- プロジェクトコード（増やすときはここに追記する）
  - mojitojutan: 文字と絨毯
  - pile: Pile（タフティング本）
  - punctum: punctum Publ.（出版レーベル全体）
  - neutuft: Neutuft（タフティングのワークショップ）
  - biz: biz.neutuft.jp（制作業務）
- 目的コードの例: launch（発売告知）、event（イベント）、sale（セール）、evergreen（常設）

## utm_content（どのリンクか）
- 形式: {アカウント}_{置き場所}[_{識別子}]
- アカウント: proj（企画・ブランドのアカウント）、personal（個人アカウント）。アカウントの区別がない媒体（note、外部サイト、QR）は置き場所だけ書く。
- 置き場所: post（投稿）、profile（プロフィール）、story（ストーリー）、richmenu（LINEリッチメニュー）、message（LINE配信）、article（note記事）、ad（広告）、item（商品ページ）
- 識別子: 同じ置き場所に複数のリンクがあるときだけ付ける。例: d1（1日目）、p01〜（参加者番号）、works（作品一覧）、日付なら yymmdd

## 手順
1. 着地させるページのURLを決める（どのサイトのどのページか）。
2. 上の表から source と medium を選ぶ。
3. campaign をプロジェクトコードと目的で作る。
4. content を投稿やリンクの単位で作る。
5. 書式の決まりに沿ってつなぐ。
6. 下のチェックをして、自分で一度開き、GA4のリアルタイムで source / medium が出るか確かめる。

## チェック
- 大文字、日本語、スペースが入っていないか。
- medium が一覧の6つのどれかか。
- 自分のサイト同士のリンクに付けていないか。
- ? と & の使い方、# の位置が正しいか。
- X では URL は長さに関係なく23文字として数えられる。
- Instagram の投稿本文のURLはリンクにならない。リンクが効くのはプロフィール、ストーリーのリンクスタンプなど。

## 出力の形
- 1リンクにつき「用途の見出し」と「URL」を1つずつ、URLはコピーしやすいようにコードブロックで出す。
- 複数のときは日付順か投稿順に並べる。

## 例

文字と絨毯の発売告知:

```
https://store.neutuft.jp/items/169130801?utm_source=x&utm_medium=social&utm_campaign=mojitojutan_launch_2612&utm_content=proj_post_d1
https://store.neutuft.jp/items/169130801?utm_source=instagram&utm_medium=social&utm_campaign=mojitojutan_launch_2612&utm_content=personal_story
https://store.neutuft.jp/items/169130801?utm_source=note&utm_medium=referral&utm_campaign=mojitojutan_launch_2612&utm_content=article
```

外部サイト（ウェブ解析士協会の名簿プロフィールに置く常設リンク）:

```
https://biz.neutuft.jp/?utm_source=waca.or.jp&utm_medium=referral&utm_campaign=biz_evergreen&utm_content=profile
```

## 2026年6月の設計表（Drive「utmパラメータ設計」）からの変更点
- プロフィールのリンクは referral から social に変えた（自分のSNSからの流入として Organic Social に集める）。綴りの誤り refferal もなくなる。
- 広告は display から paid_social に変えた（Paid Social に入る）。
- QR は source=qr / medium=none から、source=印刷物の名前 / medium=qr に変えた。
- 投稿日（p-260630 など）は campaign から外し、campaign はプロジェクト単位、投稿の区別は content で行う。
