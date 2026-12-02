# Frontend CERNO

Jalankan dari root dengan `./scripts/dev.ps1 frontend`, setelah API/database hidup sesuai [panduan lokal](../../docs/LOCAL_DEVELOPMENT.md). Frontend memakai path relatif VITE_API_BASE=/api/v1, cookie same-origin dan proxy Vite pada http://localhost:5173.

## Integrasi akun, 2 Desember 2026

- Registrasi email/password lalu login otomatis. Jika akun terbentuk tetapi login gagal, formulir beralih ke login dengan pesan yang jelas.
- AuthProvider/useAuth menjadi state sesi bersama; reload/fokus memeriksa /auth/me dan memulihkan /auth/csrf. Identitas dan CSRF hanya di memori; cookie sesi tetap HttpOnly.
- Header menampilkan email/Keluar. Logout mengirim CSRF, memulihkan token dan mencoba ulang sekali hanya jika error CSRF; kegagalan jaringan tidak diklaim berhasil. Data privat ditutup dan tersedia aksi ulangi.
- BroadcastChannel mengirim notifikasi perubahan sesi tanpa token untuk sinkronisasi tab. Browser tanpa BroadcastChannel tetap memeriksa sesi ketika kembali fokus.
- Riwayat memakai GET /history dengan limit 20, pagination, loading/error/empty dan otorisasi sesi. Data dibersihkan ketika identitas berganti/logout. Simpan/detail/hapus belum terintegrasi.
- Admin hanya melihat menu Admin sesuai role; panel dan aksi di dalamnya masih diberi label simulasi. Backend tetap menjadi otoritas hak akses.

Analisis/OCR/laporan/feedback tetap mengikuti tahapan integrasi berikutnya. Auth terpisah dari state analisis untuk memudahkan pekerjaan paralel.

Verifikasi: satu production build lulus dan satu smoke browser lulus untuk registrasi/login otomatis, refresh/CSRF, riwayat nyata, logout gagal/retry, sinkronisasi tab, dan login salah. Pemeriksaan visibilitas/label Admin memakai respons user mock di browser, bukan pengujian moderasi backend. Tidak menjalankan ulang suite backend. Artefak smoke disimpan lokal di .local, tidak ikut Git.
