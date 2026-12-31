// أقسام لم يصل محتواها بعد. لا تظهر للمستخدم: لا «قريباً» ولا قسم فارغ.
// كل قسم يُحذف من SOON عندما يُضاف ملفه، وعندها يحل الملف الحقيقي محل البديل هنا. البدائل تجعل المحرك يعمل كما هو في «ورشة المهندس»
(function (root) {
'use strict';
root.SOON = new Set(['quiz', 'rank', 'link', 'road', 'session', 'dict', 'diag', 'forms', 'foryou', 'photos', 'view3d']);
const no = () => {}, S = '';
root.Road = { SP: { civ: ['🧱', 'مدني'], arc: ['📐', 'معماري'], srv: ['📏', 'مساحة'], con: ['👷', 'متعهد'] }, units: [], all: [], rev: { due: () => [] } };
root.Quiz = { T: [], day: () => Math.floor((Date.now() + 108e5) / 864e5), byId: () => null, make: () => null, curio: () => [], archive: () => ({ n: 0 }) };
root.Forms = { list: [], byId: () => null }; root.Diag = { list: [] }; root.Pics = { CAP: {}, AI: S };
root.Play = { tile: () => S, look: no, sync: no, syncName: no, merge: no, mergeRk: no, rankIn: no, reported: no, quit: no };
root.Learn = { tile: () => S, find: () => [], merge: no, item: () => null, cap: n => n, nextTitle: () => S };
root.Site = { all: () => [], setAll: no, forget: no, takeShots: no, state: () => 'ok', name: () => S, label: () => S, card: () => S };
})(window);
