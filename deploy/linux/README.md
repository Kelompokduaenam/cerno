# CERNO — satu VM Azure

Otomasi push `main` tersedia melalui [panduan CI/CD](cicd/README.md). Perlu pemasangan handler SSH dan secret GitHub satu kali; tidak otomatis aktif hanya dengan membuat file workflow.

Profil utama: `https`, PostgreSQL dan storage lokal dalam OS disk VM. Tidak membutuhkan akun Azure Storage. Panduan lama VPS/storage eksternal telah digantikan.

## Persiapan

Gunakan satu VM Ubuntu LTS x86_64 Standard_B2ls_v2 (2 vCPU/4 GiB), satu OS disk Standard SSD/HDD LRS maksimal 32 GiB, satu Public IP Standard dan NSG. Nama sesuai kelas: reguler-kelompok-26 atau iup-kelompok-26. Tanpa data disk, NAT/LB/Application Gateway/Firewall. Nyalakan hanya H-1 sesuai aturan kampus. Paket ini tidak membuat resource atau mengakses Azure.

Docker Engine + Compose v2, Git dan Python host harus tersedia. DNS domain mengarah ke VM; inbound 80/443 untuk HTTPS, SSH dibatasi operator. Jangan membuka PostgreSQL/API ke internet. Semua container berjalan dalam VM yang sama.

Repository di `/opt/cerno`; konfigurasi/model/backup di `/srv/cerno-private` (0700, milik operator). Gunakan kanal privat untuk transfer ZIP model, bukan Git. Import hanya tujuh anggota release dan memverifikasi hash, tanpa mengeksekusi sumber handover. Folder model baru, GID 10001, direktori 0750 dan file 0640, dipasang read-only. Konfigurasi 0600; jangan mencetak compose config/environment, memakai set -x, atau membagikan docker inspect.

```bash
cd /opt/cerno
sudo python3 deploy/linux/prepare.py models /srv/cerno-private/models.zip /srv/cerno-private/models-v1
python3 deploy/linux/prepare.py config /srv/cerno-private/deploy.env
bash deploy/linux/cerno.sh /srv/cerno-private/deploy.env https check
bash deploy/linux/cerno.sh /srv/cerno-private/deploy.env https build
bash deploy/linux/cerno.sh /srv/cerno-private/deploy.env https start
bash deploy/linux/cerno.sh /srv/cerno-private/deploy.env https status
```

Generator meminta origin HTTPS dan direktori model, membuat password URL-safe, tanpa kredensial Storage. Sesuaikan kepemilikan folder privat sebelum menjalankannya. Registrasi demo opt-in tanpa verifikasi email tetap berlaku; default backend production tertutup. Admin melalui perintah `admin EMAIL` (password interaktif).

## Operasional dan storage

API satu proses, worker OCR satu proses, cleanup setiap 15 menit. Startup menghentikan trafik, melakukan migrasi, memeriksa model tanpa dataset dan cleanup sebelum membuka aplikasi. Model final/hybrid tetap sama. `/healthz` memeriksa DB, bukan seluruh kemampuan OCR.

Screenshot privat dalam named volume `ocr`, hanya API/worker/cleanup dan proses maintenance yang memperoleh mount. Tidak ada route unduh file. Batas input 5 MB, total OCR default 512 MiB, minimum disk bebas 2 GiB; upload ditolak 503 bila penuh. Seluruh OS, image, DB, log dan volume berbagi OS disk 32 GiB. Build meminta ruang bebas minimal 8 GiB (bukan jaminan cukup), start minimal 2 GiB pada filesystem Docker. Docker rootless atau data-root khusus memerlukan penyesuaian pemeriksaan lokasi disk sebelum dipakai.

File terminal segera dihapus; TTL OCR 24 jam. Cleanup menghapus file yatim/temp tua dan mencoba ulang penghapusan gagal. Antrean berasal dari row PostgreSQL siap, dengan SKIP LOCKED, lease 5 menit dan maksimal 3 percobaan. Mematikan worker tidak kehilangan pekerjaan. Jangan mengganti OCR_BACKEND saat masih ada job/penanda penghapusan aktif; gunakan DB/storage terpisah atau selesaikan dan bersihkan lingkungan lama terlebih dahulu. Adapter azure tetap default setup development, sementara Compose selalu local-postgres; tidak ada fallback diam-diam.

Perintah wrapper: `logs`, `cleanup`, `stop`, `admin EMAIL`, `backup /absolute/file.dump`, dan `restore /absolute/file.dump --confirm-replace-database`. Stop mempertahankan volume. Docker log maksimal 3 x 10 MB per layanan, log operasi berotasi harian dengan retensi 14 hari. Tanpa access log/payload; tinjau error privat dan sunting sebelum dibagikan.

## Backup dan update

Backup database dibuat 0600 di luar repo. Screenshot sementara tidak dibackup; restore tidak menghidupkan kembali file yang sudah dihapus. Restore menghentikan aplikasi, mengganti hanya DB CERNO, menjalankan migrasi/rekonsiliasi job kehilangan file dan cleanup sebelum aplikasi dapat dibuka kembali. Gunakan backup sendiri yang tepercaya. Model, env dan sertifikat disimpan terpisah secara privat. Salin backup penting terenkripsi ke laptop; backup pada VM yang sama tidak melindungi dari kehilangan VM. Hapus backup melewati kebijakan retensi proyek secara manual.

Sebelum update, backup dan catat SHA commit/tag image. Simpan image lama, ubah RELEASE_TAG sesuai commit baru, build/start. Rollback hanya ke image/skema kompatibel; jika tidak kompatibel gunakan backup yang sesuai. Jangan down -v atau menghapus volume. Untuk ruang disk, hapus hanya ID image CERNO lama yang sudah dipastikan tidak dipakai; jangan menjalankan prune global. Image tidak memuat model/data dan dapat dibangun sebelumnya lalu dipindahkan melalui kanal privat.

Mode proxy lama tersedia pada 127.0.0.1:18080. Bila dipakai, atur TRUSTED_PROXY_CIDRS ke peer langsung yang terlihat Caddy, dan proxy host harus menimpa X-Forwarded-For/Proto serta meneruskan Host asli. Jangan gabungkan override proxy dan https. Jalur Azure utama memakai https mandiri dan volume sertifikat persisten.

## Smoke setelah deployment

Satu putaran dengan data sintetis: HTTPS dan deep link; healthz; login/CSRF/logout; analisis teks/URL dengan metadata model ready; satu upload screenshot Indonesia, polling, koreksi teks sebelum analisis; simpan/hapus hasil; feedback/laporan/Admin sesuai peran; cleanup dan log tanpa isi privat. Catat versi dan lulus/gagal, tanpa dataset AI atau stress test.

Build image, Caddy/TLS publik dan runtime Azure belum diverifikasi pada tahap penyiapan lokal. Tidak ada provisioning atau koneksi Azure otomatis.

## Hasil verifikasi lokal — 3 Desember 2026

Migrasi Alembic pada database khusus cerno_test berhasil. Sembilan tes storage/claim PostgreSQL/retry/retensi/OCR lama dan satu tes tambahan upload–polling–review lokal lulus (10 total). Tesseract menjalankan tepat satu screenshot sintetis Indonesia; dataset AI tidak dibuka. Kedua profil Compose, parsing Python dan bash -n lulus. Ada warning deprecation TestClient/httpx dari dependency yang sudah ada. Pengujian symlink pada Windows tidak dijalankan; guard tersedia dan perlu diverifikasi pada Linux bersama smoke deployment. Tidak membangun image, menjalankan container atau menghubungi Azure.
