// Shared by both FMM pages. Everything here is optional: the codes stay readable without it.
function mark(b, t) { const old = b.innerHTML; b.textContent = t; setTimeout(() => b.innerHTML = old, 1500); }
function cp(b, c) {
  // copy first, then open EA in a new tab (both must happen inside the tap, or phones block them)
  const done = navigator.clipboard ? navigator.clipboard.writeText(c) : Promise.reject();
  done.then(() => mark(b, 'Copied ✓'), () => prompt('Copy this code:', c));
  window.open('https://redeem.fcm.ea.com', '_blank', 'noopener');
}
function share(b) {
  const d = { title: 'FC Mobile Codes', url: 'https://nabilaraf41.github.io/fmm-codes/' };
  if (navigator.share) navigator.share(d).catch(() => {});
  else navigator.clipboard?.writeText(d.url).then(() => mark(b, 'Link copied ✓'));
}
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };

document.querySelectorAll('.new').forEach(n => { if (Date.now() - new Date(n.dataset.at) < 864e5) n.style.display = 'inline-block'; });
document.querySelectorAll('.used input').forEach(i => {
  const k = 'used-' + i.dataset.code, show = () => i.closest('.code').classList.toggle('done', i.checked);
  i.checked = store.get(k) === '1'; show();
  i.onchange = () => { store.set(k, i.checked ? '1' : '0'); show(); };
});
const m = document.getElementById('msgr');
if (m && !/Android|iPhone|iPad/i.test(navigator.userAgent)) m.remove(); // Messenger links only open the phone app

// "checked X minutes ago" = when the last successful check really finished
const chk = document.getElementById('chk');
if (chk) fetch('https://api.github.com/repos/nabilaraf41/fmm-codes/actions/workflows/update.yml/runs?status=success&per_page=1')
  .then(r => r.json()).then(j => {
    const at = new Date(j.workflow_runs[0].updated_at), say = () => {
      const min = Math.max(1, Math.round((Date.now() - at) / 6e4)), h = Math.round(min / 60);
      chk.textContent = ' · checked ' + (min < 60 ? min + ' minute' + (min > 1 ? 's' : '') : h + ' hour' + (h > 1 ? 's' : '')) + ' ago';
    };
    say(); setInterval(say, 6e4);
  }).catch(() => {});

// visitor counter: one anonymous +1 per phone per day, nothing about the visitor is sent or stored
const today = new Date().toDateString(), hit = location.hostname.endsWith('github.io') && store.get('visit') !== today;
fetch('https://abacus.jasoncameron.dev/' + (hit ? 'hit' : 'get') + '/fmm-codes/visits').then(r => r.ok ? r.json() : Promise.reject()).then(j => {
  if (hit) store.set('visit', today);
  document.getElementById('vis').textContent = ' ' + j.value.toLocaleString('en') + ' visits';
}).catch(() => {});

if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
