# Historical Clock Validator V2 - spesifikasi A0

Status: PROPOSED_FOR_INDEPENDENT_REVIEW, 4 Desember 2026 WIB. Scope: bar M5 development ValetaxIntl-Live2, bukan sertifikasi clock tick, sesi, biaya atau backtest. WP8c/d NFP existing tetap berlaku; tidak mengubah adapter, promotion lock, konfigurasi produksi atau kewenangan. Mandat A0: [roadmap](../ROADMAP.md), [#255](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/255), [#262](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/262). V2 harus direview sebelum menjadi sumber bukti resmi.

## Metode dan lineage

1. Bekukan plan sebelum kueri: server, simbol bersufiks persis, timeframe M5, raw-coordinate window, sumber referensi, tanggal, cutoff, versi dan threshold. Reference UTC wajib didokumentasikan; cek SHA-256 file, provenance sumber dan bila tersedia Git blob/commit/manifest. Harga referensi bukan data eksekusi Valetax. Sumber pengganti hanya boleh karena kerusakan/provenance terdiagnosis, bukan untuk memilih hasil menguntungkan; catat kegagalan lama dan alasan.
2. Tolak raw timestamp di luar range permintaan, nonfinite/invalid OHLC, timestamp duplikat/tidak aligned, harga nonpositif, konflik referensi, data setelah cutoff. Raw coordinate belum UTC. Gunakan hanya candle yang tertutup sebelum cutoff, dengan margin konservatif seluruh offset kandidat saat akuisisi. File setelah cutoff/holdout tidak boleh dibuka untuk riset. Simpan alasan gap/ketidaktersediaan, tidak interpolasi.
3. Agregasi referensi M1 ke M5 hanya dari lima menit berurutan yang lengkap, dengan timestamp open UTC dan close menit kelima. Periksa kualitas OHLC, skala harga, session/flat/duplikasi, asal instrumen, dan kontinuitas; hash bukan bukti kebenaran ekonomi. Jangan perbaiki faktor 100 secara spekulatif.
4. Gunakan log close-to-close return dari pasangan candle M5 yang benar-benar berurutan pada masing-masing feed. Uji seluruh integer offset -12 sampai +14 (raw broker minus UTC); cocokkan timestamp dengan pengurangan offset. Pearson r pada intersection tanpa imputasi. Skor hanya jika minimal 100 pasangan dan varians kedua seri positif. Catat seluruh kandidat, jumlah pasangan, overlap, level error dan runner-up, bukan hanya pemenang.
5. Threshold diagnostik yang dipakai pada eksperimen: r >= 0.95, best minus runner-up >= 0.10, minimal dua kandidat yang dapat dinilai, pemenang unik. Kandidat coverage rendah/ketidakcocokan skala harus diinvestigasi, bukan diabaikan. Untuk formal review, periksa robustness pada common support, outlier, data gap, dan skala sebelum menerima bukti; tetapkan batas tersebut sebelum implementasi formal, jangan memilih dari hasil. Syarat usulan awal: minimal 20 hari historis XAUUSD, minimal 2 instrumen dengan offset konsisten pada tanggal pembanding; sampel harus mencakup segmen yang diklaim. Tidak perlu menunggu 20 hari real-time.
6. Gunakan kalender tunggal katarina.domain.market_calendar (EU/US/fixed); bandingkan aturan dengan sampel sebelum/sesudah transisi, termasuk periode saat aturan EU dan US berbeda. Sampel Maret 2026 mendukung EU, tetapi tidak membuktikan semua tahun atau detik transisi. Tidak mengesahkan segmen tanpa bukti, tidak mengekstrapolasi ke 2024, tidak menganggap M5 membuktikan jam tick atau H4. Interval resmi harus punya batas yang eksplisit, exact symbol/server/timeframe scope, serta aturan untuk batas transisi/gap.
7. Verifier harus menghitung ulang skor dan timeline dari raw/reference ber-hash, bukan menerima daftar offset hasil ketikan atau hash laporan saja. Report berisi plan hash, hashes sumber/raw, metode, kandidat skor, penolakan, scope, coverage, rule ambiguity, verdict, reviewer dan versi kode. Tolak tampering, sumber tidak dikenal, conflict, ambiguous offset dan unverified segment. Adapter export hanya boleh menerima proof yang benar-benar approved dan sesuai scope; jangan menyamar sebagai report schema v1 NFP atau memakai dummy attestation.

## Bukti diagnostik yang sudah ada (private VPS, hash laporan)

| Scope | Hasil | SHA-256 laporan |
|---|---|---|
| XAU 20 tanggal 2026, percobaan awal | 12/20 PASS, 8 Maret gagal karena arsip referensi mixed scale | 2bbdcc2ba888b3d0165285be3239d3a588f7afa166e763c91b3b9b366f32b3ba |
| XAU 8 tanggal Maret dengan referensi pengganti Git blob verified | 8/8 PASS; gabungan 20/20, 27 Mar +2, 30 Mar +3 | 99f9efa8994de62f3798f755773408b4535fb2816024c208d3838d48d2c3671c |
| EURUSD 5 tanggal 2026 | 5/5 PASS, Mar27 +2, Mar30/31/Jun5/Sep4 +3 | 0cc431c5fc550b9879412e68a841a73f6ad5f0aa81c6635722bc5885936deb91 |
| XAU 2024-01-08 | REJECT; broker returned 1 candle outside requested range, raw nominal 2025-07-07 20:55 | 7020da54668d46031f2345129e20510267d24d9c0bbfed68908afd9af4f7d2b1 |
| XAU 6 dates 2025 | 3 REJECT Jan8/Mar21/Apr1 (same outside-range candle), 3 PASS Oct20 +3 r=.998395, Nov3 +2 r=.997593, Nov4 +2 r=.998445 | 9fcd52962cf21f3a6bb878ce5e79bdba9b30a4ded0d155ecaeeab87f47ea4bcc |

Data lama belum terakses melalui range API saat ini. Ini bukan bukti seluruh histori sebelum Juli 2025 hilang, dan bukan izin mengganti sumber Valetax. Cache .hcc filename tidak membuktikan coverage. Tentukan awal cakupan yang benar dengan kueri kecil dan terotorisasi; jika data tidak tersedia, mintakan arsip broker atau usulkan scope baru untuk keputusan Owner. Jangan diam-diam memendekkan periode pengembangan. Tanggal 2025 antara transisi EU/US musim gugur belum dibuktikan. Tidak ada real tick clock/cost/session acceptance.

## Safety dan urutan implementasi

- Owner 3 Desember mengizinkan pilot terbatas MT5 aktif read-only; gunakan PID/path/server/login sama, AutoTrading OFF, RAM >=450 MiB, disk >=2 GiB, observer heartbeat <=150 detik, zero failures/orders, timeout, kueri sequential kecil, guard sebelum/sesudah. Jangan restart, start terminal tambahan, ubah akun atau marker isolasi. Semua raw disimpan privat dan tidak ditulis ke Git. Batch berhenti saat guard gagal. Tidak ada persetujuan bulk atau live dari dokumen ini.
- Implementasikan estimator dan verifier offline terisolasi, dengan uji positif known shift dan negatif duplicate, out-of-range (regresi 2024/2025), bad scale, insufficient/constant/ambiguous returns, gaps, source hash tampering, cutoff, wrong symbol/server, mismatched scope, EU/US transition and unobserved segment, deterministic rerun dan source replacement audit. Uji existing WP8c/d tetap utuh. Review independen + CI exact HEAD.
- Setelah metode diterima, lengkapi evidence coverage untuk seluruh segmen/simbol/timeframe yang dibutuhkan; review formal clock gate terpisah. Lanjut tick UTC/sequence, broker session/contract/cost and dataset coverage/hash. READY_TO_BACKTEST hanya setelah semua gate sesuai protokol. Tidak ada promosi/DEMO/LIVE.

## Verdict saat ini

CALENDAR_VERIFIED: PASS existing BLS calendar; NFP consensus still blocked. CROSSFEED_DIAGNOSTIC: 2026 selected samples PASS, 2025 selected late samples PASS. BROKER_M5_COVERAGE: BLOCKED (older history inaccessible in sampled queries, full seven-symbol coverage unproven). UTC_CLOCK_EVIDENCE: BLOCKED pending reviewed V2 and full scope. DEV_CUTOFF_SAFE: PASS for bounded samples only, full dataset NOT_TESTED. DATASET_SHA256: NOT_TESTED full dataset. READY_TO_BACKTEST: BLOCKED. No orders, no runtime deployment.

Next single task: reviewer approves/revises V2 criteria, then offline implementation and verified scope mapping. Preserve old failed reports and all holdout/Owner gates.
