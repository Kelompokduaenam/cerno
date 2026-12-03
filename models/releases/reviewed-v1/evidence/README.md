# Bukti publik pekerjaan data dan AI CERNO

Bahan pendukung laporan minggu 10, disusun 3 Desember 2026 dari arsip yang sudah ada.

- [Tabel tuning validation lengkap](TUNING_VALIDATION.md), 12 konfigurasi teks dan 6 konfigurasi URL, dengan konfigurasi release final ditandai.
- [Ringkasan anotasi dan adjudikasi](ANNOTATION_ADJUDICATION.md), hitungan label, agreement, kappa dan penyelesaian perbedaan label.
- [Angka agregat terstruktur](SUMMARY.json), tanpa data per sampel.
- [Model card](../MODEL_CARD.md) untuk hasil test historis yang berbeda dari validation tuning.

## Kalimat siap salin untuk Bukti Pengerjaan

Tabel eksperimen tuning model teks dan URL, ringkasan anotasi serta adjudikasi label, dan model card hasil finalisasi menjadi bukti pengerjaan pengolahan data dan model AI. Ringkasan mencatat 150 anotasi berpasangan dengan agreement 93,33% dan Cohen kappa 0,8662, serta penyelesaian 10 perbedaan label sehingga seluruh 1.143 baris master memiliki label final. Tabel tuning menampilkan 12 konfigurasi model teks dan 6 konfigurasi model URL berdasarkan hasil validation yang telah tersimpan. Data mentah, formulir lengkap dan binary model tetap disimpan secara lokal.

Bukti ini mendukung kontribusi Nabila pada data/model dan kolaborasi review/finalisasi bersama tim. Penyiapan bukti tidak menjalankan training, tuning, prediksi atau evaluasi dataset ulang. Angka metrik bukan hasil eksperimen baru atau klaim akurasi produk keseluruhan.

## Catatan sanitasi

Ekstraksi terbatas pada kolom konfigurasi dan metrik numerik untuk tuning, label kategori serta hitungan untuk anotasi. ID dipakai hanya secara lokal untuk mencocokkan keputusan dan tidak disertakan dalam output. Tidak ada baris sampel, teks pesan, URL sampel, catatan bebas, vocabulary atau formulir lengkap yang dipublikasikan. Ringkasan data didukung checksum sumber untuk keterlacakan, bukan membuka isi sumbernya.
