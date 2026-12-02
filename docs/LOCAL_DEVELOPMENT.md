# CERNO: menjalankan dan memeriksa lingkungan lokal

Keputusan tahap 0, 2 Desember 2026: React/TypeScript/Vite + Python/FastAPI, PostgreSQL native Windows, Azurite 3.37.0, Tesseract 5.4 dengan `ind+eng`. Model terlatih belum tersedia; analisis lokal memakai aturan. Panduan ini menyiapkan fondasi untuk integrasi UI dan AI berikutnya.

## Prasyarat dan dependensi

- Python 3.13; lingkungan yang diverifikasi memakai 3.13.14.
- Node yang memenuhi requirement Vite dalam package terpasang; lingkungan yang diverifikasi memakai Node 22.15.0 dan npm 10.9.2.
- PostgreSQL native beserta `initdb`, `pg_ctl`, dan `psql`; pengujian tahap 0 memakai PostgreSQL 18.
- Tesseract; lokasi Windows yang diuji `C:/Program Files/Tesseract-OCR/tesseract.exe`.

Jalankan dari root repo. Frontend menggunakan `package-lock.json`; backend memakai snapshot dependency Windows/Python 3.13 di `requirements-lock.txt`. Ini snapshot lingkungan lokal, bukan lock lintas platform untuk deployment Linux.

```powershell
python -m venv apps/api/.venv
apps/api/.venv/Scripts/python.exe -m pip install -r apps/api/requirements-lock.txt
apps/api/.venv/Scripts/python.exe -m pip install --no-deps -e apps/api
Push-Location apps/frontend
npm ci
Pop-Location
npm install --global azurite@3.37.0
```

Instal Tesseract bila belum ada. Unduh data bahasa hanya dari sumber resmi proyek Tesseract:

```powershell
winget install --id UB-Mannheim.TesseractOCR -e
New-Item -ItemType Directory -Force apps/api/.venv/tessdata | Out-Null
Invoke-WebRequest 'https://github.com/tesseract-ocr/tessdata_fast/raw/refs/heads/main/ind.traineddata' -OutFile apps/api/.venv/tessdata/ind.traineddata
Invoke-WebRequest 'https://github.com/tesseract-ocr/tessdata_fast/raw/refs/heads/main/eng.traineddata' -OutFile apps/api/.venv/tessdata/eng.traineddata
```

Catat checksum dan sumber file bahasa saat membekukan kandidat uji. Script setup akan memilih folder bahasa di virtualenv; jika lokasi berbeda, atur `TESSDATA_PREFIX` dalam environment API/worker. Worker kini membaca pengaturan itu dari `.env` juga.

## Pilihan A: cluster PostgreSQL khusus CERNO

```powershell
apps/api/.venv/Scripts/python.exe scripts/setup_local.py
```

Script membuat cluster di `.local/postgres` dengan password acak dan SCRAM, terikat ke `127.0.0.1:55432`. Ia memakai binary PostgreSQL terpasang tanpa mengubah service PostgreSQL pada port 5432. Role `cerno_local` hanya untuk cluster development ini. Password tersimpan lokal di `.local/local.json` serta URL environment yang diabaikan Git. Batasi akses file tersebut ke akun OS pengembang.

Script membuat database `cerno_dev` dan `cerno_test`, file `apps/api/.env` serta `.env.testing`, lalu menjalankan migrasi untuk keduanya. Database testing memakai queue/container `cerno-test-ocr`, sehingga fixture layanan tidak bercampur dengan development.

Setup dapat dijalankan lagi untuk menyalakan cluster dan memeriksa migrasi. File environment yang sudah ada tidak ditimpa; jika ada `.env` manual sebelum setup pertama, script berhenti dan mengarahkan ke pilihan B. Jika port 55432 terpakai, pilih `--port 55433` pada setup pertama. Jangan menjalankan server lain pada port cluster CERNO.

## Pilihan B: PostgreSQL lokal yang sudah dikonfigurasi

Buat database `cerno_dev` dan `cerno_test` serta role khusus melalui administrator PostgreSQL lokal. Isi `apps/api/.env` dari `.env.example` dengan URL development, lalu buat `.env.testing` berisi konfigurasi yang sama dengan URL database `cerno_test`, `CERNO_TEST_DATABASE_URL` yang identik, serta queue/container tes terpisah. Jangan menyalin rahasia ke dokumentasi atau Git.

Migrasikan development dari `apps/api` dengan `alembic upgrade head`. Untuk database tes, jalankan dari root `apps/api/.venv/Scripts/python.exe scripts/test_local.py --migrate-only`; proses memilih `.env.testing` dan memeriksa suffix `*_test` sebelum migrasi. Script `setup_local.py` hanya memigrasikan cluster miliknya sendiri; tidak memodifikasi database eksternal.

Settings membaca `.env` relatif ke `apps/api`, sehingga perintah tidak bergantung pada current working directory. Environment proses mengungguli isi file. Gunakan hanya `ENVIRONMENT=development` atau `production`; nama environment tidak dikenal ditolak validasi.

## Menyalakan layanan

Jalankan setiap proses berikut di terminal terpisah dari root repo:

```powershell
./scripts/dev.ps1 storage
./scripts/dev.ps1 api
./scripts/dev.ps1 worker
./scripts/dev.ps1 frontend
```

| Layanan | Alamat atau lokasi |
|---|---|
| Frontend | `http://localhost:5173` |
| API dari frontend | `/api/v1`, melalui proxy Vite ke `http://localhost:8000` |
| OpenAPI interaktif | `http://127.0.0.1:8000/docs` |
| Health database/API | `http://127.0.0.1:8000/healthz` |
| PostgreSQL pilihan A | `127.0.0.1:55432`, database development dan tes terpisah |
| Blob / Queue Azurite | `127.0.0.1:10000` / `127.0.0.1:10001` |
| File emulator | `.local/azurite` |

Origin yang diizinkan adalah `http://localhost:5173`; port Vite dikunci agar tidak pindah diam-diam. Buka frontend menggunakan nama host itu. Mengaksesnya melalui `127.0.0.1:5173` atau host LAN membutuhkan keputusan konfigurasi origin yang sama. Jangan memakai wildcard CORS atau memercayai origin dari header forwarded.

API lokal HTTP memakai cookie host-only HttpOnly/SameSite=Lax dengan Secure=false khusus development. Production menggunakan Secure dan origin HTTPS yang dikonfigurasi. Ini setup lokal, belum konfigurasi deployment Azure.

## Memeriksa lingkungan dan menguji

```powershell
./scripts/dev.ps1 check
apps/api/.venv/Scripts/python.exe scripts/smoke_local.py
apps/api/.venv/Scripts/python.exe scripts/smoke_local.py --ocr
./scripts/dev.ps1 test
Push-Location apps/frontend
npm run build
Pop-Location
apps/api/.venv/Scripts/python.exe -m app.export_openapi
```

- `check` membaca koneksi/migrasi database, service Blob/Queue dan bahasa Tesseract tanpa membuat data aplikasi. Ini tidak memeriksa kualitas model atau integrasi UI.
- `smoke_local.py` memeriksa frontend HTTP, proxy, pendaftaran/login, CSRF berulang dan logout. Ia membuat akun sintetis pada database development. Flag `--ocr` membuat screenshot sintetis dan memerlukan worker aktif. Ini bukti fondasi melalui proxy, belum bukti panel UI telah terintegrasi.
- `test` memilih `.env.testing` sebelum app diimpor dan memverifikasi engine/URL database tes. Script tidak mengubah environment terminal pemanggil. Jangan menjalankan suite dengan database development.
- `export_openapi` membuat ulang `docs/openapi.json` dari kode. Sertakan pembaruan snapshot saat kontrak berubah.

Gunakan `python -m app.admin_cli admin@example.test` dari `apps/api` melalui Python virtualenv untuk membuat Admin development baru. Masukkan password lewat prompt. Jangan mendaftarkan email tersebut lewat route register terlebih dahulu karena CLI tidak menaikkan peran akun yang sudah ada.

Limiter tetap aktif: register 5/jam, login 10/15 menit, analisis 30/jam, laporan 5/jam, feedback 10/jam per proses/IP. Smoke test berulang akan mengonsumsi kuota. Fixture, override limiter, dan pengujian 429 perlu diisolasi sesuai TEST_PLAN.

## Menghentikan dan membersihkan

Hentikan API, worker, frontend dan storage memakai Ctrl+C pada terminal masing-masing. Untuk menghentikan cluster CERNO pilihan A:

```powershell
./scripts/dev.ps1 stop-database
```

Data development tetap disimpan, sehingga setup berikutnya bisa menyalakannya kembali. Script tidak menghapus database atau folder. Perintah cleanup satu kali adalah `./scripts/dev.ps1 cleanup`; jalankan berulang melalui penjadwal lokal ketika menguji retensi. Penjadwalan otomatis belum dibuat pada tahap 0. Hentikan layanan sebelum menyalin/memulihkan database.

## Batas verifikasi tahap 0

Fondasi lokal dan kontrak tersedia. Integrasi formulir/hasil frontend, model risiko terlatih, metrik AI, penilaian kualitas OCR menyeluruh, scheduler cleanup dan deployment Azure tetap mengikuti tahap selanjutnya. Rencana 36 kasus dalam TEST_PLAN belum otomatis dijalankan oleh smoke test atau suite unit.
