// 日本語の文を語句ごとに区切り、語句の境目にだけ <wbr> を入れる（BudouX）。
// CSS の word-break: keep-all と組み合わせて、語句の途中で改行しないようにする（Hisato 2026-12-26 06:19「改行位置が変」）
import { loadDefaultJapaneseParser } from 'budoux';
const parser = loadDefaultJapaneseParser();
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// 2文字以下の語句（「よく」「こと」など）は次の語句とつなげて、そこでは改行しない
const merge = (chunks) => chunks.reduce((out, c) => {
  if (out.length && out[out.length - 1].length <= 2 && !/[、。）」]$/.test(out[out.length - 1])) out[out.length - 1] += c;
  else out.push(c);
  return out;
}, []);
export const phrase = (text = '') => merge(parser.parse(text)).map(esc).join('<wbr>');
