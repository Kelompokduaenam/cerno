# Tuning model teks dan URL CERNO

Release final-review-v1. Tabel ini merangkum eksperimen validation yang sudah tersimpan. Penyiapan bukti ini tidak menjalankan training, tuning, inferensi atau evaluasi test ulang. Angka validation dibedakan dari hasil test pada model card.

Model menggunakan Logistic Regression. Teks memakai word dan character TF-IDF, URL memakai fitur leksikal/struktur CERNO dan StandardScaler. C adalah parameter regularisasi. Balanced berarti pembobotan kelas seimbang, None berarti tanpa pembobotan kelas.

Target validation historis adalah macro-F1 minimal 80% dan recall minimal 85%. Metrik pada tabel ditampilkan dalam persen dan dibulatkan dua desimal. Threshold ditampilkan tiga desimal. Urutan baris mengikuti arsip, bukan pemeringkatan atau pemilihan ulang. Baris Terpilih dicocokkan dengan manifest final.

## Model Teks

Jumlah konfigurasi tersimpan: 12. Jumlah sampel validation pada tiap konfigurasi: 152.

| No. | C | Class weight | Word / char n-gram | Threshold | Precision | Recall | Macro-F1 | Target tercapai | Terpilih |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | 10 | None | (1,1) / (3,4) | 0.425 | 100.00% | 96.30% | 98.86% | Ya |  |
| 2 | 10 | balanced | (1,1) / (3,4) | 0.575 | 100.00% | 96.30% | 98.86% | Ya | Ya |
| 3 | 1 | None | (1,1) / (3,4) | 0.325 | 96.30% | 96.30% | 97.75% | Ya |  |
| 4 | 1 | None | (1,2) / (3,5) | 0.325 | 96.30% | 96.30% | 97.75% | Ya |  |
| 5 | 1 | balanced | (1,1) / (3,4) | 0.500 | 96.30% | 96.30% | 97.75% | Ya |  |
| 6 | 1 | balanced | (1,2) / (3,5) | 0.500 | 96.30% | 96.30% | 97.75% | Ya |  |
| 7 | 10 | None | (1,2) / (3,5) | 0.500 | 96.30% | 96.30% | 97.75% | Ya |  |
| 8 | 10 | balanced | (1,2) / (3,5) | 0.500 | 96.30% | 96.30% | 97.75% | Ya |  |
| 9 | 0.1 | balanced | (1,1) / (3,4) | 0.450 | 86.67% | 96.30% | 94.60% | Ya |  |
| 10 | 0.1 | balanced | (1,2) / (3,5) | 0.475 | 86.21% | 92.59% | 93.43% | Ya |  |
| 11 | 0.1 | None | (1,2) / (3,5) | 0.225 | 85.71% | 88.89% | 92.23% | Ya |  |
| 12 | 0.1 | None | (1,1) / (3,4) | 0.200 | 78.79% | 96.30% | 91.69% | Ya |  |

Konfigurasi yang dipakai release final: C=10, class_weight=balanced, threshold=0.575.

## Model URL

Jumlah konfigurasi tersimpan: 6. Jumlah sampel validation pada tiap konfigurasi: 17371.

| No. | C | Class weight | Word / char n-gram | Threshold | Precision | Recall | Macro-F1 | Target tercapai | Terpilih |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | 10 | balanced | Tidak berlaku | 0.675 | 65.86% | 85.60% | 84.71% | Ya | Ya |
| 2 | 1 | balanced | Tidak berlaku | 0.675 | 65.84% | 85.60% | 84.70% | Ya |  |
| 3 | 0.1 | balanced | Tidak berlaku | 0.675 | 65.75% | 85.40% | 84.62% | Ya |  |
| 4 | 1 | None | Tidak berlaku | 0.250 | 65.13% | 85.52% | 84.40% | Ya |  |
| 5 | 10 | None | Tidak berlaku | 0.250 | 65.13% | 85.52% | 84.40% | Ya |  |
| 6 | 0.1 | None | Tidak berlaku | 0.250 | 65.07% | 85.52% | 84.37% | Ya |  |

Konfigurasi yang dipakai release final: C=10, class_weight=balanced, threshold=0.675.

## Catatan pembacaan

Beberapa konfigurasi dapat menghasilkan metrik sama. Pilihan aktual ditunjukkan manifest final, bukan sekadar baris pertama pada tabel. Angka dibulatkan hanya untuk penyajian. SUMMARY.json menyimpan angka agregat dengan presisi sumber. Tabel ini tidak dipakai memilih ulang threshold atau mengubah model berdasarkan test.

## Kontribusi dan provenance

Bukti ini mendukung kontribusi Nabila pada pengolahan data, eksperimen dan tuning, dengan review serta finalisasi bersama tim. Tim menyiapkan ekstrak tabel dari arsip proses finalisasi yang sudah ada. Ini tidak menyatakan seluruh eksperimen atau semua commit dikerjakan satu orang.

Sumber internal yang diringkas adalah text_tuning.csv dan url_tuning.csv dari laporan final-review-v1. Sumber asli tetap lokal. Checksum file sumber dicatat pada SUMMARY.json untuk keterlacakan tanpa menyalin data sampel. Manifest final dan model card satu tingkat di atas menjadi referensi konfigurasi release serta metrik test historis.
