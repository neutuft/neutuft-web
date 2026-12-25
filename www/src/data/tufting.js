// 「タフティングとは」の記事。元は note マガジン「自宅ではじめる“ホームタフティング”入門」（Hisato 本人の記事）。
const note = 'https://note.com/193centimetre';
export const magazine = { title: '自宅ではじめる“ホームタフティング”入門', href: `${note}/m/m2e6ad080d1c0` };
export const notes = {
  about: { title: 'ハンドメイドで絨毯をつくる。“タフティングとは？”', href: `${note}/n/n08d29730d002` },
  tools: { title: 'ホームタフティングに必要な道具・材料', href: `${note}/n/n886574076e5f` },
  frame: { title: 'タフティングフレームの作り方', href: `${note}/n/n55befe9c22b0` },
  yarn: { title: 'タフティングに適した毛糸の選び方', href: `${note}/n/n3355d630a293` },
  other: { title: 'タフティングガン“以外”のタフティングツール', href: `${note}/n/nfda0dc101ff4` },
  gun: { title: 'タフティングガンの解剖学', href: `${note}/n/n03bd936152ce` },
  loop: { title: 'タフティングガンをカット→ループパイルに換装', href: `${note}/n/n9c9a33108eff` },
};
// 並びは note のマガジンの表示順どおり。basics の元記事はマガジン外のため先頭に置く（Hisato 2026-12-26 07:08）
export const articles = [
  { slug: 'basics', img: 'basics-01', title: 'タフティングの特徴と制作の流れ', en: 'basics', desc: '布に毛糸を打ち込んでラグをつくる技法の仕組み、デザインから仕上げまでの5つの工程、魅力と向き・不向き、よくある質問。' },
  { slug: 'loop', img: 'loop-card', title: 'タフティングガンをカット→ループパイルに換装', en: 'cut to loop', desc: 'カットパイル用のガンを、市販のループパイル用アタッチメントに付け替える手順と、未検証の項目。' },
  { slug: 'tools', img: 'tools-01', title: 'タフティングに必要な道具と材料', en: 'tools and materials', desc: 'タフティングガン、フレーム、タフティングクロス、接着剤など、自宅で始めるときに最低限そろえたい道具9点と材料4点。' },
  { slug: 'frame', img: 'frame-01', title: 'タフティングフレームの作り方', en: 'making a frame', desc: 'ホームセンターの材料、約3,000円でつくる卓上フレーム。設計のポイント、材料、組み立ての手順。' },
  { slug: 'other', img: 'other-card', title: 'タフティングガン以外のタフティングツール', en: 'other tufting tools', desc: 'ニードルパンチ、手動のタフティングツール、ダネラ。タフティングガン以外でパイルをつくる道具の特徴と組み合わせ方。' },
  { slug: 'gun', img: 'gun-card', title: 'タフティングガンの解剖学', en: 'anatomy of the tufting gun', desc: 'タフティングガン（AK-1カットパイルタイプ）各部の名称とはたらき。' },
  { slug: 'yarn', img: 'tools-09', title: 'タフティングに適した毛糸の選び方', en: 'choosing yarn', desc: '市販の毛糸を選ぶときに見る、太さ（番手）・色数・素材の構成の3点。2本どりなら2.3〜2.7番手が目安です。' },
];
