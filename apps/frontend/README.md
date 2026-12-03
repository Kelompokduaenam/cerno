# CERNO — Frontend revisi motion (SENPRO UI)

Pengganti folder `apps/frontend` pada proyek yang diunggah. Tidak mengubah API, model AI, dataset, database, worker, atau konfigurasi backend.


## Revisi motion — anchor dan transisi

- Semua fase idle, scanning, hasil, dan reset menggunakan anchor yang sama, pada 30,045% lebar dan 51,495% tinggi stage desktop. Ukuran orb di semua fase mengikuti referensi Figma; layar portrait memiliki anchor responsif yang konsisten. Tinggi stage tidak berubah saat hasil muncul. Float dekoratif maksimal 3 px tidak mengubah anchor.
- Aset kristal SVG asli dipertahankan dan diputar dengan Web Animations API saat scanning (1,45 detik per putaran). Rotasi diteruskan dari sudut saat itu dan kembali tegak secara ease-out dalam 650 ms ketika hasil valid diterima; teks tetap tegak.
- Respons API sukses yang sangat cepat ditampilkan setelah minimal 1,05 detik fase scanning. Permintaan tetap dimulai langsung, respons lambat tidak mendapat tambahan delay, error langsung muncul, dan abort/reset membatalkan timer. Tidak ada skor simulasi atau progress palsu. Preferensi reduced motion melewati delay tersebut.
- Enam background asli dan tiga SVG orb tetap tersedia dalam DOM dengan prioritas pemuatan rendah untuk aset nonaktif. Saat hasil berubah, artwork sebelumnya tetap terlihat hingga crossfade selesai (1050 ms untuk background, 760 ms untuk orb), dengan gelombang cahaya dari pusat orb. Tema light/dark tetap memakai aset aslinya; mekanisme theme reveal sebelumnya dipertahankan.
- Judul, skor, chip evidence dan pill hasil masuk bertahap. Efek ambient wayang, highlight kristal, glow, floating orb dan chip terus bergerak setelah hasil tampil. Animasi menggunakan opacity/transform dan tidak membutuhkan library baru. Pengaturan reduced motion dihormati.
- Integrasi API, auth, OCR, history, laporan dan admin, favicon dinamis, aset asli serta wordmark kanan tidak diubah. Perubahan hanya di frontend. Semua nilai hasil masih berasal dari backend.

### Validasi revisi motion

- `npm test`: 10/10 lulus (kontrak, syntax check rekursif, aset dan logika pacing).
- `node tests/render-scenes.cjs <folder-output>` dan `python tests/check-visual.py <folder-output>`: 70 pemeriksaan geometri (7 ukuran layar × 2 tema × 5 fase), 12 siklus transisi browser (2 ukuran × 2 tema × 3 status), serta 1 skenario reduced motion. Semua lulus. Screenshot akhir danger juga diperiksa terpisah untuk memastikan chip tampil.
- Uji browser menggunakan markup komponen TSX asli, CSS, dan helper WAAPI asli pada Chromium; pergantian fase dilakukan pada DOM persisten dengan fixture, bukan runtime React atau API backend hidup. Production build/typecheck penuh dan E2E masih belum terverifikasi karena dependensi lokal tidak tersedia. Tidak perlu mengubah backend atau menginstal library animasi tambahan.

## Instalasi

1. Ekstrak folder `frontend` ke `apps/` (cadangkan folder lama, jangan menimpa sebagian file lama).
2. Jalankan API dan database sesuai `docs/LOCAL_DEVELOPMENT.md` dari proyek induk.
3. Dari `apps/frontend`, jalankan `npm ci`, `npm run dev`. Buka `http://localhost:5173`. Proxy Vite meneruskan `/api` ke `http://localhost:8000`. Untuk deployment, pertahankan API same-origin (`/api/v1`).
4. Jalankan `npm test`, `npm run typecheck`, `npm run build` setelah dependensi terpasang. OCR juga memerlukan storage dan worker yang berjalan.

## Perubahan revisi

- Mengikuti kontrak analisis aktual: `ai_signals`, `models`, `risk_policy_version`, `score_breakdown`, snapshot historis. Menampilkan informasi model, ambang, kalibrasi, kontribusi dan keterbatasan dari backend, bukan menghitung skor sendiri. Aktivasi model dan kebijakan risiko tetap tanggung jawab konfigurasi backend.
- Enam kombinasi light/dark × low/medium/high memakai enam background asli dari `SENPRO UI.zip`, bukan filter atau pewarnaan ulang. Background tetap 2724 × 1689; WebP kualitas 94 dengan alpha asli mengurangi total enam gambar dari 20,76 MB menjadi 1,43 MB (sekitar 93,1%). PNG sumber tidak diperlukan saat runtime. Tiga orb menggunakan SVG asli, byte-identik dengan file ekspor, tanpa skor atau teks statis. Skor serta indikator berasal dari backend. Chip menampilkan maksimal tiga bukti/sinyal; detail lengkap tetap tersedia di panel Lihat alasan.
- Layout desktop mengikuti koordinat referensi 971 × 602: header status pada x 24%, y 25,91%; pusat orb pada x 30,045%, y 51,495%; ukuran kotak SVG 20,185% dari lebar desain pada rasio acuan. Indikator di kiri atas, kanan, dan kiri bawah orb. Teks yang panjang dapat membungkus dua baris; di layar kecil/portrait komposisi direflow agar tidak tertutup rail atau input. Background di-cover, sehingga crop pada layar dengan rasio berbeda adalah adaptasi responsif. Kontrol Masuk, rail, disclaimer dan Lihat alasan dipertahankan agar aplikasi tetap berfungsi.
- Logo dan wordmark berada di kanan atas: teks rata kanan, ikon logo asli Figma paling kanan. Favicon dan judul tab tetap mengikuti status backend. Idle/scanning/reset memakai varian hijau dan tidak menampilkan skor hasil sebelumnya.
- Optimasi: enam gambar WebP dimuat sesuai tema/status aktif, tanpa filter hue/brightness, orb vektor asli menggantikan SVG rakitan lama, CSS ilustrasi lama dibersihkan, animasi tema menunggu decoding artwork baru; lazy import panel serta pembatalan request versi sebelumnya tetap dipertahankan.
- Validasi input dan respons, pesan error API, pemulihan OCR, status sesi dan CSRF, serta aksesibilitas keyboard diperbarui.

## Alur integrasi yang dipertahankan dan diperbarui

Komposisi stage/rail/sheet dan kontrak backend dipertahankan; revisi ini fokus pada aset serta layout visual enam kombinasi tema dan risiko.

- Analisis teks/URL memakai POST `/analyses`, bukan timer atau skor browser. Skor, tingkat risiko, bukti, status pemeriksaan, URL/komunitas, keterbatasan, rekomendasi dan versi berasal dari backend. Frontend mengikuti kebijakan penilai yang aktif di backend (baseline, sinyal kandidat/final, atau hybrid). Reputasi yang belum dikonfigurasi tidak diklaim aman; server tidak membuka URL tujuan.
- Screenshot dipratinjau sebelum tombol **Unggah dan baca teks** mengirim multipart `/ocr-jobs`. Polling tiap 2 detik dibatasi 2 menit. Menutup panel menghentikan polling; membuka panel melanjutkan job yang masih di memori. Teks hasil Tesseract dapat dikoreksi (maksimal 10000 karakter) sebelum POST analisis final dengan ID/token job. OCR gagal/tidak tersedia/kedaluwarsa ditampilkan sebagai error, tanpa skor contoh.
- Registrasi/login otomatis, refresh sesi/CSRF, logout dan sinkronisasi tab memakai AuthProvider. Cookie tetap HttpOnly; identitas/CSRF hanya di memori. Semua mutasi privat memakai CSRF. Recovery mencoba ulang **sekali hanya pada 403 CSRF**, tanpa mengulang otomatis kegagalan jaringan/5xx.
- **Simpan hasil** merupakan persetujuan per hasil. **Masuk dan simpan** menyimpan hasil terpilih sekali setelah login/registrasi pada panel tersebut berhasil. Membatalkan login atau berganti akun membatalkan pending save; hasil kedaluwarsa harus diperiksa kembali. Tidak ada penyimpanan otomatis setiap analisis.
- Riwayat memakai pagination 20, detail snapshot tanpa menghitung ulang, serta hapus dengan konfirmasi. Snapshot tanpa token akses bersifat baca saja dan tidak menawarkan feedback atau berbagi. Data privat/request dibersihkan/dibatalkan saat logout atau akun berganti.
- Feedback memakai hasil sementara yang masih sah. Pengguna memilih membantu/tidak, verdict dan komentar opsional; pengguna login mengirim CSRF, pengunjung memakai token hasil.
- **Salin tautan hasil** memakai ID/token pada URL fragment. Buka ulang lewat GET analisis mengirim token melalui `X-Access-Token`, lalu membersihkan fragment dari address bar. Pemilik tautan bisa membaca hasil sampai kedaluwarsa. Token/input tidak disimpan ke localStorage/sessionStorage dan tidak dicetak oleh kode aplikasi.
- Laporan anonim mengirim target teks/URL, alasan dan consent redaksi. Token pelapor hanya di memori, tidak terkait akun login. Respons duplikat ditampilkan; penerimaan laporan belum menjadi persetujuan moderasi atau sinyal komunitas.
- Admin memakai summary, filter/pagination laporan, detail, keputusan terima/tolak/duplikat dengan alasan, audit keputusan, daftar feedback dan metadata penilai. Ringkasan/daftar dimuat ulang setelah keputusan. Konflik/network error tidak mengirim ulang keputusan otomatis. Status `not_measured` ditampilkan **Belum diukur**, metrik null **belum tersedia**. Backend tetap menentukan otorisasi.

## Menjalankan OCR lokal

Jalankan `./scripts/dev.ps1 storage` dan `./scripts/dev.ps1 worker` selain API/frontend. Azurite, PostgreSQL, Tesseract dan data `ind+eng` harus tersedia sesuai panduan lokal. Tanpa antrean/worker yang aktif, analisis teks/URL tetap dapat dipakai tetapi OCR belum dapat selesai.

## Verifikasi revisi visual sebelumnya

- `npm test`: 9/9 lulus dengan Node 22 dan TypeScript global (termasuk pemeriksaan sintaks TS/TSX rekursif, pemetaan API, favicon, enam background dan tiga SVG, indikator berdasarkan evidence).
- Pemeriksaan aset: enam WebP memiliki dimensi 2724 × 1689, alpha identik, dan PSNR RGB di atas 38 dB dibanding PNG sumber; tiga orb SVG identik byte-for-byte dengan ekspor. Tidak ada screenshot acuan yang digunakan sebagai background.
- Chromium offline: 50 render fixture (dua tema × lima state idle/scanning/low/medium/high × lima ukuran layar 1549×960, 971×602, 1366×768, 390×844 dan 320×568). Komponen TSX asli ditranspilasi dan dirender statis dengan state pengujian; diperiksa decoding gambar, filter background, urutan wordmark/logo, horizontal overflow, benturan heading/orb/chip/rail/input, serta koordinat orb pada rasio referensi. Pemeriksaan pertama menemukan chip kanan terlalu sempit dan label skor tertimpa CSS lama; keduanya diperbaiki dan 50 render diperiksa kembali. Font web menggunakan fallback pada pengujian offline. Fixture bukan runtime React penuh atau pengujian API hidup.
- Untuk membuat fixture statis sendiri setelah instalasi, jalankan `node tests/render-scenes.cjs <folder-output>`. Untuk uji otomatis layout offline opsional, gunakan Python dengan Playwright dan Chromium terpasang: `python tests/check-visual.py <folder-output>` (atur `CHROMIUM_EXECUTABLE` jika memakai Chromium sistem). Fixture tidak masuk production bundle.
- `npm ci` masih gagal mengakses registry npm di lingkungan pengerjaan (`EAI_AGAIN`); karena dependensi tidak terpasang, production build/typecheck penuh dan end-to-end API/PostgreSQL/OCR worker belum dapat diverifikasi. Tidak ada perubahan pada backend, dependency manifest, atau lockfile.

Checklist lokal setelah instalasi: jalankan `npm ci`, `npm test`, `npm run build`, `npm run dev`; uji teks/URL/OCR, light/dark saat idle/scanning/hasil, ketiga status dan favicon, reset, riwayat, tautan hasil, login/logout, report anonim, feedback dan admin. Gunakan data/konfigurasi backend nyata untuk menguji mode AI/hybrid dan kegagalan layanan.

## UX update — panel, authentication, idle animation

- The explanation sheet now has a fixed header, independent scrolling content, consistent section/card spacing, a risk overview and prioritized evidence/action cards. Technical details remain available in an expandable section.
- Transaction/data-sharing advice starts unselected. Explicit choices use a visible checkmark, active border and background. Feedback choices use buttons, require a helpfulness selection, show a character count and confirmation, and preserve the existing API payload.
- Authentication uses the original CERNO logo, a neutral green identity across risk states, and an accessible password visibility toggle.
- Idle-only orbital particles, light flow, crystal breathing, energy pulses and wayang glints complement the existing motion. The orb anchor, six original backgrounds and result animations are unchanged. Reduced-motion preferences disable decorative effects.
- The scan cancel control preserves the current input instead of resetting it; clicking the already-selected input mode no longer discards the result or draft.

### Verification of this update

- `npm test` (using the environment's available global TypeScript via `NODE_PATH`): 14/14 passed, including decision state, feedback request payload, expiry handling, password visibility, recursive TS/TSX syntax and existing contract tests.
- Offline Chromium fixture: 70 geometry scenarios, 12 motion cycles, 2 idle motion scenarios (including reduced-motion toggling) and 48 responsive panel scenarios passed. These use transpiled actual component markup and styles with stubbed React hooks/auth and test data, not a full React/backend integration test. Component event handlers were exercised with a hook fixture separately.
- The production build could not be completed here: `vite/client` type definitions and installed project dependencies were unavailable. Run `npm ci`, `npm test`, `npm run build`, and `npm run dev` in your existing frontend environment. No dependency or backend changes are required; both package manifests and all 16 files in `public/assets` are unchanged from the motion update.

Optional offline layout checks (requires TypeScript, Python Playwright and Chromium):

```sh
node tests/render-scenes.cjs /tmp/cerno-ux-scenes
python tests/check-visual.py /tmp/cerno-ux-scenes
python tests/check-panels.py /tmp/cerno-ux-scenes
```

## Atmosphere & result audio update

- Fixed the visible rectangle in the idle mist: replaced the corner-anchored moving gradient with two centered elliptical gradients that fade to fully transparent before every layer edge. The six original background images and orb anchor are unchanged. Reduced motion still disables the decorative idle atmosphere.
- Added original glass-like Web Audio cues for new successful analysis responses: ascending for low risk, a restrained two-note descending cue for medium risk, and a lower descending cue for high risk. These are original synthesized effects, not downloaded sounds. Kenney Interface Sounds (https://kenney.nl/assets/interface-sounds, CC0) was considered but the download was not accessible in the editing environment.
- A speaker button in the right rail toggles result sounds and persists the setting locally (`cerno-result-sound`). Default is enabled; audio is unlocked only by user interaction, never autoplayed on page load. The cue starts near the score reveal (160 ms), lasts less than one second, and is not repeated for theme changes, history, shared links, errors, or aborted analysis. If browser audio is unavailable or blocked, analysis continues silently. No dependencies or audio downloads at runtime.
- Verification: 18/18 Node tests passed, including recursive TS/TSX syntax, 70 geometry cases, 12 motion cycles, 2 idle-motion cases, reduced motion, 48 isolated fog phase samples (maximum adjacent luminance delta 2/255), and actual Chromium Web Audio scheduling for three cues and stopping/disposal. These remain offline browser fixtures, not full live React/backend E2E tests. The full production build still requires locally installed project dependencies.

Additional browser check (Python Playwright, Pillow, Chromium, and TypeScript):

```sh
python tests/check-atmosphere-audio.py
```

## Eye-origin reveal — performance revision

- Replaced the previous full-screen crossfade, oversized radial bloom, animated blur/drop-shadows, and screen-blended transition layers with one circular `clip-path` animation on the incoming original background, plus a small local eye flash. The incoming artwork is revealed spatially from the original SVG's coordinates, not recolored or faded in globally.
- The eye position is calculated from `object-fit: cover` and the actual `object-position` on each viewport, including portrait layouts. The unchanged source trace is retained alongside a tightly cropped mask with the same path. The initial eye flash lasts around 700 ms; the complete reveal lasts 1,180 ms, with the first 153 ms reserved for ignition.
- Only the three images for the selected light/dark theme are mounted and predecoded. At rest only one image is visible; during reveal the outgoing background stays behind the incoming background. Animation resources and temporary classes are removed on completion, cancellation, resize, theme change, or reduced-motion preference change. No eye reveal on a pure theme change, reset, or unchanged risk.
- Removed live backdrop blur from the stage rail/input and screen blending from idle fog/glints; kept translucent controls, ambient motion, original artwork, orb motion and result audio. Existing backend and dependency manifests remain untouched.
- Verification: 21/21 Node tests (including recursive TypeScript syntax); 12/12 offline Chromium eye reveal scenarios (3 viewport sizes × 2 modes × 2 changed risk levels), cancellation and reduced-motion checks. Sampled RAF frame intervals in this environment: median 16.7 ms, p95 33.3 ms. These are fixture-based timing observations, not a guarantee of device FPS or a production React/backend test. Full build requires local installed dependencies.

```sh
npm test
node tests/render-scenes.cjs /tmp/cerno-eye-scenes
python tests/check-eye-reveal.py /tmp/cerno-eye-scenes
```

### Bidirectional eye ignition (current revision)

This supersedes the earlier one-way 1,180 ms reveal described above.
- Same-theme risk changes in either direction use the same original eye trace and clipped artwork. Reset from suspicious/danger to idle therefore ignites the green eye before returning to green. Safe-to-idle (no colour change) and light/dark switching do not replay the risk reveal.
- Timeline: 0–320 ms local eye ignition while outgoing artwork stays fully visible; 320–520 ms first local colour spread; 520–1,600 ms radial propagation. Orb arrival is calculated from its actual on-screen distance using the same wave timeline. Score/title/chips and idle decoration are paced around that arrival. Input remains usable immediately; no new delay on the API request.
- The old independent orb CSS opacity transition was removed; one WAAPI colour handoff prevents stale third-colour layers on repeated transitions. Temporary effects are cleaned up on completion, resize, interruption and reduced-motion changes. Theme changes remain independent; no added dependencies or changes to backend, original assets or audio logic.
- Verification: 22 Node tests including recursive TS/TSX transpile syntax; 24/24 directional Chromium checkpoints across both themes and 3 viewport sizes; 4/4 real-time transitions; interrupted transition and reduced-motion checks. Offline fixtures use actual component markup, CSS and the production animation helper, not a running React/API application. Frame interval median 16.7 ms, p95 33.3 ms in this environment; hardware performance may vary. Production build and full backend integration remain unverified here.

### Contour glow refinement (latest)
- The eye now uses the exact source trace plus a pre-rendered 528×352 transparent glow mask (about 19 KB), with a smooth transparent perimeter. No oval, animated blur/filter, or animated shadow in the ignition. Only opacity is animated on the local glow; the existing spatial reveal remains bidirectional. Light mode uses a more saturated core, dark mode uses a luminous core.
- Orb halo and crystal reflection pause/hide during the reveal, then resume at completion; the halo extends beyond the opaque crystal. Login and registration retain the active risk palette and original status logo; the primary light-mode button uses a darker shade for legibility.
- Reduced motion explicitly disables sheet opening animations. No dependency or backend changes.
- Validation: 24/24 Node tests (including recursive syntax), 24/24 offline Chromium bidirectional transition checkpoints, 4/4 natural-duration transitions, interruption and reduced-motion checks, 48/48 panel scenarios. Headless fixture RAF intervals: median 16.7 ms, p95 33.4 ms; actual device performance may differ. The full React/Vite production build and live API integration were not tested because project dependencies are unavailable here.
