// رسوم الأدوات الصغيرة في القوائم: كل رسم يبيّن الأداة نفسها. الشبكة 48×48، والألوان من ألوان التطبيق
(function (root) {
'use strict';
const P = (d, k = 'n') => `<path d="${d}" class="${k}"/>`;
const I = { conc: P('M24 12L44 21L24 30L4 21Z', 'a') + P('M4 21V29L24 38V30Z', 'b') + P('M24 30V38L44 29V21Z', 'w') };
const X = { has: k => !!I[k], ids: Object.keys(I), svg: (k, s = 44) => `<svg class="ic" viewBox="0 0 48 48" width="${s}" height="${s}" aria-hidden="true">${I[k]}</svg>` };
if (typeof module !== 'undefined') module.exports = X; else root.Icons = X;
})(this);
