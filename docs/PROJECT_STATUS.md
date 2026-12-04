# Status Katarina AI — snapshot operasional

**Snapshot VPS:** 3 Desember 2026, 23:40 WIB (receipt observer). **Status repository:** main #318 PASS; paket gabungan #319-#322 disiapkan 4 Desember 2026, belum merge atau deploy. Audit gabungan pending. Status ini menggantikan snapshot Oktober/November; sejarah tetap tersedia di Git dan [REPAIR_HISTORY](REPAIR_HISTORY.md). Prioritas dan acceptance hanya di [ROADMAP](ROADMAP.md); keputusan yang belum final di [MEETING](ROADMAP_DISCUSSION.md).

## Ringkasan terverifikasi

| Aspek | Kondisi saat diperiksa | Batas bukti / tindak lanjut |
|---|---|---|
| Tahap 0 | **PASS 9/9**, 3 Des 07:30 WIB; 10 hari berturut-turut; 22.106/22.542 siklus OK (98,0658%); 105.315/105.315 snapshot cocok; 0 order | [Bukti lengkap](maintenance/STAGE0_COMPLETION_20261203.md); tidak perlu mengulang periode acceptance; observer terus berjalan |
| Mode & kewenangan | **Research-only, Level 0, LIVE OFF** | Tidak ada izin promosi, DEMO/LIVE atau perubahan risiko baru |
| Observer VPS | Scheduled task Running, status WAITING, 19.880 siklus runtime, 0 kegagalan beruntun, 0 order; heartbeat 23:39:56 WIB | Counter runtime bukan denominator resmi Tahap 0 |
| Deployment kode VPS | `05459b68818fa8f9e6b8fc6be8166f4e4d733459`; worktree bersih | Tidak ada deploy atau restart pada audit ini; KAT-CG-05 tetap berlaku |
| Kapasitas VPS | RAM total 2.096.604 KiB, tersedia 606.964 KiB pada audit 23:33 WIB | Riset memakai folder terpisah dan guard resource; pilot RAM <450 MiB berhenti sesuai desain |
| Tahap 1 | **PASS resmi 4/4**; 32/32 tes VPS, reproduksi Claude, persetujuan Owner dan CI main lulus; [bukti](research/STAGE1_ACCEPTANCE_20261203.md) | Alat validasi lulus; bukti sintetis bukan profitabilitas |
| Data historis broker | **DATA_BLOCKED** untuk backtest resmi; akses M5 broker terbatas; V2.3 replay 9/28 dan sampel XAU tambahan 4/4 PASS; XAU UNIQUE EU pada 12 sampel, EUR AMBIGUOUS | [#255](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/255); pilot MT5 aktif terbatas disetujui Owner 3 Des; formal V2, clock tick, coverage, sesi, biaya dan manifest belum PASS |
| Akuisisi data eksternal | Draft [#313](https://github.com/alfaauliau-katarinaAI/Katarina-AI/pull/313); guard cutoff/no-overwrite `b908d257` CI PASS | Smoke sebelumnya HTTP 503, 33.761 tick, INCOMPLETE; Dukascopy bukan Valetax |
| Dokumentasi | PR [#318](https://github.com/alfaauliau-katarinaAI/Katarina-AI/pull/318) MERGED `52a7217`; [CI main 47090432320](https://github.com/alfaauliau-katarinaAI/Katarina-AI/actions/runs/47090432320) PASS | Pengecualian approval akun berbeda hanya #318; branch #318 otomatis terhapus |
| Time Machine | 42 tes replay, 10.000 fixture stress dan 9 tes prototipe probabilitas + 10.000 jalur sintetis PASS | Belum terintegrasi, kalibrasi pasar belum terbukti; bukti [#262](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/262) |
| Risiko | Risk Governor independen; batas drawdown utama 35% sesuai aturan Owner | Batas bukan klaim aman untuk live; jangan longgarkan; profil demo dan gerbang promosi tetap terpisah |

## Pekerjaan belum selesai

- Guarded cleanup branch #317 yang redundan; isi prioritas telah terintegrasi dalam #318.
- Antrean tunggal A0–A5 mengikuti ROADMAP; saat ini hanya A0, pekerjaan serial satu penulis aktif, audit gabungan sebelum merge. A1-A5 menunggu A0.
- #255: lanjut bukti EUR DST, coverage 2024-2026 tujuh simbol, tick/cost/session dan freeze dataset; audit gabungan staging sebelum main. Jalur pilot satu MT5 aktif read-only dengan guard terbatas; tidak ada terminal kedua, bulk atau backtest tanpa bukti.
- WP6: bukti pemulihan otomatis pascareboot masih belum terverifikasi; status historis preflight NOT_READY (autologon) lihat [panduan](operations/WP6_OBSERVER_STARTUP.md) dan RH-014.
- Jadwal sesi broker per simbol dan validitas tanggal efektif belum terbukti lengkap; lihat [D9 preview](maintenance/D9_SYMBOL_SESSION_PREVIEW_20261109.md).
- Review independen, validasi strategi, bukti biaya aktual dan holdout tetap terpisah. Jangan mengulang atau membuka holdout untuk tuning.
- Retensi backup, arsip bukti dan file lama VPS belum dibuktikan aman untuk dihapus. Empat installer lama telah dihapus 3 Desember, 88.072.969 byte; database dan backup dipertahankan.

## Blocker yang belum selesai

**P0:** verifikasi data broker #255. Stage 0 dan Stage 1 alat validasi sudah PASS.
**P1:** WP6 reboot, bukti sesi broker, verifikasi jalur akuisisi data #313.  
**P2:** audit reason-code coverage dan retensi backup. Prioritas tunggal mengikuti ROADMAP, bukan daftar kedua di dokumen ini.

## Pemeriksaan dan pelaporan

- [REPAIR_HISTORY](REPAIR_HISTORY.md) untuk bukti perbaikan; [CHANGELOG](../CHANGELOG.md) untuk ringkasan commit/PR.
- [ROADMAP](ROADMAP.md) untuk milestone dan antrean; [MEETING](ROADMAP_DISCUSSION.md) untuk usulan belum diputuskan.
- Observer resmi tetap satu, read-only, LIVE OFF; ledger/gap dan holdout dilindungi.
- Semua angka adalah snapshot pada waktu pemeriksaan, bukan status real-time tanpa verifikasi.
