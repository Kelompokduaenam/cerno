# Frontend CERNO

Jalankan dari root dengan `./scripts/dev.ps1 frontend`, setelah API/database hidup sesuai [panduan lokal](../../docs/LOCAL_DEVELOPMENT.md). Frontend memakai path relatif `VITE_API_BASE=/api/v1`, cookie same-origin dan proxy Vite pada `http://localhost:5173`.

## Integrasi frontend, 2 Desember 2026

Branch `frontend-integration` melanjutkan `frontend-auth`. Galang mengambil alih integrasi frontend; Nabila membantu Farand pada data dan AI. Komposisi stage/rail/sheet, wayang, warna risiko dan mode gelap dipertahankan.

- Analisis teks/URL memakai POST `/analyses`, bukan timer atau skor browser. Skor, tingkat risiko, bukti, status pemeriksaan, URL/komunitas, keterbatasan, rekomendasi dan versi berasal dari backend. Penilai tetap **baseline aturan, belum model AI terlatih**. Reputasi yang belum dikonfigurasi tidak diklaim aman; server tidak membuka URL tujuan.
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

## Bukti verifikasi dan batasnya

Pada 2 Desember 2026, production build akhir (`npm run build --prefix apps/frontend`, TypeScript + Vite) lulus. Satu sesi smoke browser terarah memakai PostgreSQL/API, Azurite dan Tesseract lokal memeriksa:

- Analisis teks dan URL nyata, validasi URL, detail hasil dan buka ulang tautan melalui GET/header token.
- Registrasi/login, pending save sekali, feedback hasil aktif, detail snapshot baca saja, hapus riwayat, logout dan hilangnya menu Admin.
- Laporan anonim dengan consent serta deduplikasi.
- Screenshot percakapan sintetis berbahasa Indonesia: upload, tutup/buka panel saat job berjalan, ekstraksi Tesseract nyata, koreksi teks, baru analisis. Respons final memuat teks koreksi.
- Login Admin nyata, ringkasan/daftar/detail, keputusan dan audit tersimpan, daftar feedback (empty state setelah feedback milik riwayat dihapus), serta metadata baseline tanpa metrik palsu.
- Error layanan analisis, hasil kedaluwarsa dan OCR gagal memakai respons yang diinjeksi di browser; ini bukti penanganan UI, bukan simulasi gangguan infrastruktur nyata. Pembukaan fragment di tab yang sama diperbaiki dari temuan smoke.

Selector smoke disesuaikan selama sesi tanpa mengulang alur yang sudah lewat. Build awal sempat gagal karena encoding file, kemudian diperbaiki ke UTF-8; build akhir setelah perbaikan lulus. Tidak menjalankan ulang suite backend atau 36 kasus TEST_PLAN. Pagination batas >20, balapan moderasi multi-Admin, timeout OCR 2 menit, serta semua skenario retensi/otorisasi belum diuji ulang end-to-end pada sesi ini. Bukti auth/CSRF sebelumnya tetap tercatat pada commit `frontend-auth`; pengujian penerimaan lengkap menunggu tahap 8. Artefak smoke berada di `.local/` dan `.playwright-cli/` yang diabaikan Git.

Belum termasuk model teks/URL terlatih, evaluasi AI/akurasi OCR pada dataset, provider reputasi eksternal, ketahanan worker lanjutan dan deploy Azure. Tidak ada perubahan backend pada integrasi ini.
