# Cerno

Aplikasi web berbasis AI yang membantu pengguna menilai risiko pesan, tautan, dan screenshot percakapan mencurigakan sebelum mereka mengeklik tautan, memberikan informasi sensitif, atau melakukan transaksi.

## Pengembangan MVP lokal

Frontend aktif menggunakan React/Vite di `apps/frontend/`; backend FastAPI di `apps/api/`. Saat ini penilaian memakai aturan dan frontend masih simulasi. Tahap 0 tersedia: setup native Windows, database development/tes terpisah, kontrak API dan pemulihan CSRF.

- [Setup dan pemeriksaan lokal](docs/LOCAL_DEVELOPMENT.md).
- [Kontrak API](docs/API_CONTRACT.md) dan [OpenAPI](docs/openapi.json).
- [Kesepakatan AI dan serah-terima model](docs/MODEL_CONTRACT.md).
- [Roadmap](ROADMAP.md) dan [rencana pengujian](TEST_PLAN.md).
- [Hasil tahap 0](docs/STAGE_0.md).
- [Paket deployment Linux untuk VPS dan Azure](deploy/linux/README.md) — konfigurasi privat, Compose, HTTPS, backup/restore dan smoke deployment.
- [CI/CD aplikasi Azure](deploy/linux/cicd/README.md) — GitHub Actions, build di VM, backup dan rollback terbatas; aktivasi server/secret dilakukan terpisah.

## Lab 1.2: PERUMUSAN PERMASALAHAN
 
**Ketua Kelompok: Nabila Putri Barokah - 24/541890/TK/60132** 
 
**Anggota 1:** Galang Swastika Ramadhan - 24/538251/TK/59692
 
**Anggota 2:** Farand Hafiz - 24/540618/TK/60027

## Model dan kode reproduksi

Metadata, model card dan [status publikasi model](models/releases/reviewed-v1/PUBLICATION_STATUS.md) tersedia tanpa binary. [Alat audit dan reproduksi offline](ml/README.md) tidak berjalan pada startup atau CI/CD. Status publikasi saat ini HOLD, model aktif tidak berubah.
