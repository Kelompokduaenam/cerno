# CI/CD CERNO ke VM Azure

Push/merge `main` memicu workflow aplikasi terpisah dari GitHub Pages. GitHub-hosted runner memeriksa skrip, lalu SSH memakai key khusus ke VM. Build berjalan di VM, tanpa registry atau resource Azure tambahan. Data/model tidak dikirim ke GitHub, tidak diunggah sebagai artifact, dan tidak masuk image. Hanya repository publik yang diambil server. Maintainer `main` harus tepercaya: kode pada branch ini dapat dijalankan sebagai administrator saat deployment.

Status paket: skrip/workflow disiapkan lokal; belum memasang handler atau mengaktifkan workflow di VM/GitHub. Jangan menandai deployment nyata berhasil sebelum run Actions dan health check selesai. Setiap restart satu VM menyebabkan jeda singkat. Tidak ada training atau pengulangan dataset AI.

## 1. Persiapkan perubahan di repository

Review, commit dan push branch `azure-cicd` secara terpisah. Siapkan handler dari branch tersebut di VM terlebih dahulu; baru merge ke main setelah key/secret siap. Jangan `git reset --hard` atau menimpa `/opt/cerno` yang sedang digunakan. Hotfix `prepare.py` yang ada di VM tetap dipertahankan; perbaikan permanen ikut perubahan ini.

Untuk mengambil paket CI/CD tanpa mengubah checkout aplikasi, jalankan di SSH Ubuntu:

```bash
git clone --branch azure-cicd --single-branch https://github.com/Kelompokduaenam/cerno.git /home/cerno/cerno-cicd-setup
```

Perintah memerlukan branch sudah dipush. Jika folder sudah ada, tinjau isinya; jangan menghapus atau menimpa otomatis. Sesudah merge, pemasangan baru dapat mengambil branch main sebagai gantinya.

## 2. Buat key deployment baru di laptop

Di PowerShell lokal, bukan dalam SSH:

```powershell
ssh-keygen -t ed25519 -f "$HOME\.ssh\cerno-deploy"
```

Untuk key otomasi ini saja, tekan Enter dua kali pada pertanyaan passphrase. Jangan menimpa key yang sudah ada; jangan memakai `cerno-azure` milik login interaktif. Private key tidak dikirim ke chat, commit, atau server. Upload hanya public key:

```powershell
scp -i "$HOME\.ssh\cerno-azure" "$HOME\.ssh\cerno-deploy.pub" cerno@cerno-kelompok26.japanwest.cloudapp.azure.com:/home/cerno/cerno-deploy.pub
```

## 3. Pasang handler dan rekam baseline di VM

Pastikan versi yang sekarang hidup sehat, tidak sedang ada migrasi/deployment lain. Di SSH Ubuntu:

```bash
cd /home/cerno/cerno-cicd-setup
sudo bash deploy/linux/cicd/install.sh /home/cerno/cerno-deploy.pub
```

Installer memasang kode root-owned di `/usr/local/lib/cerno-cd` dan wrapper `/usr/local/sbin/cerno-deploy`, memvalidasi sudoers, lalu mencatat `/opt/cerno` dan image/tag aktif sebagai baseline tanpa restart. Key baru ditambahkan dengan `restrict` dan forced command; key login lama tidak diubah. Handler menolak shell, SCP, forwarding dan perintah selain `deploy <40-hex-SHA>`. Jangan menguji key ini dengan membuka shell biasa karena memang akan ditolak.

Root handler hanya mengambil sumber dari repository CERNO yang URL-nya tetap. Handler tidak diperbarui otomatis oleh workflow; perubahan handler membutuhkan review dan instalasi ulang melalui SSH administratif. Installer berikutnya menjaga state baseline yang sudah ada. File `state.json` dan log perintah terakhir dibatasi akses root.

Dalam sesi SSH yang sudah terautentikasi, ambil public host key server:

```bash
printf 'cerno-kelompok26.japanwest.cloudapp.azure.com '
cat /etc/ssh/ssh_host_ed25519_key.pub
```

Salin satu baris lengkap hasilnya untuk known-hosts. Ini public host key, bukan private key. Jangan mengandalkan ssh-keyscan dari jaringan tanpa pembandingan; GitHub akan memakai StrictHostKeyChecking=yes.

## 4. GitHub Actions Secrets dan aktivasi

Buka repository GitHub → Settings → Secrets and variables → Actions.

Tambahkan repository secrets:

| Nama | Isi |
| --- | --- |
| `VM_DEPLOY_SSH_KEY` | Seluruh isi private key BARU `cerno-deploy`, termasuk baris BEGIN/END. Bukan key laptop dan bukan `.pub`. |
| `VM_SSH_KNOWN_HOSTS` | Satu baris hostname + public host key yang diperoleh dari sesi SSH VM tadi. |

Untuk menyalin private key baru ke clipboard laptop tanpa mencetaknya:

```powershell
Get-Content -Raw "$HOME\.ssh\cerno-deploy" | Set-Clipboard
```

Tempel langsung pada GitHub Secret, simpan, lalu kosongkan clipboard (`Set-Clipboard -Value ''`). Jangan screenshot isinya. Tambahkan **repository variable**, bukan secret: `DEPLOY_ENABLED` = `true`.

Merge perubahan ke `main`. Push tersebut langsung memicu deployment, sesuai pilihan tim. Jika main sudah memuat workflow, push berikutnya atau Actions → Deploy CERNO to Azure VM → Run workflow (branch main) dapat memicunya. Tidak ada approval tambahan yang diwajibkan workflow. Tombol manual tidak dapat menargetkan branch/commit sembarang.

Repo publik dapat di-fetch VM tanpa GitHub token. Tidak perlu PAT, kredensial Azure, model, password DB atau `.env` pada GitHub Secrets. Port SSH VM harus dapat dicapai GitHub-hosted runner; jangan membatasi hanya ke IP laptop jika ingin jalur ini bekerja. Paket tidak mengubah NSG.

## 5. Alur dan penanganan kegagalan

Workflow memakai concurrency tanpa membatalkan deployment aktif. VM mempunyai lock kedua; handler menolak deployment paralel. Commit yang sudah tertinggal dari HEAD main dilewati. Persiapan mengekspor hanya sumber runtime ke `/opt/cerno-releases/<SHA>`, memvalidasi Compose dan membangun image dengan tag SHA. Versi lama tetap hidup selama build dan pemeriksaan model.

Saat siap beralih, handler menghentikan trafik/worker, membuat backup privat, menjalankan migrasi/cleanup/start, memeriksa layanan dan HTTPS `/healthz`, lalu mempromosikan konfigurasi dan state. Password DB serta lokasi model tetap sama. Volume project `cerno-staging` dipakai ulang, tidak dihapus. File utama `/srv/cerno-private/deploy.env` diperbarui secara atomik setelah berhasil; setelah adopsi CI/CD file ini dimiliki root dan perintah operasional perlu sudo.

- Gagal build/pemeriksaan awal: aplikasi lama tetap aktif, workflow gagal.
- Gagal setelah pergantian dimulai: rollback aplikasi otomatis hanya jika hash berkas migrasi identik dan revisi DB masih sama. Workflow tetap gagal walaupun rollback berhasil.
- Migrasi berubah, kondisi tidak pasti, atau rollback gagal: layanan aplikasi dihentikan, state `blocked`, butuh operator. Tidak ada restore/downgrade DB otomatis.
- Koneksi terputus: periksa run dan state sebelum mencoba lagi. Fase `switching`/`blocked` tidak diteruskan otomatis. Fase `preparing` boleh dicoba ulang karena belum menghentikan versi lama.

Log Actions hanya fase/kode dan SHA. Diagnostik child tersimpan privat pada `/var/lib/cerno-deploy/last-command.log` (maksimal 2 MB); jangan membagikannya tanpa redaksi karena output tool dapat mengandung informasi sensitif. State berada di `/var/lib/cerno-deploy/state.json`. Jangan menjalankan update manual bersamaan dengan Actions.

## 6. Pemulihan manual

1. Set repository variable `DEPLOY_ENABLED=false`. Tunggu deployment yang sedang berjalan berakhir; variable ini menghentikan run berikutnya, tidak menghentikan proses yang sudah dimulai.
2. Periksa state dengan `sudo cat /var/lib/cerno-deploy/state.json` (metadata path/SHA saja), lalu periksa diagnostik secara privat.
3. `active` adalah release terakhir sukses, `candidate` adalah percobaan gagal. Gunakan path dan env dari state, jangan menebak SHA/tag.
4. Jika skema berubah, nilai kompatibilitas sebelum menghidupkan versi lama. Bila perlu restore backup, gunakan perintah restore terkonfirmasi yang ada dengan backup dan sumber yang sesuai. Restore mengganti DB CERNO, jadi keputusan ini selalu manual dan dapat kehilangan data setelah backup.
5. Jalankan wrapper dari release yang dipilih dengan env miliknya: `sudo bash PATH_RELEASE/deploy/linux/cerno.sh PATH_ENV https start`, lalu periksa status dan URL `/healthz`. Jangan memakai build/tag yang tidak cocok dengan skema.
6. Setelah aplikasi sehat, jalankan `sudo /usr/local/sbin/cerno-deploy --adopt PATH_RELEASE PATH_ENV` dengan path release/env tadi. Perintah administratif ini memeriksa layanan dan HTTPS, menyimpan salinan state lama, mempromosikan konfigurasi dan mengembalikan fase ke idle. Perintah ditolak melalui key deployment terbatas. Tidak mengubah skema atau menghidupkan aplikasi; lakukan pemulihan pada langkah sebelumnya dahulu. Setelah itu baru pertimbangkan mengaktifkan DEPLOY_ENABLED kembali.

Rollback deployment tidak mengembalikan data yang telah dihapus retensi. Model tetap memakai paket final privat yang sama. Simpan backup penting di laptop melalui jalur privat.

## 7. Retensi dan menjelang presentasi

Simpan dua release sukses terbaru, tiga backup otomatis terbaru pada `/srv/cerno-private/backups/auto-deploys`, serta baseline awal `/opt/cerno` sebagai cadangan yang tidak dihapus otomatis. Backup manual `pre-presentation.dump` tidak disentuh. Image dihapus hanya dengan tag release CERNO yang diketahui, tanpa force; image yang masih digunakan tidak dipaksa hilang. Tidak ada prune global/build cache/volume. Kekurangan ruang membatalkan build/start; jika dibutuhkan, operator membersihkan cache/image yang sudah dipastikan aman.

Untuk membekukan demo, set `DEPLOY_ENABLED=false` dan hindari deployment manual selama presentasi. Tidak ada deployment yang menyalakan VM atau membuat resource Azure. Sesudah penilaian ikuti instruksi kampus untuk penghentian/penghapusan resource dan hapus secret deployment yang tidak lagi diperlukan.

## Verifikasi

Pemeriksaan implementasi dibatasi pada sintaks dan simulasi kontrol: perintah tidak sah, perubahan tag tanpa perubahan rahasia, gagal build tanpa stop, rollback startup pada migrasi identik, penolakan rollback migrasi berubah, dan backup sebelum start. Tidak menjalankan SSH/Docker/DB, build image, OCR atau dataset AI dalam tes ini. Satu deployment nyata dipantau setelah setup secret/server dilakukan; itu masih langkah aktivasi, bukan hasil tes lokal.

Hasil lokal 3 Desember 2026: **7 simulasi lulus**, Bash/Python syntax dan struktur workflow valid, diff tanpa whitespace error. Termasuk penolakan rollback saat revisi DB berubah meski berkas migrasi identik. Tidak ada build image, akses SSH, koneksi DB, OCR, perubahan GitHub Secrets/variable, atau koneksi Azure dalam pemeriksaan ini.
