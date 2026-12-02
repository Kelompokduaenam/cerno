# Tahap 0 CERNO: keputusan dan hasil verifikasi

Tanggal: 2 Desember 2026. Status: fondasi lokal selesai; integrasi produk dan AI mengikuti tahap 1–8. Pengguna menyetujui seluruh saran keputusan tahap 0 dalam percakapan proyek.

## Keputusan yang berlaku

| Bidang | Keputusan dan keluaran |
|---|---|
| Frontend | React/TypeScript/Vite di apps/frontend menggantikan pilihan Next.js; wireframe lama menjadi referensi historis. |
| Backend | Python/FastAPI modular monolith, 20 operasi dasar + GET /auth/csrf. OpenAPI dari kode menjadi acuan payload. |
| Lingkungan | Native Windows, PostgreSQL development/tes terpisah, Azurite Blob/Queue 3.37.0 dan Tesseract ind+eng. |
| Origin | Frontend localhost:5173, API port 8000, path /api/v1 lewat proxy Vite; strictPort dan allowlist origin eksplisit. |
| Sesi/CSRF | Cookie HttpOnly, token CSRF stabil terikat sesi, recovery setelah refresh, mutasi memerlukan token, origin browser diperiksa. |
| Demo/MVP | Rules boleh untuk integrasi development dengan label jelas. Model terlatih/evaluasi wajib untuk menyebut MVP dengan AI selesai. Reputasi boleh disabled dengan keterbatasan eksplisit. |
| AI | Label biner teks, baseline TF-IDF/Logistic Regression, model URL leksikal dan manifest versi sesuai MODEL_CONTRACT. Target URL dikunci setelah audit data sebelum evaluasi test. |
| Pengujian | Rencana 36 kasus dan 16 pemeriksaan risiko tetap berlaku; script 24 kasus eksternal merupakan subset yang perlu dipetakan. |
| Peran | Galang fondasi/backend/kontrak; Nabila integrasi UI; Farand dataset/model/evaluasi. Anotasi/review dan pengujian melibatkan tim. |

## Verifikasi yang telah dijalankan

| Pemeriksaan | Hasil aktual | Batas bukti |
|---|---|---|
| Setup cluster CERNO | SCRAM pada loopback port 55432; cerno_dev dan cerno_test berhasil dibuat dan dimigrasikan | Tidak mengubah service PostgreSQL lain pada port 5432 |
| Alembic upgrade | Kedua database mencapai revision 7783e9a7c984 | Skema awal; recovery CSRF tidak memerlukan tabel baru |
| Unit/integrasi | 17 tes pytest lulus, termasuk PostgreSQL dan kasus recovery/tab, origin, sesi expired/revoked | Ini test function, bukan 17 dari 36 kasus worksheet |
| Dependency preflight | PostgreSQL/migrasi, Blob, Queue dan Tesseract bahasa ind+eng OK | Tidak menilai kualitas AI/OCR pada dataset |
| Frontend build | TypeScript + Vite production build berhasil | Alur UI produk masih memakai simulasi |
| Smoke HTTP/proxy | Frontend diakses, register/login, recovery CSRF dua kali dan logout berhasil melalui proxy Vite | Menggunakan requests, bukan interaksi panel UI oleh browser |
| Smoke OCR nyata | Gambar sintetis berbahasa Indonesia diunggah melalui proxy, masuk Blob/Queue, worker Tesseract memberi hasil yang memuat kata acuan | Satu sampel smoke, bukan laporan akurasi OCR |

Lingkungan verifikasi: Python 3.13.14, Node 22.15.0/npm 10.9.2, PostgreSQL 18, Azurite 3.37.0, Tesseract 5.4 dengan data ind+eng. Backend snapshot dependency berada di requirements-lock.txt dan frontend di package-lock.json. Satu peringatan deprecation Starlette/httpx muncul pada test runner; tidak ada tes gagal dari run ini.

Tes baru memeriksa bahwa refresh/tab berulang menghasilkan CSRF yang sama untuk satu sesi, CSRF sesi lain ditolak, cookie/CSRF lama dicabut setelah logout, metadata origin yang tidak sah ditolak, dan sesi CSRF lama bisa di-upgrade sekali. Token mentah tidak dimasukkan dalam catatan verifikasi ini.

## Serah-terima

- Nabila memakai [API_CONTRACT.md](API_CONTRACT.md) dan [openapi.json](openapi.json), termasuk alur /auth/me lalu /auth/csrf saat reload. Tahap 2 mulai dengan analisis teks/URL API nyata.
- Farand memakai [MODEL_CONTRACT.md](MODEL_CONTRACT.md); tahap 1 mengaudit label/provenance/split sebelum training. Artefak model belum dibuat oleh tahap 0.
- Galang memakai [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md), scripts setup/dev/test/smoke dan [TEST_PLAN](../TEST_PLAN.md) untuk menyiapkan sesi pengujian. Hasil worksheet tetap NOT RUN sampai masing-masing kasus dieksekusi.
- Azure tetap tahap setelah MVP lokal; subscription kampus belum diinspeksi atau dipakai membuat resource.

Checklist tahap 0: keputusan tercatat, kontrak diekspor, konfigurasi dan startup tersedia, migrasi/health/dependensi/build terverifikasi, keamanan recovery CSRF diuji. Langkah selanjutnya adalah kurasi dataset dan integrasi UI, bukan mengulang scaffold backend.
