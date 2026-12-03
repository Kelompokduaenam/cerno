---
layout: cerno
title: Dokumentasi · CERNO
cerno_page: documentation
permalink: /documentation.html
description: 'Dokumentasi teknis CERNO: fitur, arsitektur, kebijakan risiko, evaluasi, setup dan batas sistem.'
---

<section class="docs-hero" markdown="block">

<div class="shell" markdown="block">

CERNO / CATATAN PROYEK · 03 DESEMBER 2026
{: .eyebrow .amber}

# Di balik<br>*sebuah keputusan.*

Dokumentasi pengembangan, implementasi dan evaluasi proyek akhir. Snapshot berdasarkan repositori yang disertakan, bukan hasil pemeriksaan layanan live.

</div>

</section>

<div class="shell docs-layout" markdown="block">

{% include cerno-docs-nav.html %}

<div class="docs-content" markdown="block">

<section id="fitur" markdown="block">

<span>01</span> / FITUR & PENGGUNA
{: .section-marker}

## Alur pemeriksaan

CERNO adalah sistem pendukung keputusan bagi pengguna Indonesia, bukan penentu mutlak apakah pesan adalah penipuan.

1. **Masukkan bahan.** Pilih pesan teks, URL, atau gambar PNG/JPEG.
2. **Tinjau OCR.** Untuk screenshot, upload, tunggu ekstraksi, lalu koreksi/konfirmasi teks sebelum analisis.
3. **Periksa risiko.** API memproses sinyal yang relevan sesuai konfigurasi model dan kebijakan.
4. **Pahami hasil.** Baca skor, tingkat risiko, indikator, status layanan, keterbatasan, dan saran.
5. **Ambil tindakan.** Verifikasi kanal resmi. Pilih simpan riwayat atau kirim feedback apabila dibutuhkan.
{: .numbered-flow}

### Peran dan kemampuan

<dl class="definition-list" markdown="block">
<div markdown="block">
<dt markdown="span">Pengunjung</dt>
<dd markdown="span">Analisis, OCR, detail hasil, berbagi tautan hasil sementara, feedback, laporan komunitas anonim.</dd>
</div>
<div markdown="block">
<dt markdown="span">Pengguna berakun</dt>
<dd markdown="span">Simpan hasil secara eksplisit, baca snapshot riwayat, dan hapus riwayat pribadi.</dd>
</div>
<div markdown="block">
<dt markdown="span">Admin</dt>
<dd markdown="span">Ringkasan operasional, metadata model, laporan komunitas, keputusan moderasi, dan feedback. Tidak ada feed tuduhan publik.</dd>
</div>
</dl>

Dokumentasi awal menyebut peran moderator. Route admin aktual menggunakan otorisasi Admin; tidak diklaim sebagai role moderator terpisah pada snapshot ini.
{: .note}

</section>

<section id="arsitektur" markdown="block">

<span>02</span> / ARSITEKTUR & TEKNOLOGI
{: .section-marker}

## Komponen sistem

{% include cerno-architecture-diagram.html %}

### Teknologi dan alasan pemilihannya

<dl class="definition-list" markdown="block">
<div markdown="block">
<dt markdown="span">React, TypeScript, Vite</dt>
<dd markdown="span">Antarmuka berbasis komponen, kontrak tipe respons API, serta iterasi dan build frontend yang terpisah.</dd>
</div>
<div markdown="block">
<dt markdown="span">Python, FastAPI, Pydantic</dt>
<dd markdown="span">Validasi skema request/response, dokumentasi OpenAPI dan ekosistem yang sama dengan inferensi AI.</dd>
</div>
<div markdown="block">
<dt markdown="span">scikit-learn, NumPy, joblib</dt>
<dd markdown="span">Pipeline TF-IDF/fitur numerik dan Logistic Regression yang dapat dibekukan beserta metadata dan threshold.</dd>
</div>
<div markdown="block">
<dt markdown="span">Tesseract</dt>
<dd markdown="span">Ekstraksi teks Indonesia dan Inggris dari gambar; review manual sebelum penilaian menjaga kendali pengguna.</dd>
</div>
<div markdown="block">
<dt markdown="span">PostgreSQL, SQLAlchemy, Alembic</dt>
<dd markdown="span">Relasi, transaksi, snapshot riwayat, moderasi, serta perubahan skema yang tercatat.</dd>
</div>
<div markdown="block">
<dt markdown="span">Docker Compose, Caddy, Azure VM</dt>
<dd markdown="span">Paket deployment Linux dengan layanan terpisah, reverse proxy dan HTTPS; CI/CD melalui GitHub Actions.</dd>
</div>
</dl>

Alasan di atas adalah rangkuman pertimbangan teknis berdasarkan implementasi, bukan klaim benchmark komparatif.
{: .note}

### Metodologi pengembangan

Agile dengan kerangka Scrumban, seperti yang dicatat pada Modul 2. Pengembangan dilakukan bertahap: baseline aturan, API/database, OCR, frontend, finalisasi AI, kebijakan hybrid, deployment dan pengujian. [Lihat arsip perencanaan awal.](lab-archive.html)

</section>

<section id="skor" markdown="block">

<span>03</span> / KEBIJAKAN RISIKO
{: .section-marker}

## Indeks hybrid-risk-v1

Ketika `AI_MODE=final` dan `RISK_POLICY=hybrid-v1` aktif, skor produk menggabungkan indeks AI terkuat dengan bobot aturan dan kontribusi komunitas terbatas. Default konfigurasi sumber masih `rules-v1` dan AI `disabled`.

<div class="math-block" markdown="0"><span>SKOR DASAR</span><strong>B = round_half_up(0,8 × A + 20 × R)</strong><p>A adalah indeks AI 0–100 setelah pemetaan threshold; R adalah aturan ternormalisasi 0–1. Pilih sinyal relevan terkuat, bukan menjumlah semua sinyal.</p></div>

Komunitas: maksimum 15 poin, yaitu maksimum kontribusi host unik dari laporan diterima dan belum kedaluwarsa (3 poin per laporan, dibatasi 15). Jika B < 70, hasil dibatasi 69; jika B ≥ 70, dibatasi 100. Komunitas tidak dapat menaikkan tingkat risiko menjadi tinggi sendiri.

{% include cerno-risk-range.html %}

Skor adalah indeks kebijakan, bukan peluang penipuan. Bobot evidence aturan bukan penjelasan internal model atau poin langsung yang dijumlahkan ke skor akhir.
{: .note}

Threshold classifier teks 0,575 dan URL 0,675 berbeda dari batas tingkat risiko produk. Sinyal yang tidak tersedia tidak dianggap aman; mode final yang gagal menghasilkan respons layanan tidak tersedia (503), bukan hasil parsial. Model teks memeriksa maksimal 4.000 karakter pertama setelah normalisasi; kebijakan hybrid memeriksa maksimal lima URL kanonis unik pertama.

</section>

<section id="evaluasi" markdown="block">

<span>04</span> / EVALUASI
{: .section-marker}

## Dua evaluasi, dua konteks

### Classifier final-review-v1 — test

Model teks menggunakan TF-IDF word/character + Logistic Regression. Model URL menggunakan 17 fitur leksikal/struktur + StandardScaler + Logistic Regression. URL tujuan tidak di-fetch.

<div class="table-scroll" markdown="block">

Hasil historis model card, split test
{: .md-table-caption}

| Model | Sampel | Macro-F1 | Recall positif | Precision positif |
| --- | --- | --- | --- | --- |
| Teks | 152 | 97,75% | 96,30% | 96,30% |
| URL | 17.201 | 86,43% | 90,50% | 67,68% |

</div>

### Kebijakan hybrid — validation

Evaluasi triage menggunakan skor ≥ 30 untuk label positif biner dengan kontribusi komunitas diset nol.

<div class="table-scroll" markdown="block">

Perbandingan kebijakan dengan baseline aturan (validation)
{: .md-table-caption}

| Tugas | Sampel | Macro-F1 aturan → hybrid | Recall aturan → hybrid | Precision hybrid |
| --- | --- | --- | --- | --- |
| Teks | 152 | 80,66% → 97,75% | 51,85% → 96,30% | 96,30% |
| URL | 17.371 | 46,16% → 80,20% | 0% → 93,47% | 53,63% |

</div>

Non-regression validation tercapai untuk macro-F1 dan recall. Baseline URL tidak dapat mencapai ambang 30 tanpa komunitas; pembanding lemah. Hybrid belum diuji pada holdout independen; classifier test bukan test kebijakan hybrid. Terdapat 2.003 false positive dan 162 false negative pada triage URL validation. Data historis, ambiguitas label, bias sumber dan perubahan pola membatasi generalisasi.
{: .note}

Model binary final berstatus **HOLD** untuk publikasi. Metadata agregat dan kode reproduksi tersedia dalam repositori; data privat dan binary tidak disalin ke Pages. Reproduksi penuh membutuhkan input privat yang sesuai.

</section>

<section id="api" markdown="block">

<span>05</span> / API
{: .section-marker}

## Integrasi frontend–backend

Prefiks endpoint `/api/v1`. Gunakan origin aplikasi yang sama; pada development Vite meneruskan request ke FastAPI.

<div class="table-scroll" markdown="block">

| Method & path | Fungsi |
| --- | --- |
| `POST /analyses` | Analisis teks, URL, atau teks OCR terverifikasi |
| `GET /analyses/{id}` | Hasil sementara dengan otorisasi |
| `POST /ocr-jobs`<br>`GET /ocr-jobs/{id}` | Upload screenshot dan status ekstraksi |
| `POST /auth/login`<br>`GET /auth/me` | Sesi akun |
| `POST /history`<br>`GET /history`<br>`DELETE /history/{id}` | Simpan, baca dan hapus snapshot |
| `POST /reports`<br>`POST /analyses/{id}/feedback` | Laporan anonim dan feedback |
| `GET /admin/summary`<br>`GET /admin/models` | Ringkasan dan metadata Admin |

</div>

### Contoh bentuk request

```
POST /api/v1/analyses
Content-Type: application/json

{
  "input_type": "text",
  "text": "Pesan contoh yang ingin diperiksa"
}
```

Respons memuat skor, level, evidence, checks, rekomendasi, keterbatasan, versi, serta metadata AI/breakdown jika relevan. Hasil anonim menggunakan token akses; mutasi privat menggunakan cookie sesi dan CSRF. Lihat kontrak skema lengkap:

<div class="md-link-row" markdown="0"><a class="primary-button" href="openapi.json">Buka OpenAPI JSON ↗</a></div>

</section>

<section id="lokal" markdown="block">

<span>06</span> / SETUP LOKAL
{: .section-marker}

## Menjalankan proyek

Prasyarat: Python 3.13, Node.js yang kompatibel dengan Vite pada lockfile, PostgreSQL, Tesseract bahasa Indonesia/Inggris, dan Azurite untuk mode OCR Azure lokal. Jalankan dari root repo di Windows PowerShell.

### 1. Siapkan lingkungan

```
python -m venv apps/api/.venv
apps/api/.venv/Scripts/python.exe -m pip install -r apps/api/requirements-lock.txt
apps/api/.venv/Scripts/python.exe -m pip install --no-deps -e apps/api
Push-Location apps/frontend
npm ci
Pop-Location
npm install --global azurite@3.37.0
```

Pasang PostgreSQL dan Tesseract beserta data bahasa `ind` dan `eng`. Siapkan cluster development dan test sesuai panduan lokal:

```
apps/api/.venv/Scripts/python.exe scripts/setup_local.py
```

### 2. Jalankan layanan

Jalankan tiap perintah pada terminal terpisah, dari root repositori:

```
./scripts/dev.ps1 storage
./scripts/dev.ps1 api
./scripts/dev.ps1 worker
./scripts/dev.ps1 frontend
```

Frontend di `http://localhost:5173`; API di `http://localhost:8000` melalui proxy Vite. OpenAPI interaktif di `http://localhost:8000/docs`.

### 3. Model final & pengujian

Mode hybrid memerlukan artefak final dan dependency inferensi yang cocok, termasuk PSL untuk URL. Ikuti `docs/ai/ADAPTER.md` dan `docs/ai/HYBRID_POLICY.md` sebelum mengubah konfigurasi lokal. Jangan mengunduh atau menjalankan binary dari sumber yang tidak dipercaya. Jika belum memiliki artefak yang sah, gunakan baseline aturan dan nyatakan keterbatasannya.

```
apps/api/.venv/Scripts/python.exe scripts/test_local.py
cd apps/frontend
npm test
npm run build
```

Script pengujian backend dijalankan menggunakan Python environment yang telah disiapkan. Pemeriksaan produksi, dependency, worker, database, dan model dilakukan pada lingkungan masing-masing. Situs dokumentasi ini tidak menjalankan layanan tersebut.

</section>

<section id="demo" markdown="block">

<span>07</span> / DEMONSTRASI
{: .section-marker}

## Skenario presentasi

1. **Mulai dari teks.** Masukkan pesan fiktif yang mengandung permintaan kode rahasia atau tekanan waktu. Jelaskan bukti yang benar-benar dikembalikan backend.
2. **Lanjutkan dengan URL.** Gunakan contoh yang tidak mengandung data privat, misalnya domain cadangan `example.org`. Perhatikan status reputasi yang tidak diperiksa; jangan mengklik URL mencurigakan.
3. **Uji OCR.** Unggah screenshot pesan buatan sendiri tanpa informasi pribadi, tinjau teks, koreksi bila perlu, lalu periksa.
4. **Lihat alasan.** Tunjukkan keterbatasan, breakdown hybrid jika aktif, dan rekomendasi. Jika memakai akun demo, simpan hasil secara eksplisit.
{: .numbered-flow}

Skor demonstrasi live tidak dijanjikan. [Preview visual](index.html#demo) adalah contoh data yang sengaja dibuat untuk memperlihatkan antarmuka; tidak melakukan inferensi.

<div class="md-link-row" markdown="0"><a class="primary-button" href="https://cerno-kelompok26.japanwest.cloudapp.azure.com/" rel="noopener noreferrer" target="_blank">Buka deployment aplikasi ↗</a></div>

</section>

<section id="batas" markdown="block">

<span>08</span> / BATAS & PRIVASI
{: .section-marker}

## Apa yang tidak dijanjikan

- Risiko rendah bukan jaminan keamanan dan risiko tinggi bukan vonis hukum.
- Provider reputasi eksternal pada kode ini belum dikonfigurasi. Sistem tidak membuka alamat URL tujuan.
- OCR dapat salah membaca; pengguna perlu meninjau dan mengoreksi hasilnya.
- Hasil analisis/OCR sementara mengikuti retensi 24 jam; snapshot riwayat 30 hari, dengan persetujuan penyimpanan. Data yang ditampilkan menggunakan redaksi, bukan jaminan anonimisasi sempurna.
- Pages bersifat statis: tidak menerima unggahan, tidak mengumpulkan data pengguna, tidak menyimpan token/API secret, tidak menyertakan dataset atau binary model. Preferensi tema disimpan lokal pada browser.
{: .bullets}

</section>

<section id="sumber" markdown="block">

<span>09</span> / REFERENSI
{: .section-marker}

## Dokumen sumber

Dokumentasi ini merangkum file repositori versi yang diunggah. Untuk detail implementasi, lihat file berikut pada repositori kelompok. Catatan tahap awal tidak selalu menggambarkan status akhir.

<dl class="definition-list source-list" markdown="block">
<div markdown="block">
<dt markdown="span">`PRODUCT.md` · `DESIGN.md`</dt>
<dd markdown="span">Tujuan produk dan sistem desain.</dd>
</div>
<div markdown="block">
<dt markdown="span">`ARCHITECTURE.md` · `TEST_PLAN.md`</dt>
<dd markdown="span">Arsitektur dan rencana verifikasi.</dd>
</div>
<div markdown="block">
<dt markdown="span">`docs/LOCAL_DEVELOPMENT.md` · `docs/API_CONTRACT.md`</dt>
<dd markdown="span">Panduan lokal dan kontrak API; lihat juga [OpenAPI JSON](openapi.json).</dd>
</div>
<div markdown="block">
<dt markdown="span">`docs/ai/ADAPTER.md` · `docs/ai/HYBRID_POLICY.md`</dt>
<dd markdown="span">Runtime model, aktivasi dan kebijakan skor.</dd>
</div>
<div markdown="block">
<dt markdown="span">`models/releases/reviewed-v1/MODEL_CARD.md` · `PUBLICATION_STATUS.md`</dt>
<dd markdown="span">Evaluasi classifier final dan status publikasi.</dd>
</div>
<div markdown="block">
<dt markdown="span">`deploy/linux/README.md` · `deploy/linux/cicd/README.md`</dt>
<dd markdown="span">Deployment aplikasi dan CI/CD.</dd>
</div>
</dl>

<div class="hero-actions" markdown="block">

<div class="md-link-row" markdown="0"><a class="text-link" href="lab-archive.html">Arsip Modul 1 &amp; 2 ↗</a></div>

<div class="md-link-row" markdown="0"><a class="text-link repo-link" data-repo-link="" hidden="" href="https://github.com/">Buka repositori GitHub ↗</a></div>

</div>

</section>

</div>

</div>
