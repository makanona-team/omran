// شاشة القاموس. المحتوى في dict.js. مسار التعلم يُضاف هنا في 0.5
const Learn = (() => {
'use strict';
const { $, esc, view, dialog, use, head, on, byId, norm } = App.ui, off = (t, b) => { view.innerHTML = head(t, b) + '<div class="c"><p>هذا القسم متوقف مؤقتاً.</p></div>'; };
/* ---------- القاموس ---------- */
const hit = (w, q) => norm(`${w.a} ${w.e} ${w.o} ${w.sc.n}`).includes(q) || norm(`${w.a} ${w.o}`).replace(/(^|\s|\()ال/g, '$1').includes(q.replace(/(^|\s)ال/g, '$1'));
const term = id => {
  const w = Dict.byId(id); if (!w) return; const T = w.sc.t && byId(w.sc.t), L = w.sc.w, i = L.findIndex(x => x[0] === w.k), nx = L[(i + 1) % L.length][0];
  dialog(w.a, `<div class="dv">${Dict.draw(w.sc, w.k)}</div><p class="den">${esc(w.e)}</p>${w.o ? `<p class="den2">${esc(w.o)}</p>` : ''}<p>${esc(w.d)}</p>`, [['التالي في الرسم', () => { setTimeout(() => term(w.sc.id + '.' + nx), 0); }, 'go'], ...(T && on('tool_' + T.id) ? [[`${T.icon} ${T.name}`, () => { location.hash = 't-' + T.id; }]] : []), ['إغلاق']]);
};
let mode = 'pic';
const row = w => `<button class="dw" data-w="${w.id}"><b>${esc(w.a)}</b><span>${esc(w.e)}</span></button>`;
const dict = id => {
  if (!on('dict')) return off('🔤 قاموس البناء', '#home');
  view.innerHTML = head('🔤 قاموس البناء', '#home') + `<input id="dq" placeholder="🔍 جائز أو كمرة أو beam…" autocomplete="off" style="margin-bottom:12px"><div class="seg" id="dm"><button data-dm="pic" aria-pressed="${mode === 'pic'}">🖼️ حسب الرسم</button><button data-dm="az" aria-pressed="${mode === 'az'}">A–Z</button></div><div id="dl"></div><p class="s">${Dict.list.length} كلمة تعمل بلا إنترنت. اكتب الاسم الذي تعرفه: السوري أو المصري أو الخليجي أو العراقي أو الإنكليزي.</p>`;
  const dr = () => { const q = norm($('dq').value.trim()), H = q ? Dict.list.filter(w => hit(w, q)) : Dict.list; $('dl').innerHTML = !H.length ? '<div class="c"><p>لا توجد هذه الكلمة. جرّب جزءاً منها.</p></div>' : q || mode === 'az' ? `<div class="c">${(q ? H : H.slice().sort((a, b) => a.e.localeCompare(b.e, 'en'))).map(row).join('')}</div>` : Dict.scenes.map(s => `<div class="c"><h2>${s.n}</h2><button class="dc" data-w="${s.id}.${s.w[0][0]}" aria-label="افتح رسم ${s.n}">${Dict.draw(s)}</button>${s.w.map(x => row(Dict.byId(s.id + '.' + x[0]))).join('')}</div>`).join(''); };
  dr(); $('dq').oninput = dr; view.onclick = e => { const b = e.target.closest('[data-w]'), m = e.target.closest('[data-dm]'); if (b) { use('dict_w'); term(b.dataset.w); } else if (m) { mode = m.dataset.dm; $('dm').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === m)); dr(); } };
  if (id) term(id);
};
const tile = () => on('dict') ? `<div class="lrn"><a class="hd" href="#dict"><span>🔤</span><b>قاموس البناء</b><small>${Dict.list.length} كلمة بالرسم، وبأسمائها في بلدان أخرى</small></a></div>` : '';
const find = q => on('dict') ? Dict.list.filter(w => hit(w, q)).slice(0, 6).map(w => ['d-' + w.id, '🔤', w.a, w.o && norm(w.o).includes(q) ? w.o : w.e]) : [];
const route = h => { view.onclick = null; if (h === 'dict') { use('dict'); dict(); } else if (h.startsWith('d-')) dict(h.slice(2)); };
return { route, tile, find, merge: () => {}, item: () => null, cap: n => n, nextTitle: () => '' };
})();
window.Learn = Learn;
