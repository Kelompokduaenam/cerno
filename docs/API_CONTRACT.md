# Kontrak integrasi API CERNO

Keputusan 2 Desember 2026. Acuan payload aktual: [openapi.json](openapi.json), diekspor dari kode dengan `python -m app.export_openapi`. Cakupan: 20 operasi dasar dan 1 operasi pemulihan CSRF. Arsitektur tetap mengatur kemampuan produk; OpenAPI dan panduan ini mengatur perilaku implementasi lokal.

## Alamat dan sesi browser

Frontend menggunakan `VITE_API_BASE=/api/v1` pada `http://localhost:5173`; proxy Vite meneruskan request ke FastAPI port 8000. Panggil API dengan path relatif. Gunakan `credentials: 'same-origin'` untuk browser pada origin tersebut; cookie sesi tidak dibaca JavaScript.

1. `POST /auth/register` menerima email/password, memberi `201` dengan id/email/role user. Pendaftaran langsung hanya untuk development; production ditutup.
2. `POST /auth/login` memberi cookie sesi dan JSON `{user, csrf_token, expires_at}`.
3. Saat halaman dimuat ulang, panggil `GET /auth/me`, lalu `GET /auth/csrf` jika sesi aktif. Pengambilan CSRF memberi `{csrf_token}` dan `no-store`; tanpa sesi sah respons `401`.
4. Simpan CSRF di memori dan kirim `X-CSRF-Token` untuk logout, mutasi riwayat, moderasi, dan feedback ketika login. Token stabil selama sesi; tab lain tidak menjadi invalid akibat refresh. Login baru memberi sesi/token baru.
5. Jangan menyimpan cookie/token sesi, CSRF, hasil atau input sensitif ke localStorage/sessionStorage atau cache PWA. Setelah logout, bersihkan state akun/CSRF di memori.

Token CSRF memakai HMAC dengan konteks berbeda dari token sesi; hanya hash token yang disimpan server. Sesi lama dengan CSRF acak sebelum tahap 0 di-upgrade sekali saat recovery, sehingga token lama sesi tersebut perlu diganti dengan token hasil recovery. Tidak ada migrasi skema untuk perubahan ini.

Origin/Referer yang tersedia harus sesuai origin konfigurasi; `Sec-Fetch-Site: cross-site` ditolak untuk mutasi dan recovery CSRF. CLI tanpa header browser boleh mengakses API, tetapi otorisasi dan CSRF mutasi privat tetap berlaku. Jangan menganggap CORS sebagai pengganti pemeriksaan CSRF.

## Operasi

Seluruh route tabel memakai prefiks `/api/v1`. ID pada path adalah string UUID yang diterbitkan backend; jangan merakit ID sendiri dari UI.

| Method / path | Input pokok | Hasil utama | Akses |
|---|---|---|---|
| POST /analyses | input_type, text atau url; field OCR jika screenshot | 201, id/access_token/expiry dan hasil | Publik |
| GET /analyses/{analysis_id} | X-Access-Token atau pemilik yang sah | 200, hasil tanpa mengulang token | Akses hasil |
| POST /ocr-jobs | multipart field screenshot | 202, id/access_token/status_url; header Location | Publik |
| GET /ocr-jobs/{job_id} | X-Access-Token | 200, status/text/error/expiry | Token job |
| POST /auth/register | email/password | 201, user | Publik development |
| POST /auth/login | email/password | 200, cookie/user/CSRF/expiry | Publik |
| POST /auth/logout | cookie + X-CSRF-Token | 200, ok | Sesi |
| GET /auth/me | cookie | 200, user | Sesi |
| GET /auth/csrf | cookie | 200, csrf_token | Sesi; tambahan tahap 0 |
| POST /history | analysis_id/access_token + cookie/CSRF | 201, id/expiry/snapshot | User/Admin |
| GET /history | limit/offset + cookie | 200, items/limit/offset | Pemilik |
| GET /history/{item_id} | cookie | 200, snapshot | Pemilik |
| DELETE /history/{item_id} | cookie/CSRF | 204 tanpa JSON | Pemilik |
| POST /analyses/{analysis_id}/feedback | helpful/verdict/comment opsional + akses hasil | 201, id/status/expiry | Token hasil atau hak sah; CSRF jika login |
| POST /reports | target_type/target/reason/consent; X-Reporter-Token opsional | 202, receipt/reporter_token/duplicate | Publik anonim |
| GET /admin/summary | cookie Admin | 200, ringkasan | Admin |
| GET /admin/reports | status/target_type/limit/offset | 200, items/total | Admin |
| GET /admin/reports/{report_id} | cookie Admin | 200, detail/decisions | Admin |
| POST /admin/reports/{report_id}/decisions | decision/reason + cookie/CSRF | 200, laporan terbaru | Admin |
| GET /admin/feedback | verdict/limit/offset | 200, items/total | Admin |
| GET /admin/models | cookie Admin | 200, items | Admin |

`GET /healthz` tanpa prefiks memeriksa API/database, menghasilkan 200 atau 503 dan tidak memuat data pengguna. OpenAPI interaktif berada pada `/docs`.

## Bentuk analisis dan batas input

```json
{"input_type":"text","text":"Pesan yang ingin diperiksa"}
```

```json
{"input_type":"url","url":"https://example.org"}
```

```json
{"input_type":"screenshot","text":"Teks yang sudah ditinjau","ocr_job_id":"ID_JOB","ocr_access_token":"TOKEN_JOB"}
```

Teks maksimum 10.000 karakter, URL maksimum 2.048 karakter. Untuk screenshot, tunggu job completed dan minta review/koreksi sebelum request analisis. Satu job hanya untuk satu hasil. Field OCR tidak menggantikan text yang harus disetujui pengguna.

Respons analisis memuat `risk_score` 0–100, `risk_level` low/medium/high, evidence (code/title/description/weight), checks, url_results, limitations, recommendations dan version; juga metadata ID, waktu, jenis dan input teredaksi. POST menambahkan access_token, GET tidak mengulangnya. UI harus memetakan label API ke teks risiko Indonesia, tanpa menjanjikan keamanan mutlak.

Implementasi saat ini menggunakan aturan `baseline-rules-v1`. Reputasi belum dikonfigurasi, sehingga `not_checked`; teks tanpa URL memakai `not_applicable` untuk pemeriksaan URL. `incomplete` tersedia pada adapter ketika provider gagal, tetapi metadata UI menyeluruh untuk provider live masih pekerjaan berikutnya. Jangan menganggap status tidak diperiksa sebagai aman.

Adapter inferensi dan metadata model terlatih mengikuti [MODEL_CONTRACT.md](MODEL_CONTRACT.md). Kontrak tersebut merupakan target tahap AI, belum field yang tersedia pada respons saat ini.

## Upload, hasil sementara dan riwayat

- OCR menerima PNG/JPEG, maksimum 5.000.000 byte, dimensi 64–10.000 piksel per sisi dan maksimum 30 juta piksel. Gambar dibaca dan dienkode ulang untuk validasi/metadata.
- Status job: queued, processing, completed, failed; job expired memberi 404. Teks hanya dikembalikan saat completed. OCR engine dapat menghasilkan hingga 20.000 karakter, tetapi request analisis masih maksimum 10.000; UI harus meminta pengguna memendekkan atau membagi teks sebelum mengirim, tidak memotong diam-diam.
- Token hasil dan OCR terpisah dari cookie login. Hasil/token anonim berlaku 24 jam; screenshot dan teks OCR mengikuti 24 jam sejak upload. Token dikirim lewat `X-Access-Token`, bukan query API. Tautan hasil dapat menaruh token dalam fragmen URL.
- Seluruh hasil awal tetap sementara, termasuk ketika pemanggil login. Menyimpan ke history membutuhkan tindakan pengguna dan token hasil yang sah. Riwayat menyimpan snapshot teredaksi 30 hari sejak disimpan, bukan memperpanjang TTL hasil anonim.
- Kepemilikan snapshot history diakses melalui route history. Jangan berasumsi login memberi hak ke hasil anonim hanya karena mengetahui ID.
- Pagination history: limit 1–100, default 20; offset non-negatif. Admin memakai batas sama, dengan total pada respons. History saat ini tidak memberi total.

## Laporan dan feedback

Laporan: target_type url/text, target 10–5.000 karakter, reason 10–2.000 karakter, consent wajib true. Token reporter opsional pada header membantu deduplikasi jendela tujuh hari; tidak membuktikan satu manusia unik. Laporan baru pending dan tidak menambah risiko sampai diterima Admin. Keputusan memakai accepted/rejected/duplicate dan alasan 5–2.000 karakter.

Feedback: helpful boolean, verdict correct/too_high/too_low/unsure, comment opsional maksimum 2.000 karakter. Isi disamarkan dan tidak otomatis menjadi label training. Ketika cookie sesi aktif, kirim CSRF selain bukti akses hasil.

## Error dan kompatibilitas

Error HTTP terkelola dan validasi menggunakan `application/problem+json` dengan type/title/status/detail/instance. Seluruh respons API memakai `Cache-Control: no-store`. UI juga perlu menangani koneksi gagal dan 5xx yang tidak terduga tanpa bergantung pada JSON selalu tersedia; pengelolaan seluruh kegagalan infrastruktur masih perlu diperluas pada tahap penguatan.

| Status | Makna penting |
|---|---|
| 401 | Sesi tidak ada/expired atau kredensial salah |
| 403 | Origin/CSRF/peran/akses hasil ditolak |
| 404 | Hasil/job tidak ada atau expired; history milik akun lain; token OCR salah |
| 409 | Email sudah ada, hasil sudah disimpan, job sudah dipakai/belum selesai, laporan sudah diputuskan |
| 413 / 415 | File terlalu besar / MIME tidak didukung |
| 422 | Payload atau nilai input tidak valid |
| 429 | Rate limit; UI perlu memberi arahan coba lagi |
| 503 | OCR storage/queue tidak tersedia atau pendaftaran production ditutup |

Perbedaan 403 hasil anonim dan 404 OCR saat token salah merupakan perilaku kode saat ini; test runner harus mengikuti kontrak tersebut. Error tidak boleh dijadikan hasil analisis risiko.

## Skor gabungan, pembaruan 2 Desember 2026

Mode final dengan RISK_POLICY=hybrid-v1 menggunakan policy hybrid-risk-v1. Skor kini indeks gabungan, bukan probabilitas model. Respons menambah score_breakdown opsional; ai_signals menandai used_for_score. Evidence.weight adalah bobot aturan mentah dan tidak boleh dijumlahkan langsung menjadi skor. /admin/models menambah risk_policy dengan metrik validation yang terpisah dari metrik test classifier. Semua snapshot lama tetap dibaca tanpa inferensi ulang. Detail rumus dan keterbatasan: [kebijakan hybrid](ai/HYBRID_POLICY.md).
