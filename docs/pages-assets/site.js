/* Documentation only. No API calls, forms, analytics or uploaded data. */
(() => {
  'use strict';
  const root = document.documentElement;
  const themeButtons = [...document.querySelectorAll('[data-theme-toggle]')];
  const key = 'cerno-docs-theme';
  let theme = 'dark';
  try { const saved = localStorage.getItem(key); if (saved === 'light' || saved === 'dark') theme = saved; } catch (_) {}
  function applyTheme(value) {
    theme = value; root.dataset.theme = value;
    themeButtons.forEach(btn => { btn.setAttribute('aria-pressed', String(value === 'dark')); btn.innerHTML = value === 'dark' ? '☾ <span>Gelap</span>' : '☀ <span>Terang</span>'; });
    try { localStorage.setItem(key, value); } catch (_) {}
  }
  applyTheme(theme);
  themeButtons.forEach(btn => btn.addEventListener('click', () => applyTheme(theme === 'dark' ? 'light' : 'dark')));
  // The actual repository owner/name is not in the ZIP. Resolve only on standard project Pages URLs.
  const host = location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i);
  const repo = location.pathname.split('/').filter(Boolean)[0];
  if (host && repo && /^[a-z0-9_.-]+$/i.test(repo) && !repo.includes('.html')) {
    document.querySelectorAll('[data-repo-link]').forEach(a => { a.href = `https://github.com/${host[1]}/${repo}`; a.hidden = false; });
  }
  const stage = document.querySelector('[data-demo]');
  if (!stage) return;
  const $ = sel => document.querySelector(sel);
  const asset = name => `pages-assets/${name}`;
  const riskBtns = [...document.querySelectorAll('[data-risk]')].filter(el => el.tagName === 'BUTTON');
  const modeBtns = [...document.querySelectorAll('[data-demo-theme]')];
  const states = {
    safe:{label:'Risiko rendah',score:22,symbol:'✓',evidence:['✓ Tidak ada desakan (contoh)','✓ Tanpa permintaan rahasia','· Verifikasi tetap diperlukan'],recommendation:'Tetap verifikasi identitas pengirim.'},
    suspicious:{label:'Mencurigakan',score:58,symbol:'!',evidence:['! Struktur URL perlu diperiksa','! Klaim identitas lembaga','· Reputasi belum diperiksa'],recommendation:'Verifikasi lewat kanal resmi sebelum melanjutkan.'},
    danger:{label:'Bahaya',score:92,symbol:'!',evidence:['! Permintaan kredensial','! Tekanan waktu','! Permintaan transaksi'],recommendation:'Jangan berikan OTP, PIN, atau kata sandi.'}
  };
  let current = 'safe'; let timer = 0; let animationTimer = 0;
  const reducedMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Preload the six compressed source images only after the page finishes loading.
  window.addEventListener('load', () => { for (const mode of ['light','dark']) for (const risk of Object.keys(states)) { const img = new Image(); img.src = asset(`background-${mode}-${risk}.webp`); } }, {once:true});
  function render(risk) {
    const state = states[risk]; if (!state) return;
    current = risk; stage.dataset.risk = risk; stage.classList.remove('is-scanning');
    $('[data-demo-label]').textContent = state.label; $('[data-demo-score]').textContent = state.score;
    $('[data-demo-symbol]').textContent = state.symbol; $('[data-demo-orb]').src = asset(`orb-${risk}.svg`);
    $('[data-demo-logo]').src = asset(`logo-${risk}.svg`); $('[data-demo-recommendation]').textContent = state.recommendation;
    $('[data-demo-evidence]').replaceChildren(...state.evidence.map(text => { const li = document.createElement('li'); li.textContent = text; return li; }));
    riskBtns.forEach(btn => btn.setAttribute('aria-pressed',String(btn.dataset.risk === risk)));
    $('[data-demo-status]').textContent = `Preview statis-interaktif · ${state.label}, skor ${state.score} adalah data ilustratif, bukan hasil inferensi. Tidak ada input yang dikirim ke backend.`;
    $('[data-demo-replay]').disabled = false;
    stage.classList.remove('is-revealing');
    if (!reducedMotion()) { void stage.offsetWidth; stage.classList.add('is-revealing'); clearTimeout(animationTimer); animationTimer = window.setTimeout(() => stage.classList.remove('is-revealing'), 900); }
  }
  riskBtns.forEach(btn => btn.addEventListener('click', () => { clearTimeout(timer); render(btn.dataset.risk); }));
  modeBtns.forEach(btn => btn.addEventListener('click', () => { stage.dataset.mode = btn.dataset.demoTheme; modeBtns.forEach(other => other.setAttribute('aria-pressed',String(other === btn))); }));
  $('[data-demo-replay]').addEventListener('click', () => {
    clearTimeout(timer); const target = current;
    if (reducedMotion()) { render(target); return; }
    stage.classList.remove('is-revealing'); stage.classList.add('is-scanning'); stage.dataset.risk = 'safe';
    $('[data-demo-orb]').src = asset('orb-safe.svg'); $('[data-demo-logo]').src = asset('logo-safe.svg');
    $('[data-demo-label]').textContent = 'Memeriksa…'; $('[data-demo-score]').textContent = '···'; $('[data-demo-symbol]').textContent = '·';
    $('[data-demo-recommendation]').textContent = 'Menyiapkan contoh visual'; $('[data-demo-status]').textContent = 'Memutar simulasi animasi — tidak ada inferensi atau request API.';
    $('[data-demo-replay]').disabled = true; timer = window.setTimeout(() => render(target), 1050);
  });
})();
