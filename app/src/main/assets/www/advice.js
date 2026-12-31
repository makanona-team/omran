// تفسير النتائج: ماذا تعني، ولماذا، وماذا تفعل. دالة لكل أداة
// soft: بطاقة تنبيه تظهر دائماً ولا تجعل الحساب «فيه تنبيه» في المشاريع
(function (root) {
'use strict';
const C = typeof module !== 'undefined' ? require('./calc.js') : root.Calc, { fmt } = C._h;
const c = l => (k, t, w, d, go) => ({ k, l, t, w: w || '', d: d || '', go }), bad = c('bad'), warn = c('warn'), ok = c('ok'), tip = c('tip');
const A = {
  conc(v, r) {
    const o = [], thin = { slab: v.t < 8, foot: v.t < 20, wall: v.t < 10, col: Math.min(v.a, v.b) < 15, beam: Math.min(v.a, v.b) < 15, strip: Math.min(v.a, v.b) < 15, cir: v.D < 20 }[v.ty], thick = { slab: v.t > 60, wall: v.t > 100 }[v.ty];
    if (!v.n) o.push(tip('new', 'العنصر الجديد عدده صفر', 'لا يدخل في المجموع حتى تكتب عدده.', 'اختر العنصر، ثم أدخل أبعاده وعدده.'));
    else if (thin || thick) o.push(warn('unit', thin ? 'أحد الأبعاد صغير. هل الرقم بالسنتيمتر؟' : 'السماكة كبيرة. هل الرقم بالسنتيمتر؟', 'السماكة وأبعاد المقطع هنا بالسنتيمتر، والأطوال بالمتر.', 'راجع الرقم مع المخطط.'));
    if (v.ty === 'slab' && v.n && !thin && !thick) o.push({ ...warn('load', `القالب يحمل نحو ${fmt(r.load, 3)} كغ على كل متر مربع`, 'هذا وزن البيتون وحده، بلا العمال والمعدات.', 'تأكد من الدعامات قبل الصب.'), soft: 1 });
    o.push(r.V < 1 ? tip('small', 'كمية صغيرة', 'كثير من المعامل لا ترسل خلاطة لأقل من متر، أو تطلب أجرة إضافية.', 'اسأل المعمل، أو اخلط في الموقع بالعيار المطلوب.') : tip('round', `اطلب ${fmt(r.order)} متراً مكعباً`, 'النقص في آخر الصب أسوأ من زيادة قليلة.', 'اسأل المعمل عن أصغر جزء من المتر يبيعه.'));
    if (r.tr.n > 1) o.push(tip('joint', 'لا تترك فاصلاً طويلاً بين الخلاطات', 'إذا تصلّب الجزء الأول قبل وصول الثاني ظهر فاصل بارد ضعيف.', 'رتّب المواعيد مع المعمل قبل يوم الصب.'));
    if (v.ty === 'beam') o.push(tip('twice', 'لا تحسب الجزء المشترك مرتين', 'أعلى الجائز محسوب غالباً مع البلاطة.', 'أدخل ارتفاع الجزء النازل تحت البلاطة فقط.')); if (v.ty === 'col' || v.ty === 'cir') o.push(tip('twice', 'ارتفاع العمود بين البلاطتين', 'العقدة محسوبة غالباً مع البلاطة والجائز.', 'خذ الارتفاع الصافي من وجه البلاطة إلى أسفل الجائز.')); if (v.ty === 'foot' || v.ty === 'strip') o.push(tip('clean', 'الحفر يأكل أكثر من المخطط', 'جوانب الحفرة غير المستوية تزيد الكمية.', 'قِس الحفرة نفسها قبل الطلب، أو زد الهدر.'));
    o.push(tip('grade', 'العيار ليس مقاومة', `عيار ${fmt(v.ce)} يعني ${fmt(v.ce)} كغ إسمنت في المتر. المقاومة تُكتب بالميغاباسكال، وتتغير مع الماء والبحص والمعالجة.`, 'اطلب من المعمل المقاومة المكتوبة على المخطط، واسأل: أسطوانية أم مكعبية؟')); return o;
  },
};
// تحذيرات المحرك الحسابي نفسها تصبح بطاقات صفراء: الجملة الأولى عنوان، والباقي شرح
const fromWarn = (w, i) => { const m = w.match(/^(.{12,}?[.:؟])\s+(\S.*)$/s); return { k: 'w' + i, l: 'warn', t: (m ? m[1] : w).replace(/[.:]$/, ''), w: '', d: m ? m[2] : '' }; };
const RANK = { bad: 0, warn: 1, ok: 2, tip: 3 };
C.advise = (t, r) => { if (!r || !r.main) return []; const f = A[t.id], L = f ? f(r.raw.v || {}, r.raw).filter(Boolean) : []; return [...L, ...r.warn.map(fromWarn)].sort((a, b) => RANK[a.l] - RANK[b.l]); };
// أسوأ حالة للحساب: من الحكم والبطاقات. تُستخدم في لون المشروع
C.state = (t, r) => { if (!r || !r.main) return 'bad'; const L = [r.verdict && r.verdict[0], ...C.advise(t, r).filter(x => !x.soft).map(x => x.l), ...r.main.map(m => /big (bad|warn)/.test(m[3] || '') ? m[3].slice(4) : '')]; return L.includes('bad') ? 'bad' : L.includes('warn') ? 'warn' : 'ok'; };
if (typeof module !== 'undefined') module.exports = C;
})(this);
