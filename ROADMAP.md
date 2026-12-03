# Roadmap CERNO sampai MVP berjalan di lokal

Tanggal penyusunan: 27 November 2026. Status: keputusan tahap 0 disetujui; integrasi frontend dilanjutkan.

Pembaruan 28 November 2026: menambahkan persiapan sesi testing minggu depan dan rujukan ke TEST_PLAN.md.

Pembaruan 2 Desember 2026: pengguna menyetujui keputusan tahap 0. Fondasi diimplementasikan dan diverifikasi; lihat [hasil tahap 0](docs/STAGE_0.md). Sesi testing yang disebut "minggu depan" saat penyusunan kini merujuk minggu berjalan 30 November–6 Desember; hari H tetap belum ditentukan.

Tujuan: anggota tim dapat menjalankan CERNO di komputer lokal, membuka frontend, menganalisis teks/URL/screenshot dengan model terlatih, serta memakai akun, riwayat, laporan, feedback, dan fungsi Admin melalui alur yang terhubung ke database.

Roadmap ini mengurutkan pekerjaan berdasarkan dependensi. Nomor tahap menunjukkan urutan, bukan minggu atau janji tanggal selesai. Tim dapat mengerjakan beberapa jalur bersamaan setelah prasyaratnya terpenuhi.

## 1. Dasar penyusunan dan status saat ini

### Sumber konteks

| Sumber | Bagian yang dipakai |
|---|---|
| PDF `Konsep Senpro - Cerno.pdf` yang diberikan pengguna | Halaman 1: peran tiga anggota; 4 dan 54: fitur; 29: kandidat dataset; 30–53: keputusan arsitektur; 68–75: rancangan AI hybrid; 81–82: OCR; 90–94: dataset/evaluasi; 99 dan 102: risiko/batas produk. Nomor halaman mengikuti urutan halaman PDF. |
| [ARCHITECTURE.md](ARCHITECTURE.md) v0.15 | Modular monolith, katalog 20 operasi dasar + pemulihan CSRF, sesi cookie, Admin, batas data keluar dan retensi; keputusan React/Vite terbaru. |
| [PRODUCT.md](PRODUCT.md) | Penilaian risiko berbahasa Indonesia, bukti yang dapat dipahami, rekomendasi, dan privasi. |
| [Panduan backend](apps/api/README.md) dan kode `apps/api/` | Kemampuan yang sudah tersedia serta batas implementasi lokal. |
| Kode `apps/frontend/` | React/Vite, proxy `/api`, komponen UI yang sudah ada, dan integrasi analisis/OCR/riwayat/komunitas/Admin. |
| PDF `W11_21_Smart Bill 3.pdf`, 16 halaman | Struktur worksheet: profil operasional, estimasi/alokasi, test case, prosedur manual/otomatis, dan tiga karakteristik kualitas. Implementasinya mengikuti CERNO melalui [TEST_PLAN.md](TEST_PLAN.md). |

PDF memuat beberapa generasi rancangan. Gunakan bagian keputusan arsitektur dan `ARCHITECTURE.md` untuk menyelesaikan perbedaan: tiga anggota tim, satu peran Admin untuk moderasi, sesi cookie, serta Azure Queue Storage. Contoh Service Bus, JWT, route API lama, bobot skor, atau tim 4–5 orang pada analisis mendalam tidak otomatis menjadi keputusan implementasi.

Pengguna menyetujui React/Vite pada 2 Desember 2026; ARCHITECTURE.md v0.15 mencatat penggantian Next.js. Lanjutkan apps/frontend/ dan jadikan wireframe/ referensi historis. Kontrak OpenAPI dan panduan lokal tersedia pada docs/.

### Kondisi awal yang terverifikasi dari repo

| Bagian | Sudah ada | Pekerjaan tersisa |
|---|---|---|
| Frontend | React, TypeScript, Vite, Tailwind, UI analisis dan panel akun/OCR/riwayat/laporan/Admin | Integrasi API analisis, OCR nyata dengan review, simpan/detail/hapus riwayat, feedback, laporan dan Admin tersedia di branch `frontend-integration`. Model terlatih dan uji MVP lengkap masih menunggu tahap AI/8. |
| Backend | FastAPI, 20 operasi API, model SQLAlchemy, migrasi Alembic, cookie sesi, CSRF, riwayat, laporan, feedback, moderasi | Audit kontrak dan perilaku saat browser benar-benar memakai API; tambah adapter model, metadata evaluasi, dan pengujian yang belum tercakup. |
| AI risiko | Aturan awal `baseline-rules-v1` | Repo belum memuat pipeline training, dataset terkurasi, atau artefak model terlatih. |
| URL | Ekstraksi, beberapa ciri leksikal, adapter reputasi yang belum dikonfigurasi | Normalisasi yang konsisten, model URL, pengujian ekstraksi, dan integrasi reputasi jika akses tersedia. |
| OCR | Worker Python, Tesseract, Azure Blob/Queue SDK yang bisa memakai Azurite | Integrasi UI, evaluasi sampel, ketahanan worker, dan pembersihan yang terjadwal. |
| Pengujian | Riwayat pekerjaan mencatat 8 tes lulus dan uji OCR nyata pada lingkungan lokal | Hasil tersebut merupakan bukti tahap sebelumnya, bukan hasil pengujian ulang seluruh aplikasi pada tanggal roadmap ini. |

## 2. Batas MVP lokal

### Fitur wajib

1. Pengunjung menganalisis teks Indonesia dan URL tanpa akun.
2. Backend mengekstrak URL dari pesan dan memeriksa ciri URL tanpa mengunjungi situs tujuan.
3. Backend menjalankan model teks terlatih dan model URL terlatih pada input yang relevan, lalu menggabungkan sinyal dengan aturan dan komunitas.
4. UI menampilkan tingkat risiko, skor, bukti, status pemeriksaan, keterbatasan, versi model, dan tindakan berikutnya. Risiko rendah tetap disertai batas pemeriksaan.
5. Pengunjung mengunggah screenshot, menunggu OCR, meninjau/mengoreksi teks, lalu meminta analisis final.
6. Pengguna mendaftar dan masuk dalam mode development, menyimpan hasil berdasarkan persetujuan per hasil, serta membuka dan menghapus riwayat pribadi.
7. Pengunjung mengirim feedback dan laporan anonim. Admin meninjau laporan, memutuskan terima/tolak/duplikat, melihat feedback, dan memantau ringkasan serta versi model.
8. Tim dapat menyalakan layanan, menjalankan migrasi, memuat model, membuat Admin, menguji, dan membersihkan data mengikuti dokumentasi.

### Keputusan batas pengerjaan

- Model teks pertama memakai klasifikasi biner `non_risky`/`risky`, salah satu alternatif dalam PDF halaman 71. UI tetap memakai tiga tingkat risiko hasil agregasi. Label model dan label produk harus dicatat sebagai dua hal yang berbeda.
- Model teks awal: TF-IDF word/character n-gram + Logistic Regression. Bandingkan dengan aturan dan prediksi kelas mayoritas. IndoBERT menjadi eksperimen berikutnya jika baseline belum memenuhi target atau tim memiliki sumber daya untuk perbandingan yang adil.
- Model URL awal memakai fitur yang dapat dihitung dari URL mentah di lokal dan Logistic Regression. Model tambahan hanya perlu jika evaluasi menunjukkan kebutuhan konkret.
- OCR lokal memakai Tesseract `ind+eng`, Blob dan Queue memakai Azurite, database memakai PostgreSQL. Jalankan model risiko dalam proses backend melalui adapter.
- Reputasi eksternal memiliki dua konfigurasi yang jelas: provider aktif bila akses dan ketentuannya sudah diverifikasi, atau provider tidak dikonfigurasi. Konfigurasi kedua boleh dipakai untuk demo MVP lokal dengan keterbatasan eksplisit; tim tidak boleh menyebut integrasi threat intelligence sudah selesai. Simulasi hanya untuk tes.
- Analisis jenis scam, crawling situs, integrasi WhatsApp, public feed, LLM sebagai penentu hasil, dan retraining otomatis berada di luar cakupan.
- Deploy Azure, pendaftaran publik, layanan email, dan MFA belum menjadi syarat menjalankan MVP development di lokal. PWA ringan mengikuti keputusan arsitektur sebagai pekerjaan setelah alur inti; tidak menghambat integrasi lokal.

## 3. Urutan utama dan pekerjaan yang dapat berjalan bersamaan

| Tahap | Fokus | Prasyarat | Penanggung jawab usulan |
|---|---|---|---|
| 0 | Selesai 2 Desember: keputusan, lingkungan, kontrak dan recovery CSRF | Bukti docs/STAGE_0.md; frontend produk/AI belum terintegrasi | Galang; Farand/Nabila memakai kontrak serah-terima |
| 1 | Kurasi dataset dan kunci evaluasi | Tahap 0 | Farand + Nabila; Galang membantu review kontrak |
| 2 | Hubungkan analisis teks/URL ke UI memakai aturan sementara | Tahap 0; tidak menunggu training | Galang |
| 3 | Latih model teks dan URL, evaluasi, siapkan artefak | Tahap 1; berjalan bersamaan tahap 2 dan 4 | Farand + Nabila |
| 4 | Hubungkan akun, sesi, dan riwayat | Tahap 2 menghasilkan hasil/token nyata | Galang |
| 5 | Hubungkan OCR, evaluasi, dan perbaiki ketahanan worker | Tahap 2 dan lingkungan OCR tahap 0 | Galang menangani UI/integrasi; Farand + Nabila mengevaluasi OCR |
| 6 | Gabungkan model dengan risk engine dan penjelasan | Tahap 3 lolos evaluasi; kontrak tahap 2 stabil | Farand + Nabila pada model; Galang pada API/UI |
| 7 | Hubungkan laporan, feedback, dan Admin | Tahap 4; finalisasi sinyal setelah tahap 6 | Galang; Farand + Nabila meninjau sinyal |
| 8 | Uji aplikasi lengkap, perbaikan, dan paket MVP lokal | Tahap 4–7 selesai | Seluruh tim |

```mermaid
flowchart TD
    A[0. Fondasi dan kontrak] --> B[1. Dataset dan evaluasi]
    A --> C[2. Analisis melalui UI]
    B --> D[3. Training model teks dan URL]
    C --> E[4. Akun dan riwayat]
    C --> F[5. OCR dari UI]
    C --> G[6. Integrasi AI dan risk engine]
    D --> G
    E --> H[7. Komunitas dan Admin]
    G --> H
    E --> I[8. Verifikasi MVP lokal]
    F --> I
    G --> I
    H --> I
```

Tahap 2 memberikan demo integrasi lebih awal. Tim baru menyebutnya MVP lokal dengan AI setelah model terlatih, OCR, akun, komunitas, dan pengujian tahap 8 selesai. Persiapan UI laporan/Admin dapat berjalan sebelum tahap 6, tetapi hasil moderasi harus diuji lagi terhadap risk engine final.

### Jalur persiapan sesi testing 30 November–6 Desember 2026

Sesi yang dimaksud berada pada minggu 30 November–6 Desember 2026 berdasarkan tanggal penyusunan; tanggal/jam pelaksanaan belum ditentukan. Gunakan H relatif terhadap hari pengujian, lalu isi tanggal sebenarnya ketika jadwal kelas tersedia. Jika waktu persiapan lebih pendek, gabungkan kegiatan tanpa mengubah urutan dependensinya.

Testing mulai pada setiap tahap, bukan menunggu tahap 8. Sesi minggu depan menilai versi yang benar-benar tersedia; kelulusan sesi tersebut tidak otomatis berarti seluruh MVP selesai.

| Waktu | Pekerjaan prioritas | Keluaran | PIC usulan |
|---|---|---|---|
| H-5 | Audit lingkungan tahap 0; tinjau profil penggunaan dan 36 kasus dalam TEST_PLAN; tentukan kandidat versi dan data uji | Lingkungan hidup, rencana uji, daftar gap serta risiko | Galang + seluruh tim |
| H-4 | Selesaikan tahap 2 teks/URL; siapkan kasus positif/negatif dan bukti API. Farand mulai/lanjutkan dataset dan baseline tahap 1/3 | Analisis dari UI memakai API; hasil aturan dan AI dibedakan | Galang; Farand pada AI |
| H-3 | Prioritaskan tahap 4 sesi/CSRF/riwayat dan tahap 5 upload–review OCR. Siapkan Admin, laporan dan feedback yang akan diuji | Alur lintas modul; bug penghambat tercatat | Galang + Farand |
| H-2 | Integrasikan model yang sudah memenuhi evaluasi tahap 6; sambungkan tahap 7 yang masuk sesi. Jalankan smoke test dan rehearsal | Daftar READY/BLOCKED per kasus; data, model dan perangkat tercatat | Seluruh tim |
| H-1 | Bekukan commit, environment, model dan hasil yang diharapkan; periksa database tes, screenshot/trace, reset fixture, serta kapasitas waktu | Paket pengujian yang dapat diulang dan keputusan mulai uji | Galang mengoordinasikan |
| H | Jalankan sesi 120 menit sesuai TEST_PLAN, catat hasil/bukti/bug dan pengukuran kualitas | Laporan aktual, daftar gagal/terhambat, prioritas perbaikan | Tiga penguji |
| H+1 dan sesudahnya | Perbaiki masalah, jalankan retest dan regresi terkait. Lanjutkan tahap MVP yang belum selesai | Bukti perbaikan; checklist MVP diperbarui | Pemilik modul terkait |

Selesaikan kebutuhan test case dan fixture sebelum eksekusi. Tunda pembandingan model tambahan, PWA dan deployment Azure jika waktu sempit. Jika model belum siap, jalankan kasus fungsi yang relevan pada baseline aturan dengan label jelas; catat evaluasi AI sebagai BLOCKED. Jika UI belum terhubung, tes API dapat berjalan sebagai bukti backend, sedangkan kasus browser tetap BLOCKED.

Untuk sesi minggu depan, jangan mengorbankan review OCR, hak akses, privasi atau pencatatan hasil demi angka kasus lulus. Tim mempertahankan cakupan 36 kasus rencana dan melaporkan bagian yang belum dapat dijalankan.

## 4. Rincian pekerjaan per tahap

### Tahap 0. Selaraskan fondasi dan kontrak

**Status: selesai untuk fondasi lokal pada 2 Desember 2026.** Keputusan telah disetujui pengguna. Bukti: 17 tes otomatis lulus (termasuk integrasi PostgreSQL), build frontend, preflight dependensi, smoke HTTP/proxy/sesi dan OCR nyata. Ini tidak mengubah 36 kasus worksheet menjadi PASS; integrasi panel UI dan model tetap tahap selanjutnya.

Keluaran: [setup lokal](docs/LOCAL_DEVELOPMENT.md), [kontrak API](docs/API_CONTRACT.md), [OpenAPI](docs/openapi.json), [kontrak AI](docs/MODEL_CONTRACT.md), serta [catatan verifikasi](docs/STAGE_0.md).

**Pekerjaan**

- Catat keputusan frontend React/Vite versus Next.js, lokasi aplikasi, dan status backend yang sudah diimplementasikan. Perbarui dokumen arsitektur/desain melalui perubahan yang ditinjau tim.
- Jalankan PostgreSQL development dan database tes terpisah, migrasi, Azurite, API, worker OCR, serta frontend. Gunakan proxy Vite `/api` ke FastAPI agar browser memakai satu origin.
- Sediakan contoh environment, versi dependensi yang dapat direproduksi, konfigurasi lokasi model/Tesseract, dan perintah pemeriksaan layanan. Rahasia lokal tidak masuk Git.
- Inventaris 20 operasi API dari OpenAPI. Cocokkan payload UI, status respons, pagination, token, dan error Problem Details.
- Recovery CSRF kini tersedia melalui GET /auth/csrf dan stabil per sesi; origin/login/registrasi dilindungi. Integrasi frontend memakai GET /auth/me lalu /auth/csrf setelah refresh.
- Tetapkan target evaluasi awal, bentuk metadata model, dan pembagian kerja tiga anggota sebelum training.
- Siapkan [rencana pengujian](TEST_PLAN.md) sejak tahap ini: profil operasional berbasis estimasi, kapasitas penguji, alokasi kasus, fixture, dan lokasi bukti. Tinjau target sebelum menjalankan pengukuran.

**Keluaran dan kriteria selesai**

- Panduan start/stop lokal, environment contoh, kontrak API, dan keputusan frontend tersedia.
- Frontend serta API dapat hidup pada port yang terdokumentasi; `/healthz` dan migrasi berhasil.
- Tim bisa memulai tahap 1 dan 2 tanpa menebak field atau cara menjalankan layanan.

### Tahap 1. Kurasi dataset dan bekukan evaluasi

**Pekerjaan AI**

- Inventaris kandidat dari PDF halaman 29: SMS Spam Indonesia/Yudi Wibisono, referensi eksperimen IndoBERT, serta URL-Phish. Verifikasi asal, izin pemakaian/distribusi, skema, duplikasi, dan kualitas label. Notebook eksperimen tidak otomatis menjadi sumber dataset baru.
- Buat pedoman label biner berbasis bukti permintaan/manipulasi. Tinjau ulang label spam dan promosi; jangan petakan seluruh spam menjadi penipuan. Simpan data ambigu untuk adjudikasi, bukan memaksakan label.
- Tambahkan pesan sah yang menyebut OTP/bank/hadiah, notifikasi kurir, promosi, pengumuman kampus, pesan singkat, singkatan, dan campuran bahasa. Redaksi data pribadi dengan tetap mempertahankan makna fitur.
- Minta dua anggota melabeli sebagian data secara independen. Catat kesepakatan, selesaikan perbedaan, dan simpan versi pedoman.
- Kelompokkan duplikat dan pesan dengan template sama. Untuk URL, kelompokkan domain terkait. Pisahkan train/validation/test berdasarkan kelompok; gunakan 70/15/15 sebagai rancangan awal bila distribusi kelompok dan kelas memungkinkan.
- Fit vocabulary, scaler, dan transformasi hanya pada train. Lakukan tuning pada validation. Test tetap terkunci sampai model dan threshold siap dievaluasi.
- Pastikan fitur dataset URL bisa direproduksi dari input pengguna tanpa fetch situs, WHOIS, atau metadata yang tidak tersedia saat inferensi. Kurasi ulang fitur jika dataset hanya menyediakan hasil ekstraksi yang tidak dapat direplikasi.
- Buat set OCR dengan teks acuan: screenshot dummy light/dark, ukuran font, resolusi, gambar panjang, URL, serta campuran bahasa. Tandai mana sintetis dan mana sampel berizin; pisahkan kelompok sumber dari data training model.

**Keluaran dan kriteria selesai**

- Manifest dataset mencatat sumber, izin, jumlah kelas/kelompok, redaksi, versi, hash, dan pembagian data. Data privat tetap di luar repo publik.
- Pedoman label dan daftar kasus ambigu tersedia; tidak ada template/domain kelompok yang sama bocor ke test.
- Tim menyetujui target evaluasi sebelum melihat skor test. Kekurangan data menjadi tugas kurasi, bukan alasan memakai data test untuk tuning.

### Tahap 2. Integrasi analisis teks dan URL dari browser

Pembaruan 2 Desember 2026 (`frontend-integration`): Integrasi POST/GET analisis, hasil backend lengkap, pemetaan risiko dari backend, serta buka ulang dengan token fragment tersedia. Penilai masih baseline aturan.

**Pekerjaan frontend/backend**

- Buat penghubung API bersama, tipe request/response, dan pemetaan error. Ganti timer/hasil `mockAnalyze` dengan `POST /analyses`.
- Petakan `low/medium/high` ke tampilan risiko dan salin pesan sesuai prinsip produk. Hindari label yang menjanjikan keamanan mutlak.
- Tampilkan bukti, rekomendasi, `checks`, keterbatasan, dan versi sumber skor. Pada tahap ini nyatakan bahwa backend memakai aturan.
- Kelola loading, input invalid, pembatalan/pergantian mode, respons terlambat, API mati, 429, dan hasil kedaluwarsa. Respons lama tidak boleh menimpa input yang lebih baru.
- Implementasikan pembukaan hasil sementara melalui ID dan token fragmen URL; kirim token dalam `X-Access-Token`. Jangan simpan token atau hasil sensitif pada local/session storage, analytics, atau cache service worker.
- Satukan normalisasi URL antara analisis dan komunitas, uji URL berulang, batas jumlah URL, registered domain, Unicode/punycode, port, dan parameter. UI harus mengungkap bila sebagian URL melewati batas pemeriksaan.

**Keluaran dan kriteria selesai**

- Browser menghasilkan hasil API nyata untuk teks/URL dan bisa membuka ulang hasil dengan token sah.
- Kasus analisis teks/URL yang siap dijalankan memiliki hasil aktual dan bukti; masalah yang ditemukan masuk backlog sebelum integrasi berikutnya.
- UI membedakan pemeriksaan tidak tersedia dari hasil reputasi negatif. Hasil simulasi tidak menjadi hasil default.
- Demo integrasi dasar siap sambil Farand menjalankan training.

### Tahap 3. Training model teks dan URL

**Pekerjaan AI**

- Tempatkan kode training/evaluasi terpisah dari API, usulan di `ml/`. Backend hanya memuat artefak inferensi melalui adapter; tidak menjalankan training saat menerima request.
- Latih pipeline TF-IDF word/character + Logistic Regression untuk teks; bandingkan terhadap kelas mayoritas dan aturan awal pada pembagian data yang sama.
- Latih Logistic Regression untuk fitur URL leksikal yang tersedia saat runtime. Bandingkan terhadap aturan URL, bukan sekadar accuracy keseluruhan.
- Gunakan seed dan environment yang tercatat. Simpan konfigurasi preprocessing, label, fitur, threshold, versi dataset, library, checksum artefak, dan skrip reproduksi.
- Periksa precision, recall, macro-F1, confusion matrix, PR-AUC, false positive/negative, serta kalibrasi bila keluaran akan disebut probabilitas. Tinjau contoh kesalahan, termasuk pesan OTP sah dan variasi yang belum muncul saat training.
- Pisahkan proses kalibrasi dari test. Jika membandingkan IndoBERT, pakai pembagian dan target evaluasi yang sama; pilih berdasarkan kualitas, latensi CPU, memori, dan beban pemeliharaan.
- Ukur cold start, inferensi setelah model termuat, dan penggunaan RAM pada mesin lokal yang dicatat. Artefak/model/tokenizer harus tersedia lokal saat demo, tanpa unduhan otomatis di tengah request.

**Keluaran dan kriteria selesai**

- Dua artefak baseline terlatih tersedia: teks dan URL, beserta laporan evaluasi dan model card.
- Model memenuhi gerbang evaluasi yang disepakati pada tahap 0/1. Jika gagal, kurasi dan evaluasi ulang dengan versi baru; jangan menyatakan AI selesai hanya karena file model berhasil dibuat.
- Pengembang backend dapat memuat artefak dan memperoleh prediksi yang konsisten dengan skrip evaluasi.

### Tahap 4. Akun, sesi, dan riwayat

Pembaruan 2 Desember 2026: registrasi/login, sesi/CSRF/logout dan daftar riwayat berasal dari `frontend-auth`. Branch `frontend-integration` menambahkan simpan eksplisit, kelanjutan simpan setelah login, detail snapshot tanpa menghitung ulang, serta hapus dengan konfirmasi. Bukti verifikasi dicatat di apps/frontend/README.md; tabel 36 kasus TEST_PLAN tidak otomatis menjadi PASS.

**Pekerjaan frontend/backend**

- Sambungkan register/login/logout, `/auth/me`, dan pengambilan CSRF. Setelah refresh, pulihkan identitas melalui cookie HttpOnly dan ambil CSRF kembali.
- Cocokkan formulir dengan kontrak email/password; jangan mengirim nama jika backend tidak mendukungnya. Tampilkan status development untuk registrasi yang belum memakai verifikasi email.
- Simpan hasil hanya setelah pengguna menekan tombol simpan. Pertahankan ID/token hasil sementara selama alur login agar pengguna dapat menyimpan hasil yang sama.
- Sambungkan daftar/detail/hapus riwayat, pagination, kondisi kosong, dan sesi habis. Snapshot riwayat tetap dapat dibuka setelah hasil anonim kedaluwarsa, selama retensi riwayat berlaku.
- Tinjau hubungan hasil anonim, pemilik riwayat, dan feedback. Jangan memberi akses hasil kepada akun hanya karena akun mengetahui ID. Hapus data terkait sesuai aturan pemilik dan retensi.

**Keluaran dan kriteria selesai**

- Pengguna dapat masuk, refresh, menyimpan hasil, memuat riwayat, dan menghapusnya tanpa kehilangan sesi/CSRF.
- Akun kedua dan pengunjung gagal mengakses riwayat akun pertama; logout benar-benar mencabut sesi di server.

### Tahap 5. OCR dari browser dan ketahanan worker

Pembaruan 2 Desember 2026 (`ocr-retention`): lease/fencing PostgreSQL, retry storage tiga percobaan, cleanup Blob tahan kegagalan, retensi metadata terpisah, dan Task Scheduler lokal 15 menit sudah diimplementasikan. Migrasi serta smoke PostgreSQL/Azurite/Tesseract dan pemicu scheduler diverifikasi; evaluasi dataset OCR, uji mati paksa/reboot/outage Azure dan tahap 8 tetap terpisah. Lihat panduan lokal untuk batas operasional.

Pembaruan 2 Desember 2026 (`frontend-integration`): UI upload eksplisit, polling terbatas 2 menit, lanjut cek status, review/koreksi dan analisis memakai ID/token job tersedia. Evaluasi akurasi OCR, ketahanan worker lanjutan dan pengukuran dataset tetap pekerjaan terpisah.

**Pekerjaan frontend/backend/AI**

- Ganti OCR contoh dengan multipart upload PNG/JPEG, respons `202`, polling status bertoken, dan teks worker yang dapat dikoreksi. Finalisasi hanya melalui `POST /analyses` dengan job sah serta teks yang sudah ditinjau.
- Bedakan antre, proses, selesai, gagal, dan kedaluwarsa. Hentikan polling saat panel ditutup atau job tidak lagi relevan. Sediakan input teks manual jika OCR gagal.
- Uji file rusak, tipe palsu, gambar besar, dimensi ekstrem, gambar tanpa teks, Tesseract hilang, serta storage/antrean mati.
- Periksa pemrosesan ulang pesan antrean, worker crash, batas retry, klaim job bersamaan, dan penggunaan satu job untuk satu analisis. Tambahkan penguncian/transaksi yang diperlukan agar dua request tidak memakai job yang sama.
- Pastikan kegagalan penghapusan Blob setelah OCR tidak membuat file tertinggal tanpa kesempatan retry; perbaiki alur job terminal dan cleanup bila diperlukan.
- Ukur CER/WER, URL extraction recall, failure rate, dan latensi pada set OCR tahap 1. Nilai kualitas sebelum dan setelah koreksi pengguna secara terpisah.

**Keluaran dan kriteria selesai**

- Screenshot nyata melewati browser → Blob/Queue → worker → review → analisis.
- Tim punya laporan OCR pada kumpulan sampel, bukan hanya satu gambar berhasil. File sementara dihapus sesuai retensi; kegagalan dapat dipulihkan atau diberi status terminal yang jelas.

### Tahap 6. Integrasi AI, agregasi risiko, dan penjelasan

Pembaruan 2 Desember 2026 (`hybrid-risk-score`): kebijakan hybrid-risk-v1 tersedia dan aktif lokal setelah satu evaluasi validation tetap (tanpa test ulang). AI terkuat 80%, aturan 20%, komunitas maksimum 15 yang tidak menciptakan high. Breakdown/snapshot/versioning/rollback tersedia; empat tes terarah dan satu smoke API lulus. Precision triage URL 53.63% dan 281 negatif high tetap batas penting. Pengujian produk independen, frontend dan deployment belum termasuk. Detail docs/ai/HYBRID_POLICY.md.

Pembaruan 2 Desember 2026 (`final-ai-integration`): kedua classifier final telah lulus gate test pada freeze yang disetujui (test dataset tidak diulang pada integrasi). Adapter final dan PSL siap lokal, metadata hasil/Admin/riwayat memakai versi serta split test, dan kegagalan AI relevan menghasilkan 503. Skor utama tetap aturan; kebijakan agregasi AI belum dibuat. Tujuh tes terarah, kompatibilitas sintetis dan satu smoke PostgreSQL/API lulus. Frontend dan deployment belum termasuk; data/binary tetap lokal.

Pembaruan 2 Desember 2026 (`ai-adapter`): adapter kandidat teks berhasil inferensi Windows, sinyal/versi/status tersimpan pada hasil dan riwayat, dan metadata Admin membaca registry runtime. Skor utama tetap baseline aturan. Jalur URL memerlukan snapshot PSL training yang cocok dan sementara berstatus unavailable. Empat tes terarah dan satu smoke PostgreSQL/API lulus; tidak membuka test dataset. Agregasi skor AI, finalisasi label/evaluasi test dan frontend AI belum selesai. Lihat docs/ai/ADAPTER.md.

**Pekerjaan backend/AI/frontend**

- Buat adapter inferensi teks dan URL. Muat model saat startup dan laporkan ketersediaannya; pisahkan pemeriksaan proses hidup dari kesiapan analisis bila dibutuhkan.
- Gabungkan model teks, aturan, model URL, reputasi yang tersedia, dan sinyal komunitas melalui satu risk engine yang memiliki versi kebijakan sendiri.
- Tentukan bobot/threshold dari validation set dan catat alasan perubahan. Skor 0–100 merupakan indeks risiko produk; jangan menyebutnya probabilitas penipuan tanpa evaluasi kalibrasi yang mendukung.
- Hindari hitungan berulang untuk URL/domain yang sama. Batasi kontribusi komunitas pada tingkat hasil keseluruhan sehingga laporan komunitas sendiri tidak dapat mengangkat hasil menjadi risiko tinggi.
- Jelaskan sumber bukti. Indikator aturan menjelaskan pola yang ditemukan; jangan mengklaim pola tersebut sebagai penjelasan internal model jika tidak dihitung dari model.
- Catat versi model teks/URL, dataset, preprocessing, serta risk policy pada snapshot hasil. `/admin/models` membaca metadata model yang benar-benar aktif dan metrik evaluasi, menggantikan respons baseline statis.
- Pertahankan field API yang sudah dipakai UI; tambahkan metadata dengan kontrak dan tes. Jika field `version` lama dipertahankan, definisikan sebagai versi risk policy dan tambahkan daftar versi model secara terpisah.
- Bila model wajib gagal, tampilkan kegagalan analisis yang dapat ditindaklanjuti. Mode aturan untuk development harus eksplisit; jangan menyimpan skor seolah inferensi AI berhasil.
- Saat provider reputasi tersedia, implementasikan lewat adapter backend dengan batas data keluar pada arsitektur. Status `not_checked`, `incomplete`, `no_match`, dan `matched` harus dapat dibedakan; provider gagal tidak boleh menjadi bukti aman.

**Keluaran dan kriteria selesai**

- Teks, URL, dan teks review OCR memakai penilai yang sama. Tim bisa menelusuri hasil ke versi model dan kebijakan yang dipakai.
- Model, aturan, dan hasil gabungan memiliki evaluasi terpisah pada test terkunci. UI menampilkan status AI sebenarnya.

### Tahap 7. Laporan, feedback, dan Admin

Pembaruan 2 Desember 2026 (`frontend-integration`): Form laporan anonim dengan consent/deduplikasi, feedback hasil aktif, dashboard/daftar/detail/keputusan moderasi dengan alasan/audit, feedback dan metadata penilai terintegrasi. Verifikasi sinyal pada risk engine AI final menunggu tahap 6.

**Pekerjaan frontend/backend**

- Hubungkan formulir laporan anonim dengan consent, redaksi alasan/target, token reporter, dan konfirmasi. Laporan tidak dikaitkan ke identitas akun pelapor.
- Uji deduplikasi dan kedaluwarsa token reporter selama jendela tujuh hari. Hilangnya token reporter saat browser ditutup tidak boleh membuat pengiriman berulang otomatis menambah pengaruh tanpa kontrol.
- Hubungkan feedback hasil dengan token sah atau hak pemilik, serta CSRF saat sesi dipakai. Jangan menjadikan feedback label training otomatis.
- Batasi UI Admin melalui identitas/peran dan tetap periksa hak di API. Sambungkan daftar/detail laporan, keputusan, alasan, audit, feedback, dan model aktif.
- Ganti angka dashboard contoh dengan metrik nyata. Tambahkan antarmuka baca metrik OCR untuk backlog/status job jika belum tersedia; tampilkan data tidak terukur secara jujur.
- Verifikasi sinyal URL maupun teks teredaksi sesuai fitur laporan. Saat ini pemanggilan sinyal dalam analisis berfokus pada URL; rencanakan pencocokan teks agar laporan teks yang diterima juga punya perilaku yang jelas.
- Uji laporan pending/ditolak/duplikat/kedaluwarsa tidak memengaruhi skor. Perubahan moderasi hanya memengaruhi analisis baru; snapshot hasil lama tetap.

**Keluaran dan kriteria selesai**

- Laporan dari UI masuk ke antrean Admin dan keputusan mengubah sinyal secara terkontrol.
- UI Admin, feedback, metrik, dan versi model berasal dari API. Audit dan deduplikasi konsisten dalam transaksi.

### Tahap 8. Verifikasi dan paket MVP lokal

**Pekerjaan seluruh tim**

- Konsolidasikan hasil uji bertahap dan sesi minggu depan dari TEST_PLAN. Lengkapi kasus BLOCKED setelah fitur siap; ulangi kasus yang terpengaruh perubahan versi.
- Jalankan ulang tes backend terhadap PostgreSQL disposable dan Azurite. Perbaiki pengaman tes agar pemeriksaan nama database memakai URL koneksi yang benar-benar dipakai engine, bukan hanya variabel penanda tes.
- Tambahkan tes browser untuk alur lintas modul dan hak akses. Jalankan typecheck/build frontend, tes kontrak API, serta smoke test semua layanan.
- Periksa redaksi input/bukti/log, token pada URL/header, cookie/CSRF, dan respons `no-store`. Regex saat ini belum menjamin seluruh PII terhapus; tambahkan kasus rekening, kartu, NIK, credential, dan konteks yang belum tertangani. Dokumentasikan batas redaksi yang tersisa.
- Periksa cleanup lewat proses terpisah dan jadwalkan untuk lokal. Uji hasil/token anonim dan OCR 24 jam, riwayat 30 hari, laporan serta feedback sesuai arsitektur. Terapkan jam uji terkontrol agar tes tidak menunggu hari nyata.
- Uji restart API/worker, database tidak tersedia, model hilang, queue mati, dan request yang dibatalkan. Pisahkan waktu antrean, inferensi, serta waktu pengguna mengoreksi OCR.
- Sediakan contoh data sintetis, artefak model terverifikasi, petunjuk memperoleh dataset/artefak yang tidak boleh dipublikasikan, seed Admin melalui jalur administratif, dan perintah start/stop/cleanup.
- Minta anggota selain pembuat setup menjalankan proyek dari checkout baru. Catat masalah yang ditemukan dan perbaiki panduan sebelum demo final.

**Keluaran dan kriteria selesai**

- Seluruh checklist pada bagian 8 lulus, laporan evaluasi tersedia, dan tim dapat mengulang demo tanpa menyunting database secara manual.
- Simpan bukti versi aplikasi/model, hasil tes, perangkat pengujian, serta batas provider. Setelah ini tim dapat memulai rencana deployment Azure.

## 5. Pemetaan API untuk integrasi

Seluruh route berikut memakai prefiks `/api/v1`. Katalog dasar memuat 20 operasi; GET /auth/csrf kini tersedia sebagai operasi ke-21 untuk recovery sesi.

| Kemampuan | Operasi dasar | Integrasi utama |
|---|---|---|
| Analisis | `POST /analyses`, `GET /analyses/{id}` | Input, hasil, detail, buka ulang hasil anonim |
| OCR | `POST /ocr-jobs`, `GET /ocr-jobs/{id}` | Upload, polling, review teks |
| Akun | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`, `GET /auth/csrf` | Panel akun, sesi, recovery CSRF dan menu sesuai peran |
| Riwayat | `POST /history`, `GET /history`, `GET /history/{id}`, `DELETE /history/{id}` | Simpan hasil, daftar/detail/hapus |
| Feedback | `POST /analyses/{id}/feedback` | Penilaian dan komentar pengguna |
| Laporan | `POST /reports` | Pelaporan anonim dan deduplikasi |
| Admin | `GET /admin/summary`, `GET /admin/reports`, `GET /admin/reports/{id}`, `POST /admin/reports/{id}/decisions`, `GET /admin/feedback`, `GET /admin/models` | Operasional, moderasi, evaluasi model |

Token sesi tetap pada cookie HttpOnly. Frontend menahan CSRF di memori dan mengambilnya kembali melalui sesi aktif setelah refresh. Token hasil/OCR dikirim lewat header sesuai kontrak; token hasil yang dibagikan memakai fragmen URL. Seluruh snapshot menyimpan data teredaksi, bukan screenshot atau pesan mentah.

## 6. Evaluasi dan gerbang kualitas

Angka dalam PDF halaman 82/94 adalah contoh target awal, bukan hasil yang sudah dicapai. Tabel ini mengusulkan cara menggunakannya. Tim membekukan target sebelum evaluasi test; perubahan target harus memiliki alasan dan versi, bukan menyesuaikannya diam-diam setelah melihat test.

| Bagian | Target awal untuk ditinjau | Bukti yang wajib disimpan |
|---|---|---|
| Model teks | Macro-F1 ≥ 0,80; recall kelas `risky` ≥ 0,85 sebagai adaptasi untuk label biner. Target recall high-risk pada PDF tidak identik dengan recall risky; catat perubahan definisinya. | Jumlah sampel per kelas, split/kelompok, precision/recall/F1, confusion matrix, PR-AUC, kesalahan, dan perbandingan baseline. |
| Model URL | Tetapkan target precision/recall/F1 setelah audit label, sebelum training final; bandingkan model terhadap aturan pada domain yang tidak bocor antarsplit. | Distribusi dataset, fitur runtime, metrik per kelas, FP/FN, serta domain-grouped evaluation. Tidak mengarang angka kelulusan yang belum disetujui. |
| OCR | Contoh CER ≤ 15% pada gambar jelas dan URL extraction recall ≥ 90%; laporkan juga gambar sulit. | Set screenshot, teks acuan, CER/WER, failure rate, latensi dan hasil koreksi pengguna. |
| Latensi lokal | Contoh p95 teks ≤ 2 detik, URL ≤ 3 detik, alur mesin OCR ≤ 10 detik; ukur ulang sesuai perangkat dan beban. | Spesifikasi CPU/RAM, jumlah sampel, concurrency, cold/warm start, p50/p95; waktu review manusia tidak dihitung sebagai latensi mesin. |
| Komunitas | Duplikat tidak menambah pengaruh; hanya laporan diterima dan belum kedaluwarsa menjadi sinyal; komunitas sendiri tidak menghasilkan risiko tinggi. | Tes transaksi, deduplikasi, moderasi, cap kontribusi, serta snapshot hasil lama. |
| Akses dan retensi | Tidak ada akses lintas pemilik; sesi/token kedaluwarsa ditolak; penghapusan mengikuti kebijakan. | Tes dengan dua akun/Admin/pengunjung, jam uji terkontrol, pemeriksaan database/Blob dan log. |

Jika target belum tercapai, tandai kandidat MVP belum lulus pada bagian terkait dan buat tugas perbaikan. Model yang hanya lulus pada template yang sudah dilihat saat training tidak memenuhi evaluasi ini. IndoBERT, model tambahan, atau optimasi inference dipilih untuk menjawab hasil evaluasi, bukan untuk menambah daftar teknologi.

## 7. Susunan pekerjaan untuk tiga anggota

Pembaruan penugasan sesuai keputusan pengguna 2 Desember 2026: Galang mengambil alih seluruh integrasi frontend Nabila; Nabila membantu Farand pada data dan AI.

| Anggota | Fokus utama | Titik serah terima |
|---|---|---|
| Galang | Fondasi lokal, backend/API, seluruh integrasi frontend, sesi/riwayat, OCR UI, komunitas/Admin, dokumentasi dan koordinasi | Kontrak untuk frontend/AI; backend yang bisa diuji bersama; review integrasi dan bukti tes. |
| Nabila | Membantu Farand dalam kurasi/anotasi data, training dan evaluasi model teks/URL serta pengukuran OCR | Dataset dan hasil evaluasi yang ditinjau bersama Farand; integrasi frontend diambil alih Galang. |
| Farand | Dataset/anotasi, training teks/URL, evaluasi, artefak inferensi, pengukuran OCR dan kesiapan runtime model | Artefak beserta manifest, laporan metrik, kontrak inferensi, dan hasil pengukuran pada CPU lokal. |

Urutan per kelompok pekerjaan:

1. **Mulai bersama:** tahap 0; pilih target evaluasi dan kontrak sebelum membagi kode.
2. **Dua jalur:** Farand mengerjakan tahap 1–3; Galang mengerjakan tahap 2 lalu tahap 4. Semua anggota membantu review label dan contoh pesan sah.
3. **Integrasi berikutnya:** tahap 5 dapat berjalan ketika data OCR siap; tahap 6 dimulai ketika artefak model lulus evaluasi. Persiapkan panel tahap 7 di sela integrasi.
4. **Tutup bersama:** selesaikan tahap 7, lalu tahap 8. Jangan memperkirakan tanggal final sebelum tim menilai jumlah data yang masih perlu dianotasi dan kapasitas mingguan.

Setiap tugas dipindah ke selesai setelah kode/dokumen, bukti pengujian, dan perubahan kontrak terkait ditinjau. Commit/PR dapat dibagi per kemampuan: fondasi, analisis UI, dataset/training, akun/riwayat, OCR, AI/risk engine, komunitas/Admin, lalu verifikasi lokal.

## 8. Checklist MVP lokal

- [ ] Tim menyetujui perubahan frontend dan dokumen status sesuai implementasi.
- [ ] Anggota lain menjalankan proyek dari checkout baru menggunakan panduan.
- [ ] Model teks dan URL terlatih, artefaknya terlacak, dan evaluasinya memenuhi target yang disetujui.
- [ ] Pesan normal, OTP sah, pesan manipulatif, variasi ejaan, dan domain yang belum dilihat tercakup dalam evaluasi.
- [ ] Browser memakai API nyata untuk teks, URL, hasil, dan buka ulang hasil anonim.
- [ ] Model wajib gagal menghasilkan kegagalan yang jelas; sumber skor tidak tersamar.
- [ ] Hasil menampilkan bukti, rekomendasi, keterbatasan dan versi; skor tidak diklaim sebagai jaminan.
- [ ] Screenshot melewati upload, queue, worker, polling, review/koreksi, dan analisis final.
- [ ] Register/login/refresh/logout serta CSRF berfungsi.
- [ ] Pengguna bisa menyimpan, membuka dan menghapus riwayat; akun lain ditolak.
- [ ] Laporan anonim, feedback, deduplikasi, moderasi dan audit bekerja melalui UI.
- [ ] Dashboard membaca data nyata dan menyatakan metrik yang belum diukur.
- [ ] Community signal dibatasi; pending/ditolak/duplikat/kedaluwarsa tidak memengaruhi risiko.
- [ ] Status reputasi URL mencerminkan konfigurasi provider; laporan demo menjelaskan bila layanan belum terhubung.
- [ ] Tes otomatis, browser, build, migrasi, restart dan skenario layanan gagal lulus.
- [ ] Cleanup terjadwal dan retensi data teruji; log tidak memuat pesan, screenshot, token atau rahasia.
- [ ] Dokumen setup, manifest model/dataset, hasil evaluasi, dan skenario demo tersedia.
- [ ] Profil operasional, alokasi 36 kasus, hasil aktual, bukti dan tiga pengukuran quality in use dalam TEST_PLAN telah diisi; kasus terhambat tidak diklaim lulus.

Skenario demo minimum: analisis pesan sah → analisis pesan berisiko dan URL → OCR dengan koreksi → masuk dan simpan hasil → buka/hapus riwayat → kirim laporan → Admin memoderasi → analisis baru menunjukkan sinyal komunitas → tunjukkan perilaku API/provider/model gagal.

## 9. Sesudah MVP lokal: transisi ke Azure kampus

Subscription kampus merupakan tujuan deployment, bukan dependensi untuk menjalankan roadmap lokal ini. Sesudah checklist selesai, tim memeriksa akses, kebijakan, layanan yang diizinkan, kuota CPU/RAM, region, dan biaya subscription sebelum membuat resource.

Pembaruan 2 Desember 2026 (`linux-deployment`): paket [deployment Linux](deploy/linux/README.md) menyiapkan Compose untuk VPS dengan proxy yang sudah ada atau HTTPS mandiri pada VM bersih, PostgreSQL privat, model final read-only, worker OCR, migrasi, cleanup berkala, backup/restore dan satu smoke staging. Registrasi demo production dapat dibuka melalui opt-in tanpa mengklaim verifikasi email. Pemeriksaan paket terbatas pada konfigurasi/sintaks dan kebijakan registrasi; build image, runtime Linux, koneksi Storage dan deploy VPS/Azure belum dilakukan. Berikutnya isi konfigurasi privat, konfirmasi izin Storage eksternal, build/start di VPS, lalu satu smoke sebelum memakai paket yang sama di VM Azure H-1 presentasi. Tidak mengevaluasi ulang dataset AI.

Pertahankan rancangan arsitektur: backend modular monolith, model sebagai komponen CERNO, PostgreSQL, Blob privat, Queue Storage, worker OCR terpisah sebagai proses, dan satu origin web/API. Pilihan layanan cloud tetap menunggu verifikasi subscription. Perbedaan hosting frontend React/Vite dari rencana Next.js perlu tercatat sebelum deployment.

Bekal dari tahap lokal adalah konfigurasi environment, artefak model, perintah migrasi/worker/cleanup, pemeriksaan kesiapan, dependency yang dapat direproduksi, dan laporan resource/latensi. Tahap Azure berikutnya mencakup container, rahasia/identitas layanan, routing TLS, backup, monitoring, limiter bersama, jadwal cleanup, serta verifikasi retensi storage. Sebelum pendaftaran publik, selesaikan verifikasi email, pemulihan akun dan kebutuhan keamanan Admin yang ditetapkan arsitektur.

## 10. Rujukan teknis pendukung

Pedoman kurasi, split, serta evaluasi juga mengikuti dokumentasi primer berikut; ini pendukung implementasi, bukan bukti capaian CERNO:

- [scikit-learn: common pitfalls dan data leakage](https://scikit-learn.org/stable/common_pitfalls.html).
- [scikit-learn: probability calibration](https://scikit-learn.org/stable/modules/calibration.html).
- [scikit-learn: model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html).

Tahap 0 kini memiliki implementasi dan bukti pengujian pada docs/STAGE_0.md. Resource Azure belum dibuat. Gunakan gerbang tiap tahap untuk memperbarui status berdasarkan bukti berikutnya; jangan menyamakan kelulusan fondasi dengan MVP lengkap.

Pembaruan 3 Desember 2026: paket azure-single-vm menggantikan rencana staging VPS, memakai storage lokal dan antrean PostgreSQL. Build/runtime Azure masih menunggu deployment; dataset AI tidak diuji ulang. Panduan deploy/linux/README.md.

Pembaruan 3 Desember 2026 (`azure-cicd`): workflow aplikasi terpisah dari GitHub Pages, build di VM melalui restricted SSH, rilis berdasarkan SHA main, backup dan rollback hanya saat migrasi/revisi DB tidak berubah. Aktivasi memerlukan instalasi handler administratif, key/secret khusus dan DEPLOY_ENABLED=true. Tujuh simulasi kontrol deploy dan pemeriksaan sintaks lulus; satu deployment Actions nyata belum dijalankan. Dataset/model tetap privat tanpa evaluasi ulang. Panduan deploy/linux/cicd/README.md.

Pembaruan 3 Desember 2026 (`model-publication-prep`): tujuh artefak beku cocok checksum, objek model diinspeksi tanpa membaca dataset atau memanggil fit/predict. Model teks memiliki 2 kecocokan angka panjang untuk review privat. Sumber/atribusi, hak distribusi tim dan metadata masih perlu review sehingga publikasi HOLD. Kode reproduksi dan builder ZIP berallowlist disiapkan, training/evaluasi tidak dijalankan. Empat tes sintetis lulus, paket binary aktual ditahan oleh gate, tidak ada Release atau perubahan Azure.
