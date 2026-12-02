# Rencana Pengujian Perangkat Lunak CERNO

Tanggal penyusunan: 28 November 2026. Versi rencana: 1.0. Status: DRAFT, belum dieksekusi pada sesi yang direncanakan.

Pembaruan 2 Desember 2026: tahap 0 selesai dan GET /auth/csrf tersedia. Bukti fondasi (17 tes otomatis, build dan smoke lokal/OCR) berada di [docs/STAGE_0.md](docs/STAGE_0.md). Ini bukan pelaksanaan 36 kasus worksheet; tabel hasil utama tetap NOT RUN sampai sesi terkait dijalankan.

Target sesi: minggu 30 November–6 Desember 2026; tanggal dan jam menunggu jadwal kelas. Lingkungan utama: lokal Windows, React/Vite, FastAPI, PostgreSQL, Azurite dan worker Tesseract. Tim dapat menjalankan model terlatih secara lokal ketika artefaknya siap.

Dokumen mengikuti urutan worksheet `W11_21_Smart Bill 3.pdf`: halaman 1 profil operasional, 2 estimasi/alokasi, 3–6 test case, 6–14 rencana eksekusi/pseudocode, dan 15–16 pengujian kualitas. Fitur dan tools Smart Bill merupakan contoh; CERNO memakai kontrak dan kebutuhan produknya sendiri.

Rujukan: [ROADMAP.md](ROADMAP.md), [ARCHITECTURE.md](ARCHITECTURE.md), [PRODUCT.md](PRODUCT.md), [panduan backend](apps/api/README.md), dan PDF `Konsep Senpro - Cerno.pdf`. Nomor halaman PDF menunjukkan nomor halaman fisik. Tidak ada hasil baru yang dinyatakan lulus dalam rencana ini; 8 tes backend pada riwayat pekerjaan adalah bukti pengujian sebelumnya.

## 1. Membuat profil pengujian perangkat lunak

### Problem dan konteks penggunaan

CERNO membantu pengguna menilai risiko pesan, URL, dan screenshot percakapan Indonesia sebelum bertindak. Pengujian memeriksa keberhasilan alur, ketepatan keluaran, hak akses, penjelasan keterbatasan, serta tindakan lanjutan yang dipahami pengguna. Risiko rendah tidak berarti jaminan aman; laporan komunitas tidak menjadi putusan penipuan.

Operational mode: penggunaan normal oleh pengunjung/pengguna berakun, serta administrasi oleh Admin. Skenario gangguan layanan dan input salah menjadi kondisi uji tambahan pada operasi terkait. Initiator mode membedakan pihak yang memulai operasi; OCR worker merupakan komponen pelaksana, bukan aktor manusia tambahan.

### Profil operasional dalam tabular representation

Occurrence rate di bawah adalah **estimasi per 100 operasi yang diprakarsai pengguna**, bukan data telemetry dan bukan request per detik. Upload, polling, dan analisis final dihitung sebagai satu operasi screenshot pada profil pengguna; pengujian API tetap memeriksa setiap langkahnya. Angka perlu ditinjau tim sebelum sesi dan diperbarui jika observasi penggunaan tersedia.

| Operation mode | Initiator mode | Operation list | Occurrence rate | Occurrence probability | Rate / probability |
|---|---|---|---:|---:|---|
| Normal | Pengunjung | Registrasi | 8 | 0,08 | 8 / 0,08 |
| Normal | Pengunjung/pengguna | Login dan kelola sesi | 12 | 0,12 | 12 / 0,12 |
| Normal | Pengunjung/pengguna | Analisis teks | 24 | 0,24 | 24 / 0,24 |
| Normal | Pengunjung/pengguna | Analisis URL | 16 | 0,16 | 16 / 0,16 |
| Normal | Pengunjung/pengguna | Analisis screenshot melalui OCR | 12 | 0,12 | 12 / 0,12 |
| Normal | Pengguna berakun | Simpan dan lihat riwayat | 8 | 0,08 | 8 / 0,08 |
| Normal | Pengguna berakun | Hapus riwayat | 4 | 0,04 | 4 / 0,04 |
| Normal | Pemegang akses hasil | Feedback analisis | 8 | 0,08 | 8 / 0,08 |
| Normal | Pengunjung/pengguna | Laporan anonim | 4 | 0,04 | 4 / 0,04 |
| Administrasi | Admin | Moderasi, ringkasan, feedback dan model | 4 | 0,04 | 4 / 0,04 |
| **Total** | | | **100** | **1,00** | |

Rumus: `p_i = rate_i / total_rate`. Probabilitas profil membantu alokasi kasus, tetapi kasus dengan dampak keamanan/privasi tinggi tetap mendapat porsi meskipun frekuensinya rendah.

## 2. Membuat estimasi dan alokasi test case

### Kapasitas pengujian

| Jumlah penguji | Working time per penguji | Total person-minute | Rerata per kasus utama | Anggaran eksekusi kasus utama |
|---|---:|---:|---:|---:|
| 3 orang | 120 menit | 360 | 6 menit | 216 person-minute = 36 kasus |

Asumsi: ketiga penguji dapat mengerjakan kasus berbeda bersamaan, memiliki akun/fixture terpisah, dan tidak merusak layanan yang sedang dipakai penguji lain. Training model, penulisan script, penyiapan dataset dan baseline evaluasi diselesaikan sebelum sesi; semuanya tidak diasumsikan selesai dalam 120 menit.

| Kegiatan sesi | Waktu dinding | Person-minute | Isi |
|---|---:|---:|---|
| Setup dan smoke test | 15 menit | 45 | Catat versi, cek layanan dan fixture |
| Eksekusi 36 kasus utama | 72 menit | 216 | Usulan 12 kasus per penguji; pembagian disesuaikan hasil rehearsal |
| Pengukuran/peninjauan kualitas | 23 menit | 69 | Pilot tugas pengguna, telaah laporan AI/OCR/performa yang disiapkan sebelumnya |
| Konsolidasi dan triase | 10 menit | 30 | Hasil, bukti, bug dan rencana retest |
| **Total** | **120 menit** | **360** | |

Cadangan untuk setup, kualitas dan triase sebesar 144 person-minute. Jika kasus membutuhkan waktu lebih lama, lanjutkan pada sesi tambahan; jangan mengubah kasus yang belum dieksekusi menjadi PASS. Pilot pengguna dalam sesi ini terbatas. Uji pengguna yang lebih luas dan beban/fault test panjang dijadwalkan terpisah.

### Test case estimation & allocation

Kolom proporsional memakai pembulatan terbesar dari `36 × p_i`; pada sisa yang sama, laporan memperoleh prioritas atas Admin. Alokasi akhir memindahkan sebagian kasus analisis ke OCR, riwayat, penghapusan, laporan dan Admin karena dampak kegagalan serta hak aksesnya. Perbedaan ini disengaja dan dicatat, bukan dianggap hasil pembulatan biasa.

| No. | Operations | Rate | Probability | Alokasi proporsional | Number of test cases final | ID |
|---|---|---:|---:|---:|---:|---|
| 1 | Registrasi | 8 | 0,08 | 3 | 3 | REG-01–03 |
| 2 | Login/sesi | 12 | 0,12 | 4 | 4 | AUTH-01–04 |
| 3 | Analisis teks | 24 | 0,24 | 9 | 6 | TXT-01–06 |
| 4 | Analisis URL | 16 | 0,16 | 6 | 4 | URL-01–04 |
| 5 | Screenshot/OCR | 12 | 0,12 | 4 | 5 | OCR-01–05 |
| 6 | Simpan/lihat riwayat | 8 | 0,08 | 3 | 4 | HIS-01–04 |
| 7 | Hapus riwayat | 4 | 0,04 | 1 | 2 | DEL-01–02 |
| 8 | Feedback | 8 | 0,08 | 3 | 2 | FB-01–02 |
| 9 | Laporan | 4 | 0,04 | 2 | 3 | REP-01–03 |
| 10 | Admin | 4 | 0,04 | 1 | 3 | ADM-01–03 |
| **Total** | | **100** | **1,00** | **36** | **36** | |

Usulan pembagian 12 kasus per penguji: Galang menguji AUTH-01–04, HIS-01–04, DEL-01–02, ADM-01–02; Nabila menguji REG-01–03, FB-01–02, REP-01–03, ADM-03, TXT-01–03; Farand menguji TXT-04–06, URL-01–04, OCR-01–05. Siapkan laporan pending/ditolak/duplikat terpisah untuk menghindari benturan. Penguji memberi tahu tim sebelum fault injection; hentikan pengujian paralel pada layanan yang sengaja dimatikan.

## 3. Membuat dan mendokumentasikan test case

### Prasyarat dan data uji

- Lingkungan `development`; seluruh data sintetis atau telah mendapat izin dan redaksi.
- Akun A dan B merupakan pengguna biasa; akun Admin dibuat melalui CLI administratif. Akun dan input memakai suffix run unik untuk menghindari email duplikat tak disengaja.
- `D-T1`: pesan sah berlabel acuan, misalnya larangan membagikan OTP; `D-T2`: pesan manipulatif berlabel acuan dengan permintaan OTP/transfer dan tekanan waktu. Tim meninjau label sebelum test, tidak menetapkannya dari prediksi model.
- `D-U1`: URL dummy `https://validasi.example/login`; `D-U2`: skema tidak didukung; `D-U3`: URL/domain berulang. Jangan membuka URL mencurigakan untuk membuat fixture.
- `D-I1`: screenshot jelas berbahasa Indonesia dengan teks acuan; `D-I2`: byte rusak dengan nama/MIME PNG; `D-I3`: file >5.000.000 byte. Batas aktual dicatat dari konfigurasi yang dibekukan.
- Hasil anonim, riwayat, dan job yang kedaluwarsa dibuat dengan fixture/jam uji terkendali; jangan mengubah jam OS atau menunggu 24 jam.
- Fitur AI terlatih belum tersedia pada repo saat rencana disusun. Kasus fungsi boleh memakai aturan berlabel, tetapi evaluasi AI tetap terpisah dan BLOCKED sampai model tersedia. Fitur browser yang masih simulasi tidak memenuhi prasyarat pengujian integrasi.

### Tabel test case utama

Semua route di bawah memakai prefiks `/api/v1`. B = browser manual atau Playwright; A = tes API otomatis dengan pytest/TestClient. `B+A` berarti dua lapisan bukti untuk kasus yang sama, bukan menambah jumlah kasus alokasi. Expected result adalah kontrak sasaran; hasil implementasi yang berbeda dicatat FAIL atau BLOCKED sesuai penyebabnya.

| ID / Operations | Test condition | Action | Input specification | Output specification / expected results | Notes |
|---|---|---|---|---|---|
| REG-01 Registrasi | Positive | Daftar akun baru | Email run unik, password valid ≥8 karakter | `201`; akun role user terbentuk; hash password tersimpan; UI mengonfirmasi; tidak memberi pilihan Admin | B+A; mode development |
| REG-02 Registrasi | Negative | Kirim email kosong dan password pendek | Email kosong, password `123` | `422`; UI menunjukkan kesalahan; akun tidak terbentuk | B+A; satu input invalid gabungan, bukan bukti setiap batas field |
| REG-03 Registrasi | Negative | Daftar dengan email yang sudah ada | Email REG-01 | `409`; error jelas; hanya satu akun tersimpan | B+A |
| AUTH-01 Login/sesi | Positive | Login dan baca identitas | Akun A valid | `200`; cookie sesi HttpOnly; `/auth/me` benar; CSRF tersedia; token sesi tidak disimpan di web storage | B+A |
| AUTH-02 Login/sesi | Negative | Login dengan password salah | Email A, password salah | `401`; tidak membuat sesi baru; pesan kredensial generik | B+A |
| AUTH-03 Login/sesi | Positive | Login, refresh, lakukan mutasi sah, lalu logout | Cookie sah, CSRF setelah refresh | Identitas pulih; mutasi sah berhasil; logout mencabut sesi; akses privat berikutnya `401` | B+A; API recovery tersedia, integrasi panel UI belum selesai |
| AUTH-04 Login/sesi | Negative | Matikan/blokir API lalu coba login | API tak terjangkau, formulir valid | UI berhenti loading dan menawarkan coba lagi; tidak menyatakan login berhasil | B; pulihkan API setelah kasus |
| TXT-01 Analisis teks | Positive | Analisis pesan sah | D-T1 dan label acuan | `201`; skor 0–100 dan level valid; pada kebijakan rilis pesan acuan sah tidak ditandai high; sumber penilaian dan batasnya jelas | B+A; jika aturan salah ini FAIL kualitas, bukan ubah label acuan |
| TXT-02 Analisis teks | Positive | Analisis pesan berisiko | D-T2 | `201`; indikator relevan, rekomendasi, versi dan status pemeriksaan muncul; label mengikuti oracle kebijakan/model yang dibekukan | B+A; satu sampel bukan metrik akurasi |
| TXT-03 Analisis teks | Negative | Kirim input kosong | `input_type:text`, text kosong | `422`; UI meminta input; tidak membuat hasil palsu | B+A |
| TXT-04 Akses hasil | Positive | Buka ulang hasil anonim | ID dan token sah melalui fragmen UI/header API | `200`; hasil dan versi sama; header no-store; token tidak pada path/query API | B+A |
| TXT-05 Akses hasil | Negative | Ambil hasil dengan ID dan token salah | Hasil aktif; X-Access-Token invalid | `403` pada kontrak saat ini; tidak membocorkan isi hasil | A |
| TXT-06 Akses hasil | Negative/boundary | Ambil hasil yang kedaluwarsa | Fixture TTL habis, token semula sah | `404`; UI menjelaskan hasil tidak tersedia; tidak memakai hasil cache | B+A; jam uji |
| URL-01 Analisis URL | Positive | Analisis URL HTTP(S) | D-U1 | `201`; hasil leksikal, host, status reputasi, rekomendasi tersedia; tidak ada request server ke situs tujuan | B+A; verifikasi outbound dengan spy/transport pada tes |
| URL-02 Analisis URL | Negative | Analisis skema tidak didukung | `javascript:...` atau `file:...` | `422`; tidak membuat koneksi ke tujuan | B+A |
| URL-03 Agregasi URL | Boundary/security | Bandingkan pesan berisi URL sama sekali dan berulang | D-U3, fixture community yang diterima | URL identik tidak menambah bobot berulang; kontribusi komunitas dibatasi untuk keseluruhan hasil dan tidak sendirian menghasilkan high | A; fungsi sasaran roadmap, boleh FAIL pada versi awal |
| URL-04 Reputasi | Negative/degraded | Jalankan tanpa provider atau injeksikan timeout adapter | Provider disabled; timeout jika adapter tersedia | Disabled → not_checked; timeout → incomplete; analisis lokal dapat lanjut; UI tidak menyebut URL aman | B+A; timeout BLOCKED bila adapter belum mendukung, jangan klaim tes live |
| OCR-01 Screenshot | Positive | Upload, polling, koreksi, analisis | D-I1; token job; teks koreksi berbeda dari hasil OCR | Upload `202`; status queued/processing/completed; review tersedia; final `201` memakai teks koreksi dan job sah | B+A + worker/Blob/Queue nyata |
| OCR-02 Screenshot | Negative | Upload PNG rusak | D-I2, MIME image/png | `422`; tidak membuat job aktif atau file tertinggal | B+A |
| OCR-03 Screenshot | Boundary | Upload melebihi batas | D-I3 = batas upload +1 byte | `413`; UI menyebut batas; tidak memproses OCR | B+A |
| OCR-04 Akses job | Negative | Poll job dengan token salah | Job aktif milik fixture lain | `404` sesuai kontrak OCR; extracted_text tidak terbuka | A |
| OCR-05 Antrean/storage | Negative | Putus adapter antrean saat upload | Gambar valid, enqueue gagal | `503`; UI memberi coba lagi/input manual; metadata/file tidak hilang dari mekanisme cleanup | B+A; gunakan fault injection, isolasi lingkungan |
| HIS-01 Riwayat | Positive | Login lalu simpan hasil dengan consent per hasil | ID/token hasil aktif, cookie A, CSRF | `201`; snapshot teredaksi, TTL 30 hari; screenshot/input mentah tidak masuk riwayat | B+A |
| HIS-02 Riwayat | Negative | Simpan tanpa CSRF | Cookie A dan token hasil sah, tanpa CSRF | `403`; tidak membuat riwayat baru | B+A |
| HIS-03 Riwayat | Positive | Muat daftar/detail setelah refresh dan hasil anonim habis | Snapshot riwayat masih aktif | Daftar/detail `200`; snapshot tetap sama dan terbaca dalam masa retensi | B+A; fixture terkontrol |
| HIS-04 Kepemilikan | Negative/security | Login B lalu buka detail riwayat A | ID riwayat A, cookie B | `404`; tidak ada isi riwayat A yang tampil | B+A |
| DEL-01 Hapus riwayat | Positive | Hapus sebagai pemilik lalu ambil ulang | Cookie A, CSRF, ID milik A | `204`; akses berikutnya `404`; data snapshot/feedback terkait mengikuti aturan penghapusan | B+A |
| DEL-02 Hapus riwayat | Negative/security | Hapus riwayat A sebagai B | Cookie/CSRF B yang valid | `404`; riwayat A tetap ada | A; bukan sekadar tes CSRF hilang |
| FB-01 Feedback | Positive | Kirim penilaian dan komentar | Token hasil sah, helpful, verdict valid; CSRF jika login | `201`; Admin dapat melihat versi teredaksi; feedback tidak otomatis menjadi label training | B+A |
| FB-02 Feedback | Negative/security | Kirim feedback dari sesi aktif tanpa CSRF | Cookie sah, token hasil sah, tanpa CSRF | `403`; tidak menyimpan feedback | A |
| REP-01 Laporan | Positive | Laporkan URL/teks teredaksi | Target/alasan valid, consent true | `202`; status penerimaan, token reporter; laporan pending; tidak muncul public feed dan belum memengaruhi hasil | B+A; jalankan satu tipe, tipe lainnya pada regresi tambahan |
| REP-02 Laporan | Negative/duplicate | Kirim target sama dengan token reporter sama | Target sama dalam jendela tujuh hari | Respons konfirmasi duplicate; jumlah laporan/pengaruh tidak bertambah | B+A |
| REP-03 Laporan | Negative | Kirim laporan tanpa consent | Target valid, consent false | `422`; tidak menyimpan laporan | B+A |
| ADM-01 Otorisasi Admin | Negative/security | Buka ringkasan sebagai pengunjung lalu user biasa | Tanpa sesi; lalu cookie A | Masing-masing `401` dan `403`; UI tidak membuka fungsi Admin; API tetap memeriksa peran | B+A |
| ADM-02 Moderasi | Positive | Terima/tolak/duplikat pada tiga fixture berbeda | Admin+CSRF, alasan valid, tiga laporan pending | Keputusan dan audit konsisten; hanya accepted aktif memengaruhi hasil baru; snapshot hasil lama tetap | B+A; tiga langkah satu alur moderasi, log tiap respons |
| ADM-03 Operasional | Positive | Buka ringkasan, daftar/detail laporan, feedback dan model | Admin sah, fixture tercatat | API `200`; UI memetakan data nyata, metrik tak terukur dinyatakan; versi/metrics model sesuai mode uji | B+A; pemeriksaan lintas endpoint, bukan satu assert status |

Jumlah alokasi utama: 36 kasus. Beberapa kasus memiliki langkah berurutan atau pasangan kondisi; catat bukti masing-masing langkah. Jika dipecah menjadi test function terpisah, jumlah fungsi otomatis tidak harus sama dengan jumlah kasus worksheet.

## 4. Rencana pelaksanaan dan spesifikasi lingkungan

### Mode uji dan tools

| Mode uji | Tools yang digunakan | Requirement dan spesifikasi test environment |
|---|---|---|
| Otomatis backend | pytest, FastAPI TestClient/httpx, SQLAlchemy | Python 3.13 sesuai proyek; PostgreSQL disposable; dependency dari manifest/lock yang dibekukan; app development |
| Otomatis browser | Playwright Test | Node sesuai dependency Vite/Playwright yang diverifikasi; browser terpasang; frontend localhost:5173 dengan proxy /api ke localhost:8000 |
| Manual browser | Browser dan DevTools, screenshot/rekaman yang disamarkan | Akun A/B/Admin, fixture, langkah tertulis, versi browser dan ukuran layar tercatat |
| Integrasi OCR | Tesseract ind+eng, Azurite Blob/Queue, worker Python | Service lokal, data bahasa tersedia, private container, file acuan dan job terpisah tiap penguji |
| Evaluasi AI/OCR | Script Python/scikit-learn dan pengukuran CER/WER | Artefak model dan test split terkunci, manifest sumber/versi, teks/gambar acuan; script evaluasi masih perlu disiapkan |
| Performa | Locust, pencatat latensi dan CPU/RAM | Skenario beban terkontrol; base URL lokal; limiter produksi tidak diubah; konfigurasi tes dicatat |

Tools browser, load test dan evaluasi di atas merupakan rencana tambahan; belum dinyatakan sudah terpasang atau memiliki script siap jalan. Tidak diperlukan Truffle, blockchain atau WebSocket untuk cakupan CERNO ini. Azure belum menjadi prasyarat sesi lokal.

### Rekam konfigurasi pada hari H

| Field | Nilai aktual saat eksekusi |
|---|---|
| Run ID / tanggal / penguji | Belum diisi |
| Commit aplikasi dan versi rencana | Belum diisi |
| Windows/CPU/RAM/browser/viewport | Belum diisi |
| Python/Node/dependency snapshot | Belum diisi |
| Frontend/API/DB/worker/Azurite | Belum diisi; catat alamat/port tanpa password |
| Mode skor | Belum diisi: rules atau trained-model |
| Model teks/URL/risk policy/checksum | Belum diisi |
| Versi dataset/split/fixture OCR | Belum diisi |
| Provider reputasi | Belum diisi: disabled, mock tes, atau live |
| Batas input, limiter, jumlah worker | Belum diisi |

Setup tahap 0 menyediakan cerno_dev dan cerno_test, dengan queue/container tes terpisah. Gunakan database disposable *_test untuk sesi/fault/otomasi; ketika penguji menjalankan kasus bersamaan, gunakan fixture dan instance yang tidak saling mengganggu. Script scripts/test_local.py memilih .env.testing sebelum impor app; tes integrasi memeriksa URL engine identik dan suffix *_test. Variabel CERNO_TEST_DATABASE_URL saja tidak cukup jika menjalankan runner eksternal. Pastikan API live yang diuji script requests juga memakai database disposable.

Limiter saat ini berbasis proses/IP: registrasi 5/jam, login 10/15 menit, analisis 30/jam, laporan 5/jam dan feedback 10/jam. Konfirmasi ulang pada versi beku. Siapkan akun/fixture sebelum sesi, hindari reset liar saat penguji lain aktif, dan gunakan override terisolasi hanya bila tes itu bukan tes limiter. Catat override. Uji 429 dilakukan tersendiri.

Mematikan internet tidak memutus komunikasi localhost. Untuk AUTH-04 atau layanan gagal, blokir request API melalui alat uji atau matikan proses API pada lingkungan khusus. Uji akses beberapa laptop lewat LAN merupakan skenario tambahan dengan konfigurasi host/proxy/firewall yang dicatat.

### Urutan eksekusi

1. Tetapkan run ID, verifikasi database disposable, commit/model, data acuan dan permission; lakukan smoke test layanan.
2. Jalankan tes API otomatis, simpan hasil asli termasuk skipped; hasil skipped bukan PASS.
3. Reset fixture per penguji tanpa menyentuh data penguji lain. Jalankan kasus browser sesuai ID dan simpan screenshot/trace bila gagal atau dibutuhkan sebagai bukti manual.
4. Jalankan OCR nyata dan evaluasi AI; pisahkan hasil mock dari hasil integrasi layanan sebenarnya.
5. Jalankan pengukuran kualitas dan fault/performa terisolasi; jangan menjadikan angka pada komputer yang sama sebagai kapasitas Azure.
6. Rekap PASS/FAIL/BLOCKED/NOT RUN, buat bug, perbaiki, lalu retest pada run ID baru dan regresi alur terkait.

### Kode snippet/snapshot: pseudocode otomasi

Pseudocode ini belum merupakan script yang bisa dieksekusi. Implementasikan runner dengan route/payload aktual, isolasi database, batas waktu, dan assert isi; `status != 500` saja tidak cukup membuktikan operasi benar.

```text
TEST OCR-01 (integrasi nyata)
  ARRANGE gambar D-I1, model/config beku, Blob/Queue/worker hidup
  ACT upload multipart field screenshot ke POST /api/v1/ocr-jobs
  ASSERT status 202, id, status_url dan access_token tersedia
  ACT poll GET status_url dengan X-Access-Token sampai completed/failed/expired
      interval 1 detik, batas tunggu uji 120 detik; simpan durasi aktual
  ASSERT completed, teks tidak kosong
  ACT pengguna mengganti teks menjadi reviewed_text yang diketahui
  ACT POST /api/v1/analyses dengan input_type screenshot,
      text reviewed_text, ocr_job_id, ocr_access_token
  ASSERT 201, bukti/input teredaksi berasal dari reviewed_text,
      metadata penilai benar; bukan teks contoh UI
  ASSERT Blob telah dihapus atau masuk retry cleanup yang terukur
  CLEANUP data run sesuai urutan dependensi

TEST HIS-04 / DEL-02 (kepemilikan)
  ARRANGE A menyimpan hasil, B login dan punya CSRF sah
  ACT B membaca dan menghapus history_id milik A
  ASSERT kedua operasi ditolak 404, riwayat A tetap ada
  ACT A membaca kembali riwayat
  ASSERT 200 dan snapshot tetap sama

TEST ADM-02 (moderasi)
  ARRANGE tiga laporan pending, hasil sebelum keputusan, Admin dan CSRF sah
  ACT putuskan accepted / rejected / duplicate pada fixture masing-masing
  ASSERT status, audit dan sinyal konsisten; rejected/duplicate tidak berkontribusi
  ACT analisis baru untuk target accepted
  ASSERT sinyal muncul dengan cap; hasil lama tidak berubah

TEST model risiko (batch evaluasi terpisah)
  ARRANGE test split terkunci, hash dataset dan model cocok manifest
  ACT jalankan prediksi tanpa fit/tuning pada test
  ASSERT output label valid, tidak ada sampel hilang
  COMPUTE confusion matrix, precision, recall, macro-F1 dan metrik disepakati
  RECORD hasil, kesalahan, cold/warm latency dan keterbatasan
```

Batas tunggu runner 120 detik hanya untuk menghentikan tes yang macet, bukan target performa OCR. Playwright menunggu kondisi halaman/response, bukan menganggap animasi selesai sebagai bukti API berhasil.

### Bukti manual dan laporan aktual

Simpan keluaran pada lokasi usulan `output/testing/<run-id>/` setelah eksekusi: identitas run, results.csv, laporan otomatis, screenshot/trace yang telah disamarkan, metrik, dan bug. Jangan menyimpan password, cookie, token akses atau pesan pribadi di laporan publik. Bukti jaringan disamarkan; token hanya boleh berada di memori runner dan data tes lokal yang terlindungi.

| Run ID | TC ID | Penguji | Hasil aktual | Status | Durasi | Bukti | Bug / alasan blocked |
|---|---|---|---|---|---|---|---|
| Belum diisi | REG-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | REG-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | REG-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | AUTH-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | AUTH-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | AUTH-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | AUTH-04 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | TXT-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | TXT-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | TXT-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | TXT-04 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | TXT-05 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | TXT-06 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | URL-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | URL-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | URL-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | URL-04 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | OCR-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | OCR-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | OCR-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | OCR-04 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | OCR-05 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | HIS-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | HIS-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | HIS-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | HIS-04 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | DEL-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | DEL-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | FB-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | FB-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | REP-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | REP-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | REP-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | ADM-01 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | ADM-02 | Belum diisi | Belum diuji | NOT RUN | — | — | — |
| Belum diisi | ADM-03 | Belum diisi | Belum diuji | NOT RUN | — | — | — |

Gunakan satu baris untuk setiap 36 ID saat eksekusi. PASS = sesuai expected; FAIL = dijalankan tetapi berbeda; BLOCKED = prasyarat/fitur/lingkungan menghalangi; NOT RUN = belum dijalankan. Sertakan blocker terkait, tanpa mengubah expected untuk membuat hasil lulus.

Rekap wajib: `planned=36`, `executed=PASS+FAIL`, `remaining=BLOCKED+NOT RUN`, `coverage=executed/36`, `pass_rate=PASS/executed`. Jika executed=0, pass_rate belum tersedia. Jangan menghilangkan BLOCKED dari denominator coverage. Bug memuat ID, versi, langkah reproduksi, expected/actual, bukti tersamarkan, dampak, pemilik perbaikan dan run retest.

## 5. Melakukan pengujian kualitas perangkat lunak

Pilih **quality in use** dengan tiga karakteristik: effectiveness, efficiency, satisfaction, sesuai worksheet dan ISO/IEC 25010:2011. Semua ukuran di bawah masih rencana. Target merupakan usulan untuk disepakati sebelum eksekusi; tidak menyatakan kepatuhan penuh terhadap standar. Hasil evaluasi algoritma dan latensi API mendukung penilaian, sedangkan pengukuran quality in use tetap memakai tugas dan pengguna.

### 5.1 Effectiveness: keberhasilan dan ketepatan tujuan pengguna

Tugas utama: T1 menganalisis pesan serta menyebut indikator dan tindakan berikutnya; T2 mengoreksi OCR lalu menganalisis; T3 login, simpan dan buka riwayat; T4 mengirim laporan dan memahami bahwa laporan menunggu moderasi. Gunakan sampel yang aman, instruksi sama dan akun terpisah. Catat keberhasilan tanpa bantuan, dengan bantuan, atau gagal; jangan membocorkan jawaban sebelum pengujian.

| Pengukuran | Metode / rumus | Target awal dan batas interpretasi |
|---|---|---|
| Task completion | Tugas berhasil tanpa bantuan / tugas dicoba ×100% | Usulan ≥80%; tampilkan pembilang/penyebut dan bantuan yang diberikan |
| Pemahaman hasil | Setelah T1, peserta menjawab bahwa hasil bukan jaminan, menyebut satu indikator dan satu tindakan yang relevan | Laporkan tiap pertanyaan; target usulan ≥80% peserta menjawab ketiganya; peserta baru diperlukan untuk hasil yang tidak bias |
| Model teks/URL | Test split terkunci; precision/recall/F1, confusion matrix, PR-AUC, FP/FN | Ikuti gerbang ROADMAP bagian 6; evaluasi risky tidak sama dengan high-risk kelas tiga; model belum siap → BLOCKED |
| OCR | 20 screenshot berteks acuan: 10 jelas, 10 bervariasi sulit; CER/WER, recall URL dan failure rate | Contoh konsep: CER≤15% pada kelompok jelas, recall URL≥90%; laporkan kelompok sulit juga, beserta jumlah URL acuan |

CER = `(substitusi + penghapusan + penyisipan karakter) / jumlah karakter acuan`; WER memakai kata. Gunakan aturan normalisasi konsisten yang dicatat. Jangan menghapus seluruh URL/angka hanya agar error rate tampak turun. Kumpulan 20 screenshot adalah pilot OCR, bukan pengganti test dataset model risiko yang representatif.

### 5.2 Efficiency: waktu dan sumber daya untuk mencapai tujuan

| Pengukuran | Prosedur | Target awal / pelaporan |
|---|---|---|
| Waktu menyelesaikan T1–T4 | Ukur dari mulai tugas hingga tujuan tercapai; catat bantuan, salah langkah, dan waktu review OCR | Rehearsal sebelum H membekukan baseline waktu dan batas penerimaan per tugas; bila belum ada baseline laporkan deskriptif tanpa klaim target lulus |
| Latensi mesin | Minimal 30 pengukuran per jalur teks, URL dan OCR, laporkan p50/p95, cold/warm dan jumlah sukses/gagal | Contoh konsep: p95 teks≤2s, URL≤3s, OCR≤10s; waktu manusia review tidak dihitung sebagai OCR mesin |
| Beban lokal | Usulan 1, 3, 5 concurrent users, ramp-up bertahap, 3 menit steady-state per level; catat think time dan request mix | Laporkan throughput, p50/p95, timeout/5xx dan 429 secara terpisah; batas kapasitas disimpulkan dari hasil, bukan diasumsikan |
| Resource | Catat CPU/RAM proses API, worker dan model bersamaan dengan beban | Catat spesifikasi mesin; jika generator dan server satu mesin hasil terikat kompetisi resource tersebut |

Pengukuran performa dijalankan sebelum sesi atau pada slot khusus, karena 23 menit kualitas sesi tidak cukup untuk seluruh eksperimen dan usability. Rate limiter akan memengaruhi load test. Untuk pengukuran kapasitas komponen, jalankan konfigurasi test terisolasi yang tercatat dengan limiter disesuaikan; ukur kebijakan limiter normal terpisah. Jangan menonaktifkannya diam-diam dan menyebut hasil sebagai konfigurasi rilis.

### 5.3 Satisfaction: kenyamanan, kegunaan dan kepercayaan

- Rencanakan 5 peserta mahasiswa di luar tiga pengembang untuk pilot formatif. Rekam kode P01–P05, konteks pengalaman, waktu, bantuan dan catatan; tidak perlu menyimpan identitas pribadi. Jumlah kecil tidak mewakili seluruh masyarakat Indonesia.
- Minta peserta mengerjakan T1–T4. Setelah selesai, gunakan kuesioner SUS 10 butir yang redaksinya ditetapkan sebelum pengujian; pertahankan arah positif/negatif dan skala 1–5. SUS mengukur perceived usability, bukan akurasi AI atau kepatuhan ISO.
- Skor SUS per peserta: jumlahkan `(respons−1)` pada butir ganjil dan `(5−respons)` pada butir genap, lalu kalikan 2,5. Skala hasil 0–100 bukan persentase tugas berhasil. Laporkan skor individual tersamarkan, rata-rata dan rentang.
- Tambahkan pertanyaan terpisah: apakah alasan mudah dipahami, apakah koreksi OCR terasa terkendali, apakah keterbatasan reputasi jelas, dan apakah pengguna menganggap skor menjamin keamanan. Jangan masukkan pertanyaan tambahan ke rumus SUS.
- Ambang kerja usulan SUS≥70 dan tidak ada peserta yang selesai dengan anggapan CERNO menjamin keamanan. Ini ambang internal untuk ditinjau, bukan standar kelulusan ISO. Catat komentar negatif dan perbaikan yang diusulkan.

Dalam sesi 120 menit, siapkan penjadwalan peserta/observer terpisah. Jika hanya tiga pengembang yang mencoba, laporkan sebagai rehearsal internal; pengukuran pengguna eksternal tetap NOT RUN/BLOCKED dan dijadwalkan ulang. Jangan mengisi angka kepuasan dari dugaan.

## 6. Pemeriksaan tambahan di luar alokasi 36 kasus

Daftar ini menjadi regresi/risk test tambahan, bukan diam-diam dihitung sebagai bagian dari 36 kasus utama. Jalankan sebelum penetapan MVP dan sesuaikan waktu di luar sesi jika perlu.

| ID | Risiko dan skenario | Bukti/expected |
|---|---|---|
| R-01 | Model wajib hilang/gagal dimuat; runtime inference gagal | Kegagalan jelas, tidak membuat skor seolah AI berhasil; readiness/mode konsisten |
| R-02 | Worker gagal/Tesseract hilang/gambar tanpa teks; worker crash dan restart | Status gagal atau retry terukur, input manual tersedia, tidak polling tanpa batas |
| R-03 | Dua worker/request memakai job yang sama; pesan antrean terkirim ulang | Satu analisis final per job dan pemrosesan idempotent |
| R-04 | Blob delete gagal setelah job selesai; cleanup dijalankan ulang | File tetap terlacak dan benar-benar terhapus setelah layanan pulih |
| R-05 | Batas 24 jam/30 hari dan retensi laporan, audit, feedback | Akses langsung ditolak saat expiry; cleanup menghapus fisik sesuai jadwal |
| R-06 | PII pada input/bukti/alasan/komentar dan output log | Nilai sensitif tersamarkan; tidak ada token/password/screenshot mentah di log |
| R-07 | Limiter normal | Request berlebih memperoleh 429; pencatatan IP/fingerprint mengikuti retensi |
| R-08 | API/database mati saat simpan; restart dan retry pengguna | Tidak ada klaim simpan berhasil, data parsial atau duplikasi diam-diam |
| R-09 | Keputusan moderasi tanpa CSRF atau request ganda | Mutasi tak sah ditolak; keputusan/audit tidak bertentangan |
| R-10 | Feedback anonim tanpa/salah token dan hasil expired | Ditolak tanpa penyimpanan; kasus sesi dan token anonim dibedakan |
| R-11 | Registrasi environment production | Pendaftaran ditolak sampai verifikasi email tersedia |
| R-12 | Laporan teks dan URL, pending/rejected/duplicate/expired | Pencocokan sinyal konsisten; status tidak aktif tidak memengaruhi hasil |
| R-13 | Banyak URL melebihi batas, domain Unicode, kredensial dan port | Validasi/normalisasi konsisten; URL yang tidak diperiksa dinyatakan; tidak fetch |
| R-14 | Mode berpindah/request lambat/refesh/panel ditutup | Respons lama tidak menimpa input baru; polling/request dihentikan dengan benar |
| R-15 | Alur feedback/riwayat dihapus dan perubahan model/komunitas | Penghapusan mengikuti kepemilikan; snapshot yang masih berlaku tidak berubah |
| R-16 | Fixture boundary input: email/password, teks/URL, MIME/dimensi gambar, pagination | Batas valid/invalid diuji terpisah menurut OpenAPI/config; bukan menerima 5xx sebagai validasi |

## 7. Persiapan, kriteria mulai/selesai, dan tindak lanjut

### Jadwal relatif minggu depan

| Waktu | Kegiatan | Hasil |
|---|---|---|
| H-5 | Tinjau rencana, profil/alokasi, tools, versi serta data uji | Tim mengetahui cakupan dan tugas |
| H-4–H-3 | Selesaikan integrasi UI/API inti, sesi/riwayat, OCR; kurasi/training berjalan paralel | Alur prioritas dapat diuji; daftar blocker |
| H-2 | Rehearsal kasus, siapkan laporan AI/OCR/performa, undang peserta, isolasi fault test | Estimasi waktu dan kesiapan terukur |
| H-1 | Bekukan kandidat uji, oracle, target, fixture dan environment; konfirmasi tanggal/jam | Paket uji siap dan keputusan scope |
| H | Jalankan sesi, simpan bukti/hasil dan triase | Laporan aktual |
| Setelah H | Perbaikan, retest dan regresi; lengkapi kasus/model/UI yang terhambat | Run baru dan status yang dapat ditelusuri |

### Kriteria mulai

- Base URL, commit, konfigurasi, akun dan database disposable terverifikasi; fixture tidak menyentuh data pengguna nyata.
- Kasus memiliki expected result dan pemilik; screenshot/trace serta pencatatan bug siap.
- Label mode aturan/model dan provider jelas. Fitur siap diberi READY untuk dijalankan; fitur belum terhubung diberi BLOCKED dengan dependensi roadmap.
- Tes API dapat dimulai sebelum UI selesai, tetapi buktinya tidak menggantikan keberhasilan kasus browser. Evaluasi AI menunggu artefak dan dataset yang sah.

### Kriteria selesai sesi worksheet

- Profil, perhitungan alokasi dan spesifikasi environment telah ditinjau; 36 kasus memiliki status aktual atau alasan belum dijalankan.
- Bukti manual/otomatis tersedia; tiga karakteristik kualitas memiliki pengukuran atau status terhambat yang dinyatakan, bukan angka rekaan.
- Bug dan prioritas perbaikan memiliki pemilik; kasus gagal/terhambat dijadwalkan untuk retest.
- Laporan membedakan pengujian rules versus model, mock versus layanan nyata, serta lokal versus cloud. Menyelesaikan laporan sesi tidak berarti aplikasi lulus seluruh syarat MVP.

### Kriteria lulus kandidat MVP lokal

- Kasus utama yang berlaku telah dijalankan dan PASS; blocker fungsi wajib teratasi.
- Tidak ada bug kritis seperti akses data lintas akun, kebocoran token/input, hasil palsu saat layanan gagal, atau consent diabaikan.
- Gerbang model/OCR yang disepakati dipenuhi; limit performa/quality in use ditinjau dari data; kasus tambahan berisiko tinggi telah diuji.
- Checklist [ROADMAP.md](ROADMAP.md) terpenuhi. Jika baru baseline aturan yang berfungsi, status tetap demo integrasi lokal; MVP dengan AI belum dinyatakan selesai.

## 8. Referensi alat dan metode

- Worksheet contoh: `W11_21_Smart Bill 3.pdf` halaman 1–16, lampiran pengguna.
- Konsep produk: `Konsep Senpro - Cerno.pdf`, khususnya arsitektur dan evaluasi, serta dokumen repo pada awal rencana.
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/).
- [Playwright: writing tests](https://playwright.dev/docs/writing-tests).
- [Locust: pengujian beban dan keluaran metrik](https://docs.locust.io/en/stable/what-is-locust.html).
- [ISO/IEC 25010:2011, quality models](https://www.iso.org/standard/35733.html/).
- [System Usability Scale, Brooke: naskah metode](https://digital.ahrq.gov/sites/default/files/docs/survey/systemusabilityscale%2528sus%2529_comp%255B1%255D.pdf). Verifikasi redaksi instrumen yang dipakai sebelum distribusi; cantumkan bahasa dan adaptasi pada lampiran kuesioner.
