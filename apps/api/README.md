# CERNO API

Backend FastAPI untuk 20 operasi dasar dan GET /auth/csrf (21 operasi API). Penilaian memakai **baseline aturan**, bukan model AI terlatih. Pemeriksaan reputasi URL belum terhubung ke provider; hasil menyebut `not_checked`. URL pengguna tidak dikunjungi oleh server.

Tahap 0 (2 Desember 2026) menetapkan React/Vite pada frontend, setup native Windows dan kontrak integrasi. Gunakan [panduan lokal lengkap](../../docs/LOCAL_DEVELOPMENT.md), [kontrak API](../../docs/API_CONTRACT.md), [snapshot OpenAPI](../../docs/openapi.json) dan [kesepakatan AI](../../docs/MODEL_CONTRACT.md). Panduan lokal menyediakan cluster database development/tes terpisah tanpa mengubah service PostgreSQL yang sudah ada.

## Menjalankan di Windows

Prasyarat: Python 3.13, PostgreSQL, Node.js untuk Azurite, dan Tesseract OCR dengan data bahasa `ind` serta `eng`. [Azurite](https://learn.microsoft.com/en-us/azure/storage/common/storage-install-azurite?tabs=npm) mengemulasikan Azure Blob dan Queue secara lokal. [Data bahasa Tesseract](https://github.com/tesseract-ocr/tessdata_fast) menyediakan `ind.traineddata` dan `eng.traineddata`.

```powershell
cd E:\cerno\apps\api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
Copy-Item .env.example .env
npm install --global azurite@3.37.0
azurite --location "$env:TEMP\cerno-azurite" --silent
```

Pada terminal lain, instal Tesseract dan data bahasanya jika belum tersedia:

```powershell
winget install --id UB-Mannheim.TesseractOCR -e
New-Item -ItemType Directory -Force .venv\tessdata | Out-Null
Invoke-WebRequest 'https://github.com/tesseract-ocr/tessdata_fast/raw/refs/heads/main/ind.traineddata' -OutFile .venv\tessdata\ind.traineddata
Invoke-WebRequest 'https://github.com/tesseract-ocr/tessdata_fast/raw/refs/heads/main/eng.traineddata' -OutFile .venv\tessdata\eng.traineddata
$env:TESSDATA_PREFIX = (Resolve-Path .venv\tessdata).Path
```

Buat database PostgreSQL bernama `cerno`, lalu ubah `DATABASE_URL` di `.env` sesuai akun lokal. Jangan commit `.env`. Jalankan migrasi dan ketiga proses ini pada terminal terpisah:

```powershell
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000 --no-access-log
.\.venv\Scripts\python.exe -m app.ocr.worker
.\.venv\Scripts\python.exe -m app.maintenance
```

Perintah maintenance menjalankan pembersihan satu kali; jadwalkan berulang untuk menegakkan penghapusan fisik. API menolak akses data kedaluwarsa segera, meski pekerjaan pembersihan belum berjalan. Untuk membuat Admin secara administratif:

```powershell
.\.venv\Scripts\python.exe -m app.admin_cli admin@example.com
```

Jika Tesseract tidak berada di `PATH`, isi `TESSERACT_CMD` dengan path lengkap ke `tesseract.exe`. Atur `TESSDATA_PREFIX` pada terminal worker, seperti contoh di atas. Instalasi lokal yang diuji memakai `C:\Program Files\Tesseract-OCR\tesseract.exe` dan data bahasa di `.venv\tessdata`. `GET http://localhost:8000/docs` menampilkan skema OpenAPI.

## Alur API

Semua route berikut memakai prefiks `/api/v1`. Respons kesalahan memakai `application/problem+json`. Token hasil dan OCR dikembalikan **sekali** pada respons pembuatan; klien menyimpannya sementara dan mengirim melalui header `X-Access-Token`, bukan URL. Frontend dapat menaruh token hasil pada fragmen URL untuk tautan yang bisa dibuka ulang. Semua respons API memakai `Cache-Control: no-store`.

| Alur | Permintaan penting |
|---|---|
| Analisis | `POST /analyses` dengan `{"input_type":"text","text":"..."}` atau `{"input_type":"url","url":"https://example.org"}`; `GET /analyses/{id}` memakai `X-Access-Token`. |
| Screenshot | `POST /ocr-jobs` multipart field `screenshot` (PNG/JPEG, maks. 5 MB), kemudian `GET /ocr-jobs/{id}` dengan `X-Access-Token`. Setelah pengguna meninjau teks, `POST /analyses` dengan `input_type:"screenshot"`, `text`, `ocr_job_id`, dan `ocr_access_token`. Satu job hanya dapat menghasilkan satu analisis. |
| Akun | `POST /auth/register` dan `/auth/login` menerima email/password; login memberi cookie HttpOnly dan csrf_token. Setelah refresh panggil GET /auth/me lalu GET /auth/csrf; token stabil per sesi dan tidak membatalkan tab lain. POST /auth/logout membutuhkan X-CSRF-Token. |
| Riwayat | `POST /history` menerima `analysis_id` dan `access_token`, serta cookie sesi dan `X-CSRF-Token`. `GET /history`, `GET /history/{id}`, dan `DELETE /history/{id}` hanya untuk pemilik; DELETE juga membutuhkan CSRF. |
| Feedback | `POST /analyses/{id}/feedback` menerima `helpful`, `verdict` (`correct`, `too_high`, `too_low`, `unsure`), dan `comment` opsional. Gunakan token hasil; jika ada sesi login, sertakan CSRF. |
| Laporan | `POST /reports` menerima `target_type` (`url`/`text`), `target`, `reason`, dan `consent:true`. Simpan `reporter_token` respons untuk deduplikasi melalui `X-Reporter-Token`; laporan belum menjadi sinyal sebelum diterima Admin. |
| Admin | `GET /admin/summary`, `/admin/reports`, `/admin/reports/{id}`, `/admin/feedback`, `/admin/models`; `POST /admin/reports/{id}/decisions` menerima `decision` (`accepted`, `rejected`, `duplicate`) dan `reason`, dengan cookie Admin dan CSRF. |

Contoh cepat memakai PowerShell setelah API hidup:

```powershell
$api = 'http://localhost:8000/api/v1'
$hasil = Invoke-RestMethod "$api/analyses" -Method Post -ContentType 'application/json' -Body '{"input_type":"text","text":"Segera kirim OTP Anda"}'
Invoke-RestMethod "$api/analyses/$($hasil.id)" -Headers @{ 'X-Access-Token' = $hasil.access_token }
```

## Batas tahap ini

- Registrasi langsung aktif hanya pada `ENVIRONMENT=development`. Pada `production`, registrasi ditolak sampai verifikasi email tersedia.
- Baseline aturan menghasilkan indikator yang dapat dijelaskan, tetapi belum memiliki metrik evaluasi model. `GET /admin/models` menyatakan `not_evaluated`.
- Adapter reputasi URL mengembalikan `not_checked`; kegagalan provider mendatang harus menghasilkan `incomplete`, bukan klaim aman.
- Pembatasan permintaan saat ini berada di memori proses untuk uji lokal. Deployment multi-replica memerlukan limiter bersama.
- Azure deployment, provider OCR Azure, layanan email, MFA Admin, dan integrasi frontend belum termasuk tahap ini.

## Pengujian

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Untuk uji integrasi PostgreSQL, siapkan database disposable dengan nama berakhiran `_test`, jalankan migrasi terhadapnya, lalu set `DATABASE_URL` dan `CERNO_TEST_DATABASE_URL` ke URL database itu sebelum `pytest`. Uji OCR memakai mock untuk kegagalan deterministik, dan satu uji manual dengan Tesseract, Azurite, PostgreSQL, serta screenshot berbahasa Indonesia memeriksa jalur nyata.

Dari root repo, `./scripts/dev.ps1 test` memilih `.env.testing` pada proses anak dan memastikan URL engine sesuai database tes. Suite awal memiliki satu tes integrasi lintas modul yang mencakup banyak request; jumlah test function tidak sama dengan jumlah kasus worksheet. Hasil tahap 0 tercatat di [docs/STAGE_0.md](../../docs/STAGE_0.md).

## Worker dan retensi otomatis

Pembaruan 2 Desember 2026: worker memakai lease 5 menit, retry storage maksimal 3 percobaan (30/60 detik), fencing token, dan cleanup Blob yang dapat dicoba kembali terpisah dari metadata kedaluwarsa. Jalankan migrasi Alembic sebelum worker/API. Scheduler lokal: `./scripts/cleanup-task.ps1 install|status|run|uninstall` dari root. Petunjuk operasional dan batas bukti tes ada di [panduan lokal](../../docs/LOCAL_DEVELOPMENT.md#ketahanan-ocr-dan-cleanup-otomatis--2-desember-2026). Penghapusan fisik memerlukan database/storage dan laptop yang tersedia; API tetap menolak akses saat kedaluwarsa.

## Adapter AI kandidat lokal

Branch ai-adapter menambahkan inferensi opsional sebagai sinyal tambahan tanpa mengubah skor aturan. Dependency terpisah, persiapan binary lokal, status PSL URL, metadata API/Admin dan batas verifikasi tersedia di [panduan adapter](../../docs/ai/ADAPTER.md). Handover dan model lokal tidak dipublikasikan. AI_MODE=candidate hanya untuk development.

Mode model final tersedia melalui `python scripts/prepare_ai.py --mode final --activate-local` dari root, setelah file hasil finalisasi tersedia lokal. Restart API setelah aktivasi. Dalam mode final, AI relevan yang gagal menghasilkan 503; skor utama tetap aturan. Panduan aktivasi/rollback, Linux PSL discovery dan batas verifikasi: [adapter AI](../../docs/ai/ADAPTER.md#model-final--pembaruan-2-desember-2026). Jangan menaruh binary/dataset dalam Git.

## Skor gabungan AI

Pada AI_MODE=final, set RISK_POLICY=hybrid-v1 lalu restart API untuk mengaktifkan hybrid-risk-v1. Default contoh tetap rules-v1 untuk rollback eksplisit. Model/threshold tidak berubah; skor produk adalah indeks gabungan, bukan probabilitas. Breakdown dan batas validation (termasuk precision triage URL 53.63%) dijelaskan pada [HYBRID_POLICY.md](../../docs/ai/HYBRID_POLICY.md). Data/binary/laporan lengkap tetap lokal; tidak mengulang test dataset.
