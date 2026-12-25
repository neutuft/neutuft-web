// 日本語の文を語句ごとに区切り、語句の境目にだけ <wbr> を入れる（BudouX）。
// CSS の word-break: keep-all と組み合わせて、語句の途中で改行しないようにする（Hisato 2026-12-26 06:19「改行位置が変」）
import { loadDefaultJapaneseParser } from 'budoux';
const parser = loadDefaultJapaneseParser();
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
export const phrase = (text = '') => parser.parse(text).map(esc).join('<wbr>');
