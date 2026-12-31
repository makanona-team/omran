// ما يخص عرض الأدوات لا حسابها: مصدر كل حساب. كل أداة يجب أن يكون لها مصدر هنا، ويفحص ذلك tests/guard.test.js
(function (root) {
'use strict';
const C = typeof module !== 'undefined' ? require('./calc.js') : root.Calc;
// std: طريقة أو جدول من كود أو معيار. eq: معادلة هندسية معروفة. apx: تقدير بأرقام نموذجية
const SRC = { conc: ['eq', 'هندسة الأشكال. الهدر والكثافة قيم معتادة تستطيع تغيير الهدر منها.'] };
C.tools.forEach(t => { t.src = SRC[t.id]; }); C.SRCN = { std: '📘 من كود أو معيار', eq: '📐 معادلة معروفة', apx: '≈ تقريبي' };
if (typeof module !== 'undefined') module.exports = C;
})(this);
