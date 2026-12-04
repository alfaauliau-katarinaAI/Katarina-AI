# Katarina AI — Roadmap Agentic Trading

> Mandat Owner: bersihkan roadmap dan arahkan Katarina menjadi agentic AI trading. Versi 4 Desember 2026 (WIB), disusun Yura. **Roadmap kemampuan baru; aturan tetap Owner bagian 1–7 dan gerbang akun riil dipertahankan utuh.** Roadmap ini tidak memberikan otorisasi trading atau promosi.

## Mulai di sini — untuk pelaksana AI (ChatGPT, Codex, atau AI lain)

**Tujuan:** satu otak Katarina mampu mengamati pasar, memahami konteks, menyusun rencana, mensimulasikan alternatif, mengambil keputusan atau WAIT, mengevaluasi hasil, mengingat bukti, dan mengusulkan perbaikan secara berulang. Sasaran keberhasilan adalah expectancy bersih yang konsisten setelah biaya, risiko terkendali, bukti independen, bukan frekuensi entry atau jaminan profit.

**Peran:** Owner menentukan kewenangan, risiko, promosi; Yura (ChatGPT) mengelola roadmap, antrean dan review; Claude atau pelaksana lain mengeksekusi paket yang ditugaskan. Satu paket satu PR; baca [CLAUDE](../CLAUDE.md), [Coding Gate](maintenance/CODING_GATE.md), aturan tetap di bawah dan spesifikasi paket. Review independen + CI exact SHA sebelum merge; KAT-CG-05 dan izin Owner sebelum deploy. Tidak ada jalur penulis/observer/eksekutor duplikat.

**Satu sumber:** roadmap = tujuan, prioritas dan acceptance; [PROJECT_STATUS](PROJECT_STATUS.md) = snapshot; [MEETING](ROADMAP_DISCUSSION.md) = keputusan belum final; [REPAIR_HISTORY](REPAIR_HISTORY.md) = perbaikan terbukti; [CHANGELOG](../CHANGELOG.md) = perubahan material. Bukti historis dan spesifikasi WP lama ditautkan pada Lampiran A, bukan antrean kedua.

## Antrean kerja — enam paket kemampuan

Paket A0–A5 adalah **jalur implementasi**, bukan pengganti nomor atau kriteria kelulusan Tahap 0–5 Owner. Pengembangan offline boleh paralel, kelulusan resmi dan kenaikan kewenangan tetap berurutan. Status paket staging 4 Desember 2026; status sesaat di PROJECT_STATUS. Owner meminta persiapan serial satu penulis aktif dan audit gabungan sebelum merge, mengikuti Manager Board #262; tidak memulai A1-A5 selama A0 belum selesai.

| Paket | Tujuan | Status baseline | Keluaran untuk review |
|---|---|---|---|
| A0 — Foundation & Data Trust | Data dan sistem dapat dipercaya | Stage 0 PASS 9/9; Stage 1 PASS 4/4; validator V2.3 READY teknis, replay 13/32 diagnostik (XAU 12, EUR 1), formal gate belum PASS | Dataset development ber-hash; bukti clock bar/tick, sesi, biaya, coverage; observer, recovery dan audit |
| A1 — Time Machine | Estimasi BUY/SELL, TP/SL/TIMEOUT dan biaya | 42/42 tes replay; 10.000 fixture stress PASS; prototipe probabilitas 9/9 tes, 10.000 jalur sintetis; belum integrasi atau kalibrasi | Replay tick dan forecast kausal, baseline, sensitivity, receipt sebelum outcome; uji pada data sah |
| A2 — Market Intelligence & Scanner | Persepsi pasar dan ranking peluang | Alat riset tersedia; Tahap 2 belum PASS | Filter terdaftar, bukti biaya/gerak, ranking dan alasan WAIT; validasi Tahap 2 |
| A3 — Decision, Entry/Exit & Risk | Rencana posisi yang dapat diaudit, veto independen | Alat risk/demo tersedia; Tahap 3–4 belum PASS | Keputusan shadow, rencana entry/exit, risk veto, simulasi failure/reconciliation; promosi hanya lewat gerbang |
| A4 — Agentic Learning & Operations | Riset mandiri, memori ilmiah, pemulihan tugas | Belum ada acceptance end-to-end | Orkestrasi satu brain, registry, checkpoint, budget, drift, alerts, evaluasi kausal dan proposal perubahan |
| A5 — Calibration & Controlled Trading | Kepercayaan terkalibrasi, DEMO lalu kemungkinan LIVE | Level 0; LIVE OFF; belum ada strategi lulus | Tahap 0–5 sesuai gerbang; persetujuan akun/strategi, DEMO dan syarat akun riil terpisah |

**Critical path sekarang:** A0 (review clock V2, data tick/cost/session/coverage) → A1 (integrasi offline, evaluasi dev) → A2 (filter & scanner) → A3 (risk, shadow, validasi strategi) → A5 (kelulusan dan otorisasi bertahap). A4 dan tes sintetis A1–A3 boleh disiapkan paralel sesuai aturan. Tidak menunggu berulang untuk Stage 0/1 yang sudah lulus. Prioritaskan XAUUSD dan EURUSD; cakupan tujuh simbol WP8 tetap harus dibuktikan, jangan mengklaim lengkap dari dua simbol.

## Arsitektur target — satu agent, alat terkontrol

```text
Observe -> Verify Data -> Context & Regime -> Scanner -> Planner
   -> Time Machine (BUY / SELL / WAIT alternatives) -> Decision
   -> Independent Risk Governor -> Authority Gate -> Authorized Execution
   -> Reconcile -> Evaluate -> Scientific Memory -> Research Queue
   -> Propose Improvement -> Independent Validation + Owner Promotion
```

Satu `UnifiedKatarinaBrain` mengoordinasikan modul canonical. LLM/agent boleh memilih alat read-only dan mengusulkan hipotesis, tetapi hasil model bukan bukti harga atau izin order. Risk Governor, authority gate dan rekonsiliasi bersifat deterministik di luar kendali model. Saat data stale, clock/cost/session tidak sah, alat gagal, model tidak tersedia, risiko ditolak atau bukti lemah: WAIT dengan reason code, bukan menebak. Semua keputusan merujuk hash data, versi strategi/model, waktu informasi tersedia, biaya, risiko, hasil dan alasan. Jangan membuat brain, registry, executor, atau observer kedua.

## Acceptance paket kemampuan

### A0 — Foundation & Data Trust (P0)

- Pertahankan observer resmi satu, health/ledger/tick reconciliation, Stage 0 PASS historis; WP6 recovery pascareboot dan cakupan tujuh simbol tetap terbuka.
- WP8a/c/d: validator V2.3 READY teknis setelah audit F1-F8; integrasi staging menunggu audit gabungan. Replay final 9/28 dan tambahan XAU 4/4 menghasilkan 13/32 PASS diagnostik. XAU 12 sampel M5 teramati mendukung aturan EU standard +2/DST +3 secara unik; EUR satu sampel masih AMBIGUOUS. Lengkapi cakupan dan provenance semua simbol/periode, tanpa ekstrapolasi ke seluruh 2024–2026 atau jam tick. Arsip Maret lama anomali 100x tetap dikecualikan; referensi pengganti diperiksa hash. Bukti [#255](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/255).
- Akuisisi MT5 aktif hanya scope read-only terbatas yang Owner setujui pada 3 Desember: terminal/akun/server yang sama, AutoTrading OFF, RAM tersedia minimal 450 MiB, disk minimal 2 GiB, heartbeat maksimal 150 detik, nol consecutive failures/order, timeout/stop otomatis; tidak ada terminal kedua, restart, perubahan akun atau bulk tanpa rencana resource. Pilot sudah berhasil dan guard RAM pernah bekerja. Data private, tidak masuk Git. CLI isolated existing tidak dibypass/dimodifikasi untuk memalsukan attestation.
- Pisahkan raw broker bar/tick, referensi eksternal, development dan holdout. Bukti tick UTC, urutan milidetik, sesi efektif, contract/spread/commission/swap/slippage, gap, range, coverage dan SHA-256 manifest harus PASS sebelum backtest resmi. WP10a forward hanya deskriptif; WP10b biaya penuh. WP14 auditor yang sudah ada menjadi gerbang. Tidak menebak kalender, biaya atau isi gap.
- Acceptance: `READY_TO_BACKTEST=PASS` hanya dengan semua bukti dan review; jika belum, laporkan BLOCKED dan alasan. Prioritas data XAUUSD pre-cutoff, lalu simbol inti lain. Tidak perlu VPS tambahan kecuali kapasitas terbukti tidak cukup dan Owner menyetujui.

### A1 — Time Machine (P0, paralel teknis)

- Gunakan `research/tick_replay` dan alat validasi existing; audit prototipe probabilitas private sebelum membuat modul reusable terisolasi. Dua hasil berbeda: replay aturan deterministik dan simulasi distribusi kemungkinan masa depan. Data sintetis bukan real tick atau alpha.
- Spesifikasi sebelum eksperimen: horizon berbasis waktu, entry/SL/TP, volatility/regime, sampling kausal (mis. moving-block bootstrap dari tick development), seed, ukuran sampel hingga 10.000 jalur, fill bid/ask, biaya dan slippage, timeout/ambiguitas/gap. Bandingkan BUY, SELL, WAIT; probabilitas TP, SL dan TIMEOUT berjumlah 1, laporkan ketidakpastian Monte Carlo dan keterbatasan model, bukan confidence pasar yang sudah terkalibrasi.
- Forecast receipt ditulis immutable/hash sebelum outcome diakses: as-of, history end, dataset/strategy/code/config, probabilitas, biaya, horizon dan seed. Evaluator terpisah membaca label yang sah setelah horizon; no look-ahead, overlap purging/embargo bila perlu, no holdout tuning. Reproduksi deterministik dan baseline sederhana.
- Acceptance teknis: unit/integration negatif, 10.000 jalur sampai selesai dengan batas resource, biaya/sisi quote/first hit/timeout benar, prediksi tidak berubah karena future poisoning. Acceptance pasar: data A0 sah, preregistrasi, walk-forward development, evaluasi net expectancy/baseline/cost 1,5x/2x; calibration resmi mengikuti Tahap 5 (bukan 10.000 simulasi = 10.000 label independen).

### A2 — Market Intelligence & Scanner (P1)

- Perkuat perception, `research/market_intelligence.py`, context export dan WP9a; regime trend/range/shock, volatilitas, struktur multi-TF, spread/range, liquidity dan sesi. News: sumber terpercaya, waktu publikasi/as-of, relevansi, freshness; sumber gagal menghasilkan WAIT sesuai kebijakan.
- Scanner membandingkan instrumen yang sah dan alternatif BUY/SELL/WAIT memakai data kualitas, biaya, konteks dan estimasi A1; semua kandidat dan penolakan tercatat. Tidak menghapus filter karena mengurangi entry.
- Acceptance Tahap 2: preregistrasi development-only, biaya terhadap gerak menguntungkan lebih baik daripada tanpa filter, seluruh WAIT punya alasan. WP5 ranking, WP8b setup, WP9c/d counterfactual hanya development; forward/holdout hanya diagnosis frekuensi WAIT, bukan seleksi PnL. Tidak promosi filter otomatis.

### A3 — Decision, Entry/Exit & Risk (P1)

- Planner menyusun alternatif entry, stop/target, holding horizon, expected net R, downside, sizing, invalidation dan WAIT. Pakai decision brain canonical, risk overlay dan outbox existing; veto independen selalu final. Rencana kosong/tidak lengkap ditolak. Tidak boleh menambah averaging/martingale baru tanpa hipotesis, validasi dan persetujuan; risk override dan self-authorization dilarang.
- Shadow/paper merekam keputusan sebelum outcome; uji gap, duplicate/idempotency, stale quote, rejects, partial fill, broker disconnect, restart, kill switch dan rollback. Order reconciliation wajib 100%, receipt audit-only sebelum izin eksekusi; bukti P0 Python race diselesaikan sebelum REAL. Tidak mengirim DEMO untuk sekadar memenuhi gate.
- Acceptance Tahap 3/4 sesuai aturan tetap, profil DEMO hanya memperketat dan angka final Owner. Maks 5 hipotesis/simbol/sisi, XAUUSD + pembanding, expectancy bersih dan baseline, holdout sekali, n≥100, PF≥1,2, lower adjusted CI >0, drawdown sesuai profil. Tanpa bukti/otorisasi, tetap Level 0 atau level yang telah disetujui.

### A4 — Agentic Learning & Operations (P1, offline paralel)

- Audit `lab/autonomous_research.py`, `continuous_research_lab.py`, `run_autonomous_strategy_discovery` dan memori canonical sebelum menulis. Agent loop observe → plan → tool → verify → record → reflect → propose, tugas ber-ID, max attempts/runtime/resource, allowlist alat, checkpoint resumable/idempotent, no duplicate work. Tidak membaca file holdout/credentials atau mengeksekusi instruksi dari data/berita.
- Scientific Memory menggunakan HypothesisRegistry existing: version/data hash, as-of, hasil positif/negatif, reason code, trial count, baseline dan biaya. Riset gagal menghasilkan bukti bukan dihapus. Evaluasi drift deskriptif, tidak belajar dari holdout; champion/challenger hanya setelah champion tervalidasi.
- Alerts: data gagal, risiko, drift, task failure, peluang yang dapat diaudit; rate limit/dedup, alert tidak mengeksekusi order. Owner dapat melihat goal, tindakan terakhir, evidence, next action, blocker dan authority. Tidak menjanjikan agent 24/7 sebelum scheduler/recovery diuji.
- Acceptance tambahan usulan teknis: satu siklus riset lengkap reproducible, crash/resume tanpa duplikasi, percobaan tercatat sebelum outcome, 100% kesimpulan berprovenance, error/failure injection fail-closed, zero orders, tidak ada self-promotion. Persiapan research-only tidak menaikkan level; kewenangan tetap sesuai bagian 3.

### A5 — Calibration & Controlled Trading (P2, gated)

- Evaluasi prediksi pada label out-of-sample sah, bukan jumlah jalur Monte Carlo: Tahap 5 ≥300 hasil, Brier mengalahkan base rate, reliability bin ≥30 dan ±10 poin persen, abstention WAIT saat bukti lemah. Catat per regime, sesi, sisi, dan coverage; jangan mengganti model setelah holdout dibuka.
- Demo hanya setelah Tahap 0–3 dan strategi lulus promosi Tahap 4, persetujuan Owner untuk akun/hash strategi, batas risiko konservatif. Monitor fill/cost/reconciliation/risk; stop otomatis jika data, risiko atau sistem tidak sah. Tidak ada jaminan profit.
- Akun riil tetap di luar kewenangan roadmap: Stage 38, ≥3 bulan dan ≥200 trade demo, CI positif, rekonsiliasi/kepatuhan 100%, evaluasi ulang risiko dan approval Owner. LIVE OFF hingga seluruh syarat.

## Peta alat per tahap

| Tahap resmi | Bukti / status |
|---|---|
| 0 — Observer | PASS 9/9, [bukti](maintenance/STAGE0_COMPLETION_20261203.md) |
| 1 — Scientific Validation | PASS 4/4, [bukti](research/STAGE1_ACCEPTANCE_20261203.md); PR #318 dan receipt #262, dokumentasi #319 menunggu review |
| 2 — Market Intelligence | Alat tersedia; acceptance belum PASS |
| 3 — Risk & Execution | Alat tersedia; acceptance belum PASS |
| 4 — Adaptive Strategy | Riset awal; belum ada strategi lulus gerbang |
| 5 — Confidence & Autonomous Research | Prototipe/alat tersedia; belum ada kalibrasi pasar nyata |

**Definisi progres:** laporkan CODE / TEST / REVIEW / MERGED / DEPLOYED / ACCEPTANCE / AUTHORITY secara terpisah; 2/6 tahap resmi lulus, bukan 33% kemampuan trading. Tidak membuat persentase baru tanpa denominator yang ditetapkan.

## Antrean eksekusi berikutnya (urut)

| Urutan | Deliverable | Syarat selesai |
|---|---|---|
| 1 | A0: spesifikasi V2 clock + review, audit data/cost/session | Laporan reproducible dan gate formal; #255 tetap terbuka sampai PASS |
| 2 (paralel) | A1: integrasi prototipe offline yang sudah diuji, forecast receipt dan evaluator | PR, tes negatif, CI, review; tidak ada live changes |
| 3 | A0/A1: tick development XAUUSD + pembanding, frozen manifest, cost evidence | Dataset sah; jalankan replay/forecast hanya sesuai persetujuan |
| 4 | A2/A3: scanner/filter/ranking dan rencana entry/exit, Risk Governor | Validasi Tahap 2–3 dan preregistrasi Tahap 4 |
| 5 (paralel teknis) | A4: audit agent loop existing, task/registry/checkpoint/alerts | Uji research-only end-to-end dengan batas resource |
| 6 | A5: OOS, holdout final sekali, calibration, DEMO/LIVE gate | Bukti resmi dan persetujuan eksplisit, bukan berdasarkan jadwal |

**Catatan 4 Des 2026 (audit gabungan #322):** mandat Owner terbaru di [#262](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/262) adalah serial, A0 saja; baris bertanda "paralel" di atas ditangguhkan sampai A0 selesai. Spesifikasi dan validator clock V2.3 di baris 1 sudah selesai teknis; sisa A0 adalah data D1–D4 (#255). Paket staging #322 menggabungkan #319–#322 atas permintaan Owner; di luar itu tetap satu paket satu PR.

## Prinsip utama

> **Katarina boleh terus mencari ilmu tanpa batas, tetapi kewenangannya untuk mengubah keputusan trading
> harus bertambah berdasarkan bukti, bukan berdasarkan banyaknya pengetahuan.**

Masalah utama Katarina saat ini bukan kekurangan strategi atau kecerdasan, melainkan **belum adanya bukti**
bahwa keputusannya menghasilkan keuntungan bersih secara konsisten setelah biaya transaksi
(audit 13 Okt 2026: profit factor kandidat 0,36; backtest 2025–2026 tanpa playbook yang positif di kedua tahun).

## Empat keputusan Owner

1. **Validasi adalah hakim tertinggi.** Tidak ada strategi, hasil riset AI, atau perubahan parameter yang masuk
   ke sistem aktif sebelum lulus pengujian yang ditetapkan di dokumen ini.
2. **Manfaatkan arsitektur yang sudah ada.** Observer, Market Decision Brain, Risk Governor, antrean order demo,
   buku shadow prospektif, Neuro-Link, dan `self_evolution_lab` diperkuat — tidak dibangun ulang, dan tidak
   ditambah subsistem paralel.
3. **Belajar mandiri tetap boleh, tetapi dipisah dari kewenangan.** Menemukan pengetahuan, menguji hipotesis,
   dan menerapkan perubahan adalah tiga langkah terpisah. Katarina boleh menemukan pengetahuan baru tanpa
   otomatis mengubah strategi aktif.
4. **Batas drawdown harian 35% tidak diubah.** Profil DEMO menjadi lapisan pembatas tambahan yang hanya boleh
   lebih ketat. Sebelum akun riil, batas 35% wajib dievaluasi ulang memakai hasil pengujian.

## Tangga kewenangan

Kewenangan naik satu anak tangga hanya jika kriteria kelulusan tahap terkait terpenuhi **dan** Owner menyetujui.

| Level | Kewenangan | Syarat |
|---|---|---|
| 0 | Mengamati pasar, mencatat data, menulis kartu keputusan dan alasan WAIT | Berlaku sekarang |
| 1 | Mengusulkan hipotesis ke antrean riset | Tahap 1 lulus |
| 2 | Menguji hipotesis di shadow/paper dengan data pengembangan | Tahap 1 lulus |
| 3 | Mengirim order ke **akun demo** dengan profil DEMO | Tahap 0–3 lulus + strategi lulus gerbang promosi |
| 4 | Akun riil risiko mikro | Di luar roadmap ini: gerbang tersendiri (Stage 38) + otorisasi eksplisit Owner |

Katarina tidak pernah boleh menaikkan kewenangannya sendiri, mengubah kode trading, atau melonggarkan batas risiko.

## Paralel dan berurutan

Pengembangan boleh berjalan **paralel**: alat validasi Tahap 1 (dan persiapan tahap lain) boleh dibangun selama
Tahap 0 mengumpulkan data. Yang wajib **berurutan** adalah **kelulusan tahap dan pemberian kewenangan**. Pekerjaan
paralel tidak boleh membuka holdout, mengubah strategi aktif, atau melonggarkan Risk Governor.

## Pemisahan data

- **Periode pengembangan** dan **periode holdout** ditentukan berdasarkan tanggal sebelum data dilihat, dan
  dicatat di repo beserta hash definisinya.
- Holdout 70 sel yang dibekukan (periode 13 Okt 2026 – 30 Apr 2027, issue #29) **belum pernah terisi** karena
  observer tidak berjalan sejak 16 Okt; independensinya masih utuh dan wajib dijaga.
- Periode tanpa data observer asli — sejak awal holdout 13 Okt 2026 (observer berhenti 16 Okt dan datanya tidak
  lagi ada di VPS) sampai observer kembali aktif — dicatat sebagai **CELAH**, kecuali ada salinan data observer asli
  yang terverifikasi hash-nya untuk sebagian periode itu. Data riwayat yang diunduh ulang (backfill) untuk periode
  itu **tidak pernah** dihitung sebagai pengamatan forward.
- Observer read-only kembali aktif di VPS pada **22 Okt 2026 04:24 UTC** (akun demo, Algo Trading OFF). CELAH holdout
  yang tercatat: **13 Okt 2026 00:00 UTC – 22 Okt 2026 04:24 UTC**; ledger Tahap 0 aktif sejak kode #173 dipasang.
- Audit holdout privat program 70 sel saat ini `BLOCKED_PRIVATE_INPUT_FILES_NOT_PROVIDED`; tidak ada klaim alpha lulus.
- Cakupan simbol observer forward: EURUSD/GBPUSD/USDJPY sejak 22 Okt 04:24 UTC (lubang 22 Okt 21:00–22:02 UTC);
  XAUUSD dan NAS100 22 Okt 19:58–21:00 UTC lalu sejak 23 Okt 00:16 UTC (WP6, setelah WP11); US30 dan JPN225 belum.
  Periode di luar cakupan = **CELAH** untuk simbol itu.
- **Jam tick (R1 T11):** sampai WP12 diterapkan, quote observer berumur ±3 jam dan arsip tick berbasis jam server.
  Data observer sebelum penerapan WP12 hanya bukti operasional (siklus, putus-sambung, memori), **bukan** bukti harga
  forward; baris tick tanpa `server_shift_hours` ditolak alat riset. **WP12 diterapkan 28 Okt 2026 16:57 UTC** (`main`
  `18e2515`); data forward harga yang sah dimulai di sini. Observer resmi berhenti 27 Okt 19:35 – 28 Okt 16:57 UTC
  (CELAH); data worker uji terpisah (`state\stage0-10day-20261028`, kode belum di-merge) bukan bukti.
- Jika sampai akhir periode holdout jumlah sampel belum memenuhi kriteria, hasilnya **PENDING** — tidak boleh
  dinyatakan lulus, diperpanjang diam-diam, atau dilengkapi dengan data dari periode lain.
- Holdout hanya boleh dibuka **satu kali per strategi yang sudah final**. Setiap pembukaan dicatat (strategi,
  tanggal, hasil). Hasil holdout tidak boleh dipakai untuk memilih, menyetel, atau memperbaiki strategi; strategi
  yang diubah setelah melihat holdout dianggap strategi baru dan harus menunggu holdout baru.
- Data yang dipakai riset otomatis (`self_evolution_lab`, Neuro-Link) hanya data pengembangan.
- Jumlah total percobaan (strategi/varian yang pernah diuji) dicatat, dan ambang kelulusan dikoreksi untuk jumlah
  percobaan tersebut.

## Gerbang promosi

Strategi atau perubahan parameter hanya boleh masuk ke sistem aktif jika:

1. Ada **catatan kelulusan** yang dihasilkan alat validasi (Tahap 1) untuk versi kode dan definisi strategi yang
   sama persis (hash), dan
2. Ada **persetujuan Owner** yang tercatat untuk catatan tersebut.

Penegakan oleh CI (berlaku sejak 22 Okt 2026):

- `config/promotion_lock.json` mengunci hash SHA-256 berkas yang menentukan keputusan dan risiko aktif: otak
  keputusan (`market_decision`, pipeline, contextual decision, explainable decision, adaptive observation),
  persepsi regime/struktur/setup/entry/exit, strategi demo, Risk Governor, risiko adaptif/manual/akun, batas
  eksekusi demo, gerbang risiko riset, serta `config/risk_governor_v2.json` dan `config/katarina_unified_v1.json`.
- Kunci harus menunjuk catatan promosi di `docs/governance/promotions/`. Catatan `PROMOTION` wajib memuat
  `validation.status = PASS`, laporan validasi yang ada di repo dengan hash cocok, dan `owner_approval`.
  Satu-satunya pengecualian adalah baseline `P-0000` (keadaan saat gerbang diperkenalkan, **bukan** klaim performa).
- Body CI menjalankan `python scripts/governance/promotion_gate.py --check` dan `tests/static/test_promotion_gate.py`;
  perubahan berkas terkunci tanpa catatan sah membuat CI gagal.
- Prosedur: (1) laporan validasi Tahap 1 untuk versi baru, (2) catatan promosi dengan persetujuan Owner,
  (3) `python scripts/governance/promotion_gate.py --write-lock <catatan>`, (4) PR seperti biasa.
- Menambah berkas ke daftar kunci boleh kapan saja; mengeluarkan berkas dari daftar memerlukan persetujuan Owner.

## Urutan pengembangan dan kriteria kelulusan

Angka di bawah adalah **nilai awal** yang ditetapkan 22 Okt 2026. Perubahan angka membutuhkan persetujuan Owner
dan dicatat di CHANGELOG. "Lulus" berarti semua kriteria terpenuhi dan dibuktikan dengan laporan yang dapat
direproduksi — bukan sekadar program berjalan atau backtest profit.

### Tahap 0 — Observer & pengumpulan data

Tujuan: data pasar dan eksekusi yang dapat dipercaya. Status ONLINE saja tidak cukup.

Ada dua aliran data yang **wajib dibedakan** dan disimpan terpisah:
- **Snapshot observer**: bid/ask/spread dan candle tertutup yang dibaca setiap siklus (60 detik). Dipakai untuk
  keputusan dan sebagai catatan apa yang Katarina "lihat" saat memutuskan. Ini **bukan** data tick.
- **Tick broker**: seluruh tick bid/ask dari riwayat MT5, diunduh per periode setelah periode itu selesai. Dipakai
  untuk riset biaya eksekusi, spread aktual, dan validasi.

Pekerjaan: login akun demo di MT5 VPS (Algo Trading OFF), konfigurasi koneksi privat, aktifkan observer read-only,
pengunduh tick broker per periode, dan pemeriksa kesehatan data untuk kedua aliran.

Alat (repo, 22 Okt 2026): `katarina.intelligence.operations.observation_ledger` mencatat setiap siklus observer
(tabel `observer_cycles`, `observer_quotes`, termasuk WAIT; kegagalan selalu dengan alasan) dan, dengan anggaran satu
simbol-hari per siklus, mengunduh tick broker hari UTC yang sudah selesai dan memang diamati ke
`<state>/broker-ticks/SIMBOL/YYYY-MM-DD.csv.gz` (`broker_tick_days`, celah di `data_gaps`, rekonsiliasi dengan
snapshot dalam satu tick size), streaming per jam (WP2). Waktu tick MT5 (jam server) dikonversi ke UTC dengan offset
terverifikasi siklus itu (WP12); hari dengan dua offset dicatat `GAP`. Uji putus-sambung dicatat dengan `scripts/ai/record_reconnect_test.py` (lulus bila
siklus OK berikutnya ≤ 10 menit setelah gangguan). `python scripts/ai/check_stage0_health.py --state-dir <state>` menilai kriteria di
bawah (PASS / NOT_MET / NO_DATA) secara read-only. Simbol inti dipilih dengan `--universe config/observer_universe.json` (WP1, #184): ketujuh simbol program diamati
setiap siklus dengan XAUUSD pertama; simbol inti yang tidak tersedia menjadi WAIT dan baris ledger `FAILED` beralasan
`CORE_SYMBOL_UNAVAILABLE`, tidak pernah diganti diam-diam; tanpa opsi, perilaku lama tetap.
Diagnostik berita per sumber dan per siklus ada di tabel `observer_news` (WP3); keputusan mode alternatif di `decision_shadow` (WP9b).
Statistik siklus memakai jendela Senin 00:00 – Jumat 20:00 UTC. Rollover yang dikecualikan adalah 20:45–21:15 UTC sampai
4 Nov 2026, lalu mulai **5 Nov 2026 00:00 UTC** rollover DST-aware 17:00 New York −15/+30 menit (WP15,
`ROLLOVER_RULE_EFFECTIVE_UTC`; musim dingin 21:45–22:30 UTC). Status tahap: **PASS 9/9 (3 Desember 2026)**. Keputusan Owner D8 (4 Nov 2026):
hitungan 10 hari **dimulai ulang** saat WP13 dideploy (**3 Nov 2026 15:18:14 UTC**, `STAGE0_COUNT_SINCE_UTC`;
`check_stage0_health.py --since official`). Data sejak 28 Okt 16:57 UTC (cutoff WP12) tetap disimpan dan bisa dilaporkan dengan `--since` eksplisit.

Kriteria kelulusan:
- Observer berjalan **≥ 10 hari bursa berturut-turut**.
- **≥ 98%** siklus selesai tanpa error saat pasar buka; setiap kegagalan punya alasan tercatat.
- **0** catatan duplikat; timestamp naik monoton per simbol.
- Selisih jam broker vs jam VPS tercatat dan stabil (perubahan hanya saat pergantian DST yang terdeteksi).
- Bid, ask, dan spread tercatat di setiap siklus untuk setiap simbol yang diamati.
- Uji putus-sambung MT5 lulus **≥ 3 kali** tanpa data hilang atau ganda, dan observer pulih sendiri.
- Tick broker tersimpan untuk setiap hari bursa yang diamati; setiap **celah** (tick tidak tersedia, koneksi
  putus, server broker kosong) dicatat dengan rentang waktu dan alasannya — tidak pernah diisi interpolasi.
- Pemulihan celah diverifikasi: tick yang diunduh ulang setelah putus-sambung cocok dengan snapshot observer di
  waktu yang sama (bid/ask dalam toleransi satu tick size), dan hasil verifikasinya dicatat.
- 0 order terkirim.

### Tahap 1 — Validasi ilmiah

Tujuan: satu alat uji yang menjadi hakim untuk semua tahap berikutnya.

Pekerjaan: protokol pengujian tertulis; pendaftaran hipotesis sebelum diuji (definisi, instrumen, sisi BUY/SELL,
regime, hash); walk-forward; penguncian holdout yang ditegakkan kode; model biaya dari spread teramati plus
slippage dan komisi; pembanding baseline (tidak trading, entry acak dengan exit yang sama, aturan tren sederhana);
pencatatan jumlah percobaan.

Alat (repo, 22 Okt 2026): `katarina.research.validation` + `scripts/research/validate_strategy.py`, protokol tertulis
di [`docs/research/VALIDATION_PROTOCOL.md`](research/VALIDATION_PROTOCOL.md): registry hipotesis berantai hash (jumlah
percobaan), pemisahan pengembangan/holdout/CELAH ber-hash, `HoldoutVault` (dibuka sekali, tercatat), model biaya dari
spread teramati, penolakan kebocoran, tiga pembanding, walk-forward, bootstrap blok mingguan terkoreksi, laporan
ber-hash. Diperkuat #177: penolakan outcome masa depan, posisi melintasi CELAH, baseline tren tidak lengkap,
mismatch `code_sha256`, dan pemakaian ulang holdout oleh hipotesis pasca-pembukaan. Kriteria di bawah dibuktikan
oleh `tests/unit/research/test_validation.py`.

Kriteria kelulusan:
- Hasil uji deterministik: dijalankan dua kali pada data dan kode yang sama menghasilkan angka identik.
- Holdout tidak bisa dibaca tanpa membuat catatan pembukaan (dibuktikan dengan tes).
- Kebocoran data dicegah: uji sengaja dengan informasi masa depan harus ditolak alat (dibuktikan dengan tes).
- Laporan selalu memuat expectancy bersih setelah biaya, interval keyakinan, jumlah trade, jumlah percobaan,
  dan perbandingan dengan semua baseline.

### Tahap 2 — Market Intelligence

Tujuan: Katarina tahu kapan pasar tidak layak ditradingkan, walau pola entry terlihat menarik.

Pekerjaan: perkuat filter yang ada (biaya terhadap range, rasio spread terhadap risiko) dengan spread aktual,
sesi pasar, volatilitas, dan likuiditas dari data Tahap 0.

Alat (repo, 22 Okt 2026, #178/#181): `katarina.research.market_intelligence` dan `validate_strategy.py market-filter`
membandingkan sinyal sebelum/sesudah filter terdaftar memakai registry, split, biaya, dan laporan Tahap 1, dengan
alasan setiap WAIT. `scripts/research/export_market_contexts.py` (`research/context_export.py`) membangun
`contexts.jsonl` dari tick broker Tahap 0 yang terverifikasi hash, tanpa interpolasi celah. Panduan:
[Market Intelligence](research/MARKET_INTELLIGENCE.md). Filter aktif belum diubah.

Kriteria kelulusan:
- Filter didefinisikan hanya dari data pengembangan dan didaftarkan sebelum diuji.
- Pada data pengembangan, rasio biaya terhadap gerak menguntungkan pada sinyal yang lolos filter **lebih baik**
  daripada tanpa filter, diukur dengan alat Tahap 1.
- Setiap WAIT karena filter memiliki alasan tercatat.

### Tahap 3 — Risk & Execution Intelligence

Tujuan: pembatas DEMO dan umpan balik hasil yang jujur.

Pekerjaan: profil DEMO sebagai lapisan tambahan di atas Risk Governor (usulan awal: **0,5% per trade, stop entry
baru di drawdown harian 3%**; nilai final ditetapkan Owner). Profil utama tetap satu untuk backtest, demo, dan riil
(lihat [profil risiko](architecture/RISK_PROFILE_V2.md)); profil DEMO hanya menambah batas, tidak menggantikannya; ringkasan hasil: expectancy bersih, profit factor,
drawdown, akurasi BUY/SELL per regime, alasan WAIT, slippage, biaya, dan order ditolak.

Alat (repo, 22 Okt 2026, #179): `katarina.research.demo_readiness.DemoRiskOverlay` mempertahankan veto Risk Governor
dan hanya menurunkan anggaran risiko atau menghentikan entry; nilai batas wajib eksplisit (0,5%/3% masih usulan dan
parameter tes). `scripts/research/check_demo_readiness.py` membaca outbox secara baca-saja: expectancy bersih, profit
factor, drawdown terealisasi, win rate BUY/SELL per regime, biaya, slippage, alasan WAIT, order ditolak, dan
kelengkapan rekonsiliasi (data kosong tidak dianggap lulus; drawdown tidak mencakup posisi terbuka). Belum terhubung
ke worker aktif. Panduan: [DEMO readiness](research/DEMO_READINESS.md).

Kriteria kelulusan:
- Tes membuktikan profil DEMO hanya bisa **memperketat**, tidak pernah melonggarkan, keputusan Risk Governor;
  batas 35% dan tes sinkronisasinya tetap utuh.
- Ringkasan dapat dibuat ulang dari data mentah dengan hasil identik.
- Rekonsiliasi order demo **100%** (tidak ada status tak jelas yang tersisa).

### Tahap 4 — Adaptive Strategy Brain

Tujuan: strategi BUY dan SELL berbeda sesuai regime, dengan bukti.

Pekerjaan: mulai dari **XAUUSD dan satu instrumen pembanding**. Persiapan riset dari data pengembangan sebelum
13 Okt 2026 ada di Lampiran A WP8 (hasilnya riset, bukan kelulusan). Kandidat (mis. market structure,
supply-demand, liquidity sweep, pullback) didaftarkan dulu; **maksimal 5 kandidat per instrumen per sisi**.

Kriteria kelulusan (gerbang promosi ke DEMO), per strategi:
- Data pengembangan: expectancy bersih > 0 dan mengalahkan semua baseline.
- Holdout (dibuka satu kali): expectancy bersih > 0 dengan **batas bawah interval keyakinan 95% > 0**
  (bootstrap per blok mingguan), dikoreksi untuk jumlah percobaan.
- Minimal **100 trade** di holdout; profit factor bersih **≥ 1,2**.
- Drawdown simulasi tetap di dalam profil DEMO.
- Stabil di sesi dan kondisi spread yang berbeda (tidak bergantung pada satu periode).

### Tahap 5 — Confidence & Autonomous Research

Tujuan: probabilitas yang terkalibrasi dan riset mandiri yang aman.

Pekerjaan: kalibrasi skor keputusan menjadi probabilitas dari hasil out-of-sample; antrean hipotesis riset mandiri.

Kriteria kelulusan:
- Kalibrasi hanya dimulai setelah **≥ 300** hasil out-of-sample berlabel.
- Brier score lebih baik daripada baseline frekuensi dasar; reliability per bin (bin dengan ≥ 30 sampel) dalam
  **±10 poin persen**.
- Jika kualitas bukti rendah, keputusan tetap WAIT.
- Riset mandiri hanya menulis ke antrean hipotesis; promosi selalu lewat gerbang promosi.

## Sebelum akun riil (di luar roadmap ini)

Tidak termasuk tujuan roadmap ini, tetapi syarat minimum yang sudah disepakati:
DEMO forward **≥ 3 bulan** dan **≥ 200 trade** dengan expectancy bersih positif (batas bawah interval keyakinan > 0),
rekonsiliasi dan kepatuhan risiko 100%, evaluasi ulang batas 35% berdasarkan hasil tersebut, dan otorisasi
eksplisit Owner. LIVE tetap OFF sampai semua itu terpenuhi.

## Arah lanjutan

Arah agentic Owner 29 Oktober 2026 dan prioritas Time Machine 2 Desember 2026 sudah dikonsolidasikan ke A0–A5 di depan. Tidak ada antrean lanjutan terpisah. Setiap proposal perubahan baru masuk [MEETING](ROADMAP_DISCUSSION.md) sebelum disahkan; perubahan strategi aktif tetap melalui aturan promosi.

## Lampiran A — Rencana kerja perbaikan (untuk pelaksana)

**Referensi teknis WP lama, bukan antrean aktif.** Dokumen lengkap sebelumnya tetap tersedia pada [versi Git yang dibekukan](https://github.com/alfaauliau-katarinaAI/Katarina-AI/blob/76cd7ac12fa8c1d7af5652c94adf202953a4765d/docs/ROADMAP.md#lampiran-a--rencana-kerja-perbaikan-untuk-pelaksana). Gunakan R1–R4 dan R6–R10 sebagai spesifikasi/standar teknis jika masih relevan; R0/R5 lama bukan prioritas aktif. Jika aturan bertentangan, bagian 1–7, keputusan Owner efektif dan Coding Gate tetap mengikat. Tidak ada penghapusan bukti, perubahan threshold, atau penutupan issue otomatis.

| Pemetaan paket lama | Jalur baru |
|---|---|
| WP1/2/3/6/8a/8c/8d/10a/10b/11/12/13/14/15/16; #255, #313 | A0 (data, observer, clock, biaya, recovery, keamanan; status masing-masing menurut bukti) |
| WP8b, replay enam kandidat K1 | A1/A3 (Time Machine dan strategi; preregistrasi tetap berlaku) |
| WP5, WP9a/b/c/d | A2/A3 (scanner, input dan WAIT; diagnosis/counterfactual sesuai cutoff) |
| WP4, research-only #306, #31 | A4 (jurnal, memory, task loop, shadow dan audit) |
| WP7; #29/#24/#21, promotion lock, Stage 38 | A5 (keputusan Owner, holdout, rilis dan trading gate) |

Standar pelaksanaan wajib: [CLAUDE](../CLAUDE.md), [Coding Gate](maintenance/CODING_GATE.md), [Validation Protocol](research/VALIDATION_PROTOCOL.md), [Tick Replay Simulator](research/TICK_REPLAY_SIMULATOR.md), serta spesifikasi teknis lama yang ditautkan di atas. Tidak ada penghapusan source, config, ledger atau branch dalam perubahan roadmap ini.
