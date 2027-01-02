// FMM games and tools. cards.json row: [label, name, isGK, stats, shards, pos, ovr, picture id]
const $ = i => document.getElementById(i), API = 'https://abacus.jasoncameron.dev/';
const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x !== undefined) n.textContent = x; return n; };
const pick = a => a[Math.floor(Math.random() * a.length)], src = c => 'cards/' + c[7] + '.webp';
let D = [], P = []; // all cards, cards with a picture

// this or that: one anonymous vote per phone per day
const duel = document.querySelector('.duel'), day = duel.dataset.day, vk = s => `/fmm-codes/duel-${day}-${s}`;
function votes(mine) {
  Promise.all([0, 1].map(s => fetch(API + (s === mine ? 'hit' : 'get') + vk(s)).then(r => r.ok ? r.json() : { value: 0 }))).then(r => {
    const t = r[0].value + r[1].value; if (t) r.forEach((v, i) => $('v' + i).textContent = Math.round(v.value * 100 / t) + '% of ' + t + (t > 1 ? ' votes' : ' vote'));
  }).catch(() => {});
}
function vote(i) {
  if (store.get('duel') === day) return;
  store.set('duel', day); store.set('duelpick', i); picked(); votes(i);
}
function picked() { if (store.get('duel') === day) duel.children[+store.get('duelpick')].classList.add('mine'); }

// guess the player
let ans, streak = 0;
function guess() {
  ans = pick(P.slice(0, 150)); const same = P.filter(c => c[5] === ans[5] && c !== ans), o = [ans];
  while (o.length < 4) { const c = pick(same.length > 2 ? same : P); if (!o.includes(c)) o.push(c); }
  o.sort(() => Math.random() - .5); $('gi').className = 'hid'; $('gi').src = src(ans); $('gi').alt = 'Hidden card';
  const L = ans[2] ? ['DIV', 'HAN', 'KIC', 'REF', 'POS'] : ['PAC', 'SHO', 'PAS', 'DRI', 'DEF', 'PHY'];
  $('gt').textContent = `${ans[6]} OVR ${ans[5]}: ` + L.map((l, i) => l + ' ' + ans[3][i]).join(', ');
  $('go').replaceChildren(...o.map(c => { const b = el('button', 'chip', c[1]); b.onclick = () => answer(b, c); return b; }));
  $('gs').textContent = streak; $('gb').textContent = store.get('gbest') || 0;
}
function answer(b, c) {
  const ok = c === ans; streak = ok ? streak + 1 : 0; if (streak > (store.get('gbest') || 0)) store.set('gbest', streak);
  [...$('go').children].forEach(x => { x.disabled = true; if (x.textContent === ans[1]) x.classList.add('good'); }); if (!ok) b.classList.add('bad');
  $('gi').className = ''; $('gi').alt = ans[0]; setTimeout(guess, 1700);
}

// pack simulator: 5 cards, higher OVR = rarer (our own odds)
let opened = 0, top1;
function pack() {
  if (!P.length) return;
  const max = P[0][6], w = P.map(c => Math.pow(.45, c[6] - P[P.length - 1][6])), sum = w.reduce((a, b) => a + b), got = [];
  while (got.length < 4) { let r = Math.random() * sum, i = 0; while ((r -= w[i]) > 0 && i < P.length - 1) i++; if (!got.includes(P[i])) got.push(P[i]); }
  got.sort((a, b) => a[6] - b[6]); opened++; const best = got[3]; if (!top1 || best[6] > top1[6]) top1 = best;
  $('po').replaceChildren(...got.map((c, i) => { const t = el('div', 'tile flip' + (c[6] >= max - 1 ? ' hot' : '')), m = el('img'); m.src = src(c); m.alt = c[0]; m.width = m.height = 88; t.style.animationDelay = i * .25 + 's'; t.append(m, el('b', '', c[1]), el('small', '', c[6] + ' ' + c[5])); return t; }));
  $('pb').textContent = `Packs opened: ${opened}. Best so far: ${top1[6]} ${top1[1]}.`; $('pk').textContent = 'Open another pack';
}

// shard calculator
function names() { if ($('dl').children.length) return; D.filter(c => c[4]).forEach(c => { const o = el('option'); o.value = c[0]; $('dl').append(o); }); }
function calc() {
  if (!D.length) return;
  const c = D.find(x => x[4] && x[0].toLowerCase() === $('sc').value.trim().toLowerCase()), o = $('so'), f = n => n.toLocaleString('en');
  if (!c) { o.textContent = 'Pick a card from the list to see how long it takes.'; return; }
  const left = c[4] - (+$('sh').value || 0), d = +$('sd').value || 0;
  o.textContent = left <= 0 ? `${c[0]} costs ${f(c[4])} shards. You can buy it now!` : `${c[0]} costs ${f(c[4])} shards. You need ${f(left)} more` + (d > 0 ? `: about ${f(Math.ceil(left / d))} days.` : '. Add your shards a day to see the days.');
}

// squad builder
let team = {}, spot = null; const cv = $('cv'), g = cv.getContext('2d'), imgs = {};
try { team = JSON.parse(store.get('squad') || '{}'); $('fo').value = store.get('shape') || $('fo').value; } catch { team = {}; }
if (!SPOTS[$('fo').value]) $('fo').selectedIndex = 0;
function keep() { store.set('squad', JSON.stringify(team)); draw(); }
function img(id) { if (!imgs[id]) { imgs[id] = new Image(); imgs[id].onload = draw; imgs[id].src = 'cards/' + id + '.webp'; } return imgs[id]; }
const XY = s => [90 + s[1] * 9, 130 + s[2] * 11.4];
function draw() {
  store.set('shape', $('fo').value); const S = SPOTS[$('fo').value];
  g.fillStyle = '#14602f'; g.fillRect(0, 0, 1080, 1350); g.fillStyle = '#176c36'; for (let i = 0; i < 9; i += 2) g.fillRect(0, 100 + i * 139, 1080, 139);
  g.strokeStyle = '#ffffff55'; g.lineWidth = 4; g.strokeRect(30, 110, 1020, 1210); g.beginPath(); g.moveTo(30, 715); g.lineTo(1050, 715); g.stroke(); g.beginPath(); g.arc(540, 715, 120, 0, 7); g.stroke();
  g.fillStyle = '#08080a'; g.fillRect(0, 0, 1080, 92); g.textAlign = 'center'; g.textBaseline = 'middle';
  const on = S.map((_, i) => team[i]).filter(Boolean), avg = on.length ? Math.round(on.reduce((a, c) => a + c[1], 0) / on.length) : 0;
  g.fillStyle = '#fff'; g.font = '800 40px system-ui,sans-serif'; g.fillText(`FMM SQUAD  ${$('fo').value}` + (on.length ? `  ${avg} OVR` : ''), 540, 48);
  S.forEach((s, i) => {
    const [x, y] = XY(s), c = team[i];
    if (c && c[3] && img(c[3]).complete && img(c[3]).naturalWidth) g.drawImage(img(c[3]), x - 88, y - 105, 176, 176);
    else { g.fillStyle = c ? '#E1062C' : '#00000077'; g.beginPath(); g.arc(x, y - 20, 58, 0, 7); g.fill(); g.strokeStyle = spot === i ? '#ffd600' : '#fff'; g.lineWidth = 4; g.stroke(); g.fillStyle = '#fff'; g.font = '800 40px system-ui,sans-serif'; g.fillText(c ? c[1] : '+', x, y - 18); }
    g.font = '700 27px system-ui,sans-serif'; const t = c ? c[0] : s[0], w = Math.min(200, g.measureText(t).width + 22); g.fillStyle = '#000c'; g.fillRect(x - w / 2, y + 60, w, 38); g.fillStyle = spot === i ? '#ffd600' : '#fff'; g.fillText(t, x, y + 80, 190);
  });
  g.fillStyle = '#ffffffaa'; g.font = '600 26px system-ui,sans-serif'; g.fillText('nabilaraf41.github.io/fmm-codes', 540, 1338);
  $('ov').textContent = on.length ? `${on.length} of 11 players, ${avg} average OVR.` : 'Tap a position to choose a player.';
}
cv.onclick = ev => {
  const r = cv.getBoundingClientRect(), x = (ev.clientX - r.left) * 1080 / r.width, y = (ev.clientY - r.top) * 1350 / r.height, S = SPOTS[$('fo').value];
  let b = 130, k = null; S.forEach((s, i) => { const [a, c] = XY(s), d = Math.hypot(a - x, c - y); if (d < b) { b = d; k = i; } });
  if (k === null) return; spot = k; $('fi').hidden = false; $('fs').value = ''; find(); draw(); $('fi').scrollIntoView({ block: 'center' }); $('fs').focus({ preventScroll: true });
};
const plain = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function find() {
  const pos = SPOTS[$('fo').value][spot][0], q = plain($('fs').value.trim()), used = Object.entries(team).filter(([k]) => k != spot).map(([, c]) => c[0]);
  const fit = D.filter(c => !used.includes(c[1]) && (q ? plain(c[1]).includes(q) && (c[5] === 'GK') === (pos === 'GK') : c[5] === pos)).slice(0, 12);
  const out = fit.map(c => { const b = el('button', 'chip', `${c[1]} ${c[6]} ${c[5]}`); b.onclick = () => { team[spot] = [c[1], c[6], c[5], c[7]]; spot = null; $('fi').hidden = true; keep(); }; return b; });
  if (team[spot]) { const b = el('button', 'chip bad', 'Remove player'); b.onclick = () => { delete team[spot]; spot = null; $('fi').hidden = true; keep(); }; out.push(b); }
  $('fr').replaceChildren(...(out.length ? out : [el('p', 'mut', 'No card found for ' + pos + '.')]));
}
function pic(b) {
  spot = null; $('fi').hidden = true; draw();
  cv.toBlob(async x => {
    const f = new File([x], 'my-fmm-squad.png', { type: 'image/png' });
    if (navigator.canShare && navigator.canShare({ files: [f] })) { try { await navigator.share({ files: [f], text: 'My FC Mobile squad' }); } catch {} return; }
    const a = el('a'); a.href = URL.createObjectURL(x); a.download = f.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); mark(b, 'Saved ✓');
  });
}
addEventListener('DOMContentLoaded', () => { picked(); if (store.get('duel') === day) votes(-1); });
draw();
fetch('cards.json').then(r => r.json()).then(j => { D = j; P = j.filter(c => c[7]); guess(); }).catch(() => { $('gt').textContent = 'Could not load the cards. Check your internet and open the page again.'; });
