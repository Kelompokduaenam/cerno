---
layout: cerno
title: CERNO — Bedakan sebelum percaya
cerno_page: index
permalink: /
description: CERNO — proyek akhir Teknologi Informasi UGM. Sistem pendukung keputusan untuk menilai risiko pesan, tautan, dan tangkapan layar.
---

<section class="hero" markdown="block">

<div aria-hidden="true" class="hero-art" markdown="0"></div>

<div aria-hidden="true" class="hero-glow" markdown="0"></div>

<div class="shell hero-content" markdown="block">

<span class="signal-dot"></span> Senior Project TI · Kelompok 26
{: .eyebrow}

# Bedakan<br>sebelum<br>*percaya.*

Di antara sebuah pesan dan keputusan, selalu ada ruang untuk memeriksa. CERNO membantu Anda mengenali risiko komunikasi digital sebelum bertindak.
{: .hero-lead}

<div class="hero-actions" markdown="block">

<div class="md-link-row" markdown="0"><a class="primary-button" href="#demo">Jelajahi demonstrasi <span aria-hidden="true">↓</span></a></div>

<div class="md-link-row" markdown="0"><a class="text-link" href="documentation.html">Baca dokumentasi <span aria-hidden="true">↗</span></a></div>

</div>

Teknologi Informasi · DTETI · Fakultas Teknik UGM
{: .hero-note}

</div>

<div aria-hidden="true" class="hero-index" markdown="0">01 — PENGENALAN PROYEK</div>

</section>

<section class="shell editorial" id="tentang" markdown="block">

<div class="section-marker" markdown="0"><span>01</span> / LATAR BELAKANG</div>

<div class="two-col" markdown="block">

<div markdown="block">

## Pesan yang meyakinkan<br>belum tentu *tepercaya.*

Permintaan mendesak, tautan yang menyerupai kanal resmi, atau permintaan kode rahasia dapat menyulitkan seseorang mengambil keputusan.
{: .lead}

CERNO dirancang untuk pengguna Indonesia yang ingin memeriksa pesan, URL, dan tangkapan layar percakapan sebelum mengeklik tautan, memberikan informasi sensitif, atau bertransaksi.

</div>

<aside class="quote-visual" markdown="0"><span class="eyebrow amber">CONTOH PESAN FIKTIF</span><blockquote>“Akun Anda akan diblokir. Segera kirim kode OTP untuk verifikasi.”</blockquote><div class="annotation"><span>01</span> Tekanan waktu</div><div class="annotation"><span>02</span> Permintaan kredensial</div><small>Contoh ilustratif; bukan kutipan pesan pengguna.</small></aside>

</div>

</section>

<section class="solution band" markdown="block">

<div class="shell" markdown="block">

<div class="section-marker" markdown="0"><span>02</span> / SOLUSI</div>

<div class="split-title" markdown="block">

## Bukan sekadar skor.<br>*Alasan sebelum keputusan.*

Alur pemeriksaan sederhana, dengan rincian yang dapat ditelusuri. Pengguna tidak perlu masuk untuk menganalisis bahan.

</div>

<div class="feature-flow" markdown="block">

<article markdown="0"><span class="feature-index">01 / Aa</span><h3>Pesan teks</h3><p>Kenali indikator aturan dan sinyal model teks bahasa Indonesia.</p></article>

<article markdown="0"><span class="feature-index">02 / ://</span><h3>Tautan</h3><p>Periksa struktur URL dan sinyal komunitas tanpa mengunjungi alamat tujuan.</p></article>

<article markdown="0"><span class="feature-index">03 / OCR</span><h3>Tangkapan layar</h3><p>Ekstrak teks, tinjau atau koreksi hasil OCR, lalu jalankan analisis.</p></article>

</div>

<div class="solution-foot" markdown="0"><strong>Hasil yang dapat dijelaskan.</strong><p>Tingkat risiko, indeks 0–100, bukti, status pemeriksaan, keterbatasan, dan rekomendasi tindakan.</p><a class="text-link" href="documentation.html#fitur">Fitur lengkap ↗</a></div>

</div>

</section>

<section class="shell demo-section" id="demo" markdown="block">

<div class="section-marker" markdown="0"><span>03</span> / DEMONSTRASI VISUAL</div>

<div class="split-title" markdown="block">

## Satu guardian.<br>*Tiga kondisi.*

Coba simulasi tampilan hasil CERNO. Setiap kondisi menggunakan artwork wayang dan orb asli; warna selalu disertai label risiko.

</div>

{% include cerno-demo-toolbar.html %}

{% include cerno-demo-scene.html %}

{% include cerno-demo-disclaimer.html %}

{% include cerno-demo-noscript.html %}

<div class="live-link" markdown="block">

<div markdown="0"><strong>Ingin memeriksa bahan sebenarnya?</strong><p>Gunakan deployment aplikasi CERNO, bukan simulasi GitHub Pages ini.</p></div>

<div class="md-link-row" markdown="0"><a class="primary-button" href="https://cerno-kelompok26.japanwest.cloudapp.azure.com/" rel="noopener noreferrer" target="_blank">Buka aplikasi CERNO ↗</a></div>

</div>

</section>

<section class="band architecture" markdown="block">

<div class="shell" markdown="block">

<div class="section-marker" markdown="0"><span>04</span> / TEKNOLOGI</div>

<div class="split-title" markdown="block">

## Dirancang untuk<br>*dapat ditelusuri.*

Frontend dan API terpisah secara modular. Model, aturan, OCR, dan basis data bekerja dalam satu alur pemeriksaan.

</div>

{% include cerno-architecture-flow.html %}

{% include cerno-score-formula.html %}

Hybrid-risk-v1 berlaku ketika model final dan konfigurasi hybrid aktif. Poin komunitas tidak dapat menciptakan risiko tinggi sendiri. Skor bukan probabilitas penipuan.
{: .fine}

<div class="md-link-row" markdown="0"><a class="text-link" href="documentation.html#arsitektur">Baca arsitektur &amp; alasan pemilihan teknologi ↗</a></div>

</div>

</section>

<section class="shell evaluation" id="evaluasi" markdown="block">

<div class="section-marker" markdown="0"><span>05</span> / EVALUASI</div>

<div class="split-title" markdown="block">

## Model yang diuji.<br>*Batas yang diakui.*

Hasil historis classifier final-review-v1 pada split test, sebagaimana tercatat dalam model card. Bukan akurasi keseluruhan aplikasi.

</div>

{% include cerno-model-metrics.html %}

<div class="evidence-note" markdown="0"><strong>Evaluasi berbeda, klaim berbeda.</strong><p>Evaluasi kebijakan hybrid menggunakan split validation, bukan test independen. Reputasi URL eksternal belum dikonfigurasi dalam implementasi yang disertakan. Binary model masih berstatus HOLD untuk publikasi.</p><a class="text-link" href="documentation.html#evaluasi">Lihat metrik dan keterbatasan ↗</a></div>

</section>

<section class="team band" markdown="block">

<div class="shell" markdown="block">

<div class="section-marker" markdown="0"><span>06</span> / TIM PENGEMBANG</div>

## Dikembangkan oleh<br>*Kelompok 26.*

<div class="team-list" markdown="block">

<div markdown="0"><span>Ketua</span><strong>Nabila Putri Barokah</strong></div>

<div markdown="0"><span>Anggota</span><strong>Galang Swastika Ramadhan</strong></div>

<div markdown="0"><span>Anggota</span><strong>Farand Hafiz</strong></div>

</div>

Program Studi Teknologi Informasi · Departemen Teknik Elektro dan Teknologi Informasi · Fakultas Teknik · Universitas Gadjah Mada

<div class="team-links" markdown="block">

<div class="md-link-row" markdown="0"><a class="text-link" href="documentation.html">Dokumentasi proyek ↗</a></div>

<div class="md-link-row" markdown="0"><a class="text-link" href="lab-archive.html">Arsip praktikum ↗</a></div>

</div>

</div>

</section>
