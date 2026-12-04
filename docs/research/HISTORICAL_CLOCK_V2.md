# Historical Clock Validator V2 - spesifikasi A0

Status: V2.3 READY teknis sebagai diagnostik offline (audit Claude dan review Yura pada baa9a7a1), paket staging menunggu audit gabungan. Formal UTC Gate tetap BLOCKED, 4 Desember 2026 WIB. Bagian V2.1/V2.2 di bawah merupakan riwayat metode, ketentuan V2.3 dan audit akhir yang berlaku. Scope: bar M5 development ValetaxIntl-Live2, bukan sertifikasi clock tick, sesi, biaya atau backtest. WP8c/d NFP existing tetap berlaku; tidak mengubah adapter, promotion lock, konfigurasi produksi atau kewenangan. Mandat A0: [roadmap](../ROADMAP.md), [#255](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/255), [#262](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/262). V2 harus direview sebelum menjadi sumber bukti resmi.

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

Next task: complete provenance and coverage for EURUSD DST discrimination and all seven symbols; preserve all failed reports, thresholds and holdout/Owner gates. Software review is separate from formal UTC evidence.

### Menjalankan diagnostik offline

Gunakan potongan development yang sudah dikurasi dan diautentikasi di luar
validator. Satu plan memuat dua objek `broker` dan `reference` sesuai
`Feed` di `src/katarina/research/historical_clock_v2.py`. Catat asal arsip
(termasuk commit/blob bila ada) dalam `reference_origin`, identitas/status
review di `reviewer`, serta batas `max_log_error_ppm` sebelum evaluasi.
Batas tersebut berlaku untuk semua close berpasangan pada kandidat pemenang.
Untuk sumber pengganti, simpan plan dan hasil gagal sebelumnya, lalu cantumkan
digest plan sebelumnya dan alasan penggantian di origin plan baru.

Setiap file JSON feed memiliki `metadata` (source, symbol, clock, minutes)
dan `bars` berupa daftar [epoch open, open, high, low, close]. Range
[start,end) dan SHA-256 byte file berasal dari manifest tepercaya. Pin SHA-256
plan lengkap (termasuk version) menggunakan canonical_json_bytes(asdict(plan))
di luar laporan. Jalankan pada salinan privat:

```sh
python scripts/research/historical_clock_v2.py plan.json PLAN_SHA raw.json ref.json > report.json
python scripts/research/historical_clock_v2.py plan.json PLAN_SHA raw.json ref.json --verify report.json
```

Exit 0 mensyaratkan diagnostic PASS. Evidence hanya mencakup pasangan return
di observed. Fungsi matching_clock_rules menghitung ulang sampel dan
mengembalikan `status` (UNIQUE/AMBIGUOUS/NONE), `rules` dan `coverage`
(source, simbol, timeframe, jumlah sampel, raw pertama/terakhir, status DST
EU/US yang teramati, `valid_for=OBSERVED_RAW_TIMESTAMPS_ONLY`). Hanya UNIQUE
yang menunjuk satu aturan, dan tetap tidak berlaku di luar coverage. Formal
gate tetap BLOCKED.

Untuk blob Git SHA-1 atas byte paket asli, isi reference_blob_oid. Identitas
blob dan digest SHA-256 diperiksa pada byte yang sama. Gunakan
replaces_plan_sha256 dan replacement_reason berpasangan untuk revisi sumber.
Batas skala juga membatasi log(high/low) dan perubahan log-close berurutan
sebelum agregasi. Batas diagnostik ini masih memerlukan review independen.

## Penguatan pasca-audit A0 (method `historical-clock-v2.2`, 4 Desember 2026)

Menutup temuan F1–F7 review audit 6177209342 pada `45878348`. Parameter dibekukan
sebelum pengujian dan dicatat di setiap report (`body.method`); threshold asli
tidak dilonggarkan. Plan v2.1 lama ditolak `METHOD_VERSION` dan harus dijalankan
ulang dengan plan baru (hasil lama tetap disimpan sebagai riwayat).

| Temuan | Aturan v2.2 | Reason code |
|---|---|---|
| F1 outlier | Setiap kandidat juga dinilai setelah membuang 5 return absolut terbesar tiap feed (`TRIM_EXTREMES=5`). PASS hanya jika pemenang trimmed sama, r trimmed ≥ 0,95 dan margin trimmed ≥ 0,10. | `OUTLIER_SENSITIVE` |
| F2 informasi | Skor hanya bila ≥ 100 pasangan dengan return nonzero pada kedua feed dan varians positif. | `INSUFFICIENT_CANDIDATES` |
| F3 support | Ke-27 offset wajib dapat dinilai. Pemenang dibandingkan dengan setiap rival pada return broker yang sama (common support); r pemenang ≥ 0,95 dan selisih ≥ 0,10 di setiap perbandingan. Rincian di `comparisons`. | `INSUFFICIENT_CANDIDATES`, `INSUFFICIENT_COMMON_SUPPORT`, `LOW_CORRELATION`, `AMBIGUOUS_OFFSET` |
| F4 review/kode | `reviewer` = `pending` atau `github:<login>`. Report memuat `review` (status `PENDING`/`CLAIMED_UNVERIFIED`, `approval=NOT_GRANTED_BY_VALIDATOR`) dan `code.module_sha256` (line ending dinormalisasi). `verify(..., require_reviewer=True)` / CLI `--require-reviewer` menolak pending. Klaim reviewer bernama tetap harus dicocokkan dengan catatan review GitHub. | `REVIEWER_IDENTITY`, `REVIEW_PENDING` |
| F5 aturan | `matching_clock_rules` mengembalikan status + coverage, menolak sampel ganda dan scope source/simbol/timeframe berbeda. | `DUPLICATE_SAMPLE`, `SCOPE_CONFLICT` |
| F6 skala | Penolakan input per bar dan penolakan diagnostik pemenang dipisah. | `SCALE_ANOMALY_BAR`, `SCALE_ANOMALY_FIT` |
| F7 batas input | File feed ≤ 8 MiB. Window referensi wajib mencakup seluruh shift: `broker.start − reference.start` ∈ [14 j + 5 m, 16 j], `reference.end − broker.end` ∈ [12 j, 14 j]. | `FEED_TOO_LARGE`, `REFERENCE_WINDOW` |

Batas yang tersisa: trimming 5 return menahan satu sampai dua spike bersama, bukan
manipulasi sistematis banyak bar; sumber referensi tetap harus dipilih dan dipin
sebelum evaluasi. Penguatan ini dapat membuat lebih banyak sampel BLOCKED (fail-closed);
efeknya pada sampel privat VPS belum diuji ulang.

### V2.3 — preregistrasi F8 (sebelum tes sintetis)

Pertahankan seluruh veto V2.2, termasuk replay, Pearson 0,95, margin 0,10,
27 kandidat, minimal 100 pasangan informatif dan trimming lima per feed.
Tambahkan veto berikut untuk setiap duel pemenang Pearson terhadap pesaing.
Gunakan timestamp raw yang sama dengan return nonnol di ketiga seri (raw,
referensi pemenang dan referensi pesaing). Semua ambang inklusif.

- Pearson sebelum dan sesudah trimming bersama harus mencapai 0,95 dengan
  margin 0,10. Hapus union lima |return| terbesar dari masing-masing **tiga**
  seri (tie menurut waktu); kedua skor memakai baris tersisa yang identik,
  minimal 100. Pemeriksaan trimmed individual lama tetap berlaku.
- Spearman (Pearson atas midrank dengan ties) pemenang minimal 0,85 dengan
  margin minimal 0,10. Ranking membatasi pengaruh amplitudo.
- Minimal 80% arah return pemenang sesuai dengan raw, dengan keunggulan
  minimal 10 poin persentase. Setiap timestamp memiliki satu suara.
- Bagi window raw terdaftar menjadi empat bagian waktu berdurasi sama.
  Setiap bagian memerlukan 20 pasangan informatif bersama, Pearson
  pemenang minimal 0,80 dan margin minimal 0,10. Ini menguji kestabilan
  sepanjang hari termasuk saat observasi hilang.
- Batasi pangsa 10% observasi teratas (dibulatkan ke atas) terhadap jumlah
  absolut kontribusi kovarians pemenang pada 65%. Kontribusi adalah
  |(x-mean(x))*(y-mean(y))|. Nol varians atau bukti kurang menolak duel.

Ambang ini merupakan kebijakan diagnostik konservatif sintetis yang belum
dikalibrasi secara ekonomi. Satu veto cukup untuk menolak. Tidak ada
pemilihan kandidat pengganti setelah veto. Formal gate tetap BLOCKED.

Implementasi mempertahankan kelayakan semua kandidat setelah trim individual
dan batas Pearson pemenang. Pengurutan skor trimmed individual V2.2 diganti
oleh 26 duel dengan mask trim bersama. Alasan penolakan dan metrik sampai
veto pertama tersedia di comparisons. Angka influence adalah ukuran
konsentrasi, bukan probabilitas kesalahan. Data pasar tenang dengan banyak
ties, sesi pendek, atau gerakan aktual yang terkonsentrasi bisa ditolak.
Feed yang konsisten salah label atau diselaraskan secara artifisial di
sebagian besar hari tetap memerlukan verifikasi lineage independen.

### Audit akhir V2.3 (Claude, 4 Desember 2026) — perubahan non-material

Tidak ada ambang, kandidat, atau urutan veto yang diubah; keputusan PASS/tolak setiap
sampel tetap sama. Perubahan hanya label dan isi report:

- `INSUFFICIENT_TRIMMED_SUPPORT`: dipakai bila setelah trimming (individual atau duel
  bersama) tersisa < 100 baris informatif atau varians nol. Sebelumnya dilaporkan sebagai
  `OUTLIER_SENSITIVE`, sehingga kekurangan cakupan terlihat seperti veto statistik.
  `OUTLIER_SENSITIVE` kini hanya berarti r/margin trimmed di bawah ambang.
- `evidence_scope` dan `observed[].informative`: offset adalah verdict tingkat sampel.
  Baris observed adalah pasangan return pemenang; tiap duel dan trim hanya memakai sebagian,
  jadi `per_timestamp_proof=false`. `matching_clock_rules.coverage` mencatat jumlah
  timestamp informatif dan `evidence_level=SAMPLE`.
- `code.dependencies`: SHA-256 modul penentu hasil (`engines.exposure`,
  `domain.market_calendar`, `persistence.canonical`, `research.dev_dataset`) selain modul
  validator. CLI hanya mem-parse argumen; berkasnya dijaga release manifest.

Report yang dibuat sebelum perubahan ini tidak lolos `verify` pada HEAD baru (hash kode
berubah) dan harus dibuat ulang dari plan yang sama.


### Bukti final V2.3 sebelum integrasi staging

- HEAD audit baa9a7a10acc9fda187df3c3480676598df51698: 35/35 tes VPS, CI 47236909047 sukses. Replay 28 sampel privat: 9 PASS, 19 ditolak; reason INSUFFICIENT_TRIMMED_SUPPORT mengganti lima label lama. SHA laporan 96632cf4156ee1eaf059b2756efa964b7a2178cf25ad2df69790d8049a99cd38.
- Empat sampel XAU baru 11/12/17/18 Maret 2026 telah dipreregistrasi dan 4/4 PASS offset +2. Plan SHA 0a45c72d58e9cd6f6e9367dcd04b117f34c305f197a9f406226574c5c5b6f15c; report SHA 8bd9bbf78287c4f78fb96885a727580caf1d063b5b41ab5c6a48c35fd0fe8c8f.
- Gabungan XAU 12 sampel PASS, 3288 observed/3271 informative, UNIQUE EU standard +2/DST +3, tingkat SAMPLE, tidak proof per timestamp dan tidak extrapolation. EUR satu sampel PASS, AMBIGUOUS. Total 13/32; bukan hasil kelulusan keseluruhan dataset. Batas skala 50000 ppm adalah kebijakan diagnostik fixture, bukan bukti biaya/kualitas ekonomi. Data tahun 2024/awal 2025, semua tujuh simbol, tick/session/cost/manifest tetap BLOCKED.
- Rujukan [review Yura](https://github.com/alfaauliau-katarinaAI/Katarina-AI/pull/322#issuecomment-7397287640). Data mentah tetap privat; tidak ada perubahan kode/threshold dari audit terakhir, holdout atau order. Audit gabungan staging tidak mengesahkan A0 atau mengizinkan deploy.

## WP-A0-E2 — desain untuk persetujuan Yura

**Desain disetujui Yura pada revisi 3522ab5f untuk implementasi dan pengujian mock.** Keputusan yang diminta adalah persetujuan atas kontrak
engineering E2. Persetujuan atas interval UTC aktual merupakan keputusan lain.
Desain ini menempatkan bukti V2 sebagai pemeriksaan tambahan pada jalur
WP8c/WP8d. Semua pengujian implementasi awal memakai paket privat sintetis dan
mock broker. Metode V2.3 dan kriteria WP8c/WP8d tetap berlaku.

### Batas kepercayaan dan input

1. Operator menyediakan snapshot lokal read-only berisi plan, raw broker,
   referensi dan report V2.3. Plan pin diperoleh independen dari paket.
   Replay dengan historical_clock_v2.verify terhadap byte asli memeriksa
   scope, kedua source hash, blob bila dipin, versi, hash kode/dependensi,
   diagnostic PASS, hasil dan hash report. Review claim di dalam report
   tidak membuktikan identitas. Hasil agregat tetap pada level sampel.
2. Usulan otentikasi offline memakai commit Git bertanda tangan SSH yang
   memuat record JSON canonical. Trust store lokal read-only disediakan
   terpisah oleh Owner, dengan identitas, fingerprint public key dan peran
   reviewer independen serta otoritas gerbang formal. Verifikasi signature
   dengan allowed signers terpin, cocokkan principal dan fingerprint,
   pin commit penuh serta path/blob record. Caller/paket tidak boleh
   menentukan trust root. Kedua keputusan perlu signature dengan peran
   dan identitas berbeda. Konfigurasi hilang atau revoked menutup gerbang.
3. Record review mengikat identitas reviewer, keputusan APPROVED, versi
   skema/metode, digest plan/report/input/dependensi dan tujuan riset.
   Record formal mengikat digest record review, bukti interval independen
   (misalnya dokumen broker berprovenance terverifikasi dengan batas berlaku
   dan resolusi), digest bukti WP8c/d, server, simbol persis, timeframe M5,
   satu offset integer dan batas UTC [start,end). Catat waktu penerbitan,
   expiry, ID kebijakan dan pin keputusan aktif dari snapshot trust Owner.
   Baca artefak bukti interval dan periksa pin; otoritas formal bertanggung
   jawab memverifikasi makna dan kecukupan bukti itu untuk seluruh interval.
   Sebuah approval atas grafik korelasi atau daftar timestamp observed
   saja selalu tidak cukup. Semua hash record memakai canonical_json_bytes
   dan SHA-256 existing; gunakan DEV_CUTOFF_UTC dan market_calendar existing.
4. Threat model meliputi report/plan/raw substitusi, penandatangan yang
   mendeklarasikan dirinya sendiri, replay keputusan dicabut/kedaluwarsa,
   perubahan versi/dependensi, server/symbol alias, konflik DST atau
   timeframe dan penyisipan scope tanpa bukti. Waktu verifikasi dan snapshot
   trust harus berasal dari lingkungan verifier. Kompromi key/principal,
   clock host atau trust store di luar pembuktian statistik dan perlu
   ditangani Owner. Trust material/arsip asli berada di luar Git publik.

### Kontrak konsumsi exporter

Gunakan satu implementasi protokol
`verified_historical_bar_shift(symbol, timeframe, start, end)` yang sudah ada.
Jalur legacy menggunakan adapter WP8c/d existing. Untuk mode V2 yang dipilih
eksplisit, verifikasi paket + kedua record terlebih dahulu; bungkus adapter
existing sebagai pemeriksaan konjungtif. Sumber server harus berasal dari
identitas broker/offline manifest terautentikasi yang diperiksa terhadap plan,
kedua record dan permintaan. Untuk setiap permintaan:

- Require exact server/symbol/M5, waktu UTC aware, start < end <= cutoff,
  seluruh [start,end) dan waktu tutup bar di satu segmen formal yang berlaku.
  Segmen harus tertaut ke sampel replay dalam scope dan offsetnya sesuai.
  Coverage menyeluruh berasal dari bukti interval independen. Jangan membangun
  interval dari min/max sampel, aturan EU/US atau mengisi celah antarsampel.
- Tolak segmen ambigu, overlap, gap, batas perubahan offset dan permintaan
  yang melintasi segmen. Proof WP8c/d untuk chunk persis yang sama juga harus
  verified dan menyatakan offset yang sama. Mode V2 tidak fallback ke legacy
  bila gagal. M15/H1/H4/tick ditolak dalam mode V2; jalur ekspor multi-frame
  existing tidak boleh membekukan dataset parsial sebagai sukses. Panggilan
  M5 terisolasi untuk tes memakai stream existing, tanpa pipeline kedua.
- Sukses mengembalikan verified, shift_hours, INDEPENDENT_UTC dan source_sha256
  atas receipt gabungan canonical yang menyimpan referensi ke semua digest,
  scope, interval, offset dan keputusan. Persist receipt privat di samping
  manifest agar verifier independen dapat menelusuri ulang rantai bukti.
  Gagal mengembalikan verified=false dan reason terstruktur atau ValidationError
  sebelum query/data write. Jangan menerbitkan proof dari boolean caller.
- Verifikasi snapshot immutable sekali per paket untuk membatasi CPU/RAM;
  recheck scope, waktu berlaku, snapshot revokasi dan WP8c/d tiap permintaan.
  Perubahan pin atau trust snapshot membatalkan cache. Baca berbatas sebelum
  parse; verifikasi dan konsumsi byte yang sama untuk mencegah TOCTOU.

### Kriteria acceptance untuk implementasi setelah persetujuan

Mock positif memerlukan kedua record sintetis yang ditandatangani trusted test
keys independen, bukti interval persis, identitas sumber cocok, replay V2.3
dan WP8c/d yang setuju. Check receipt dan hash reproducible pada as-of serta
snapshot trust identik. Uji negatif wajib mencakup setiap substitusi di rantai
hash, signature/key/role salah, satu identitas memegang kedua keputusan,
record pending/expired/revoked, dependency drift, source/server/symbol/timeframe
salah, offset conflict, hanya sampel PASS, gap, segmen tumpang tindih, DST,
permintaan di luar cakupan, cutoff, tick/M15/H1/H4 dan kegagalan WP8c/d.
Assert nol query broker ketika pemeriksaan awal gagal, tidak ada frozen manifest
parsial, regresi WP8c/d/WP13 dan F1–F8 tetap lulus. Hasil sintetis tidak
menerbitkan approval formal atau meluluskan dataset nyata.

### Kontrak file dan pemakaian offline

Composition root operator memasok direktori trust privat terpisah yang
read-only bagi proses dan menggunakan checkout verifier immutable. active.json
berisi id kebijakan serta objek review dan formal, masing-masing dengan
commit penuh aktif, principal dan fingerprint SSH SHA256. allowed_signers
adalah pemetaan OpenSSH. decisions adalah repository Git lokal yang
dikelola Owner. Commit tiap peran menandatangani blob review.json atau
formal.json dengan serialisasi canonical_json_bytes persis (tanpa newline).
Perbarui snapshot aktif secara atomik untuk pencabutan/rotasi. Replay memakai
waktu sistem UTC tepercaya. Kunci dan kebijakan produksi perlu disediakan
dan dikelola oleh pihak berwenang sebelum penggunaan nyata.

Paket privat berisi plan.json, report.json, broker.json, reference.json dan
interval.evidence. Review memuat schema=1, role, principal, policy,
purpose=A0_M5_DEVELOPMENT, decision=APPROVED, issued, expires, plan_sha256
dan report_sha256. Record formal memiliki field umum yang sama, ditambah
review_sha256, wp8_sha256, interval_sha256, server, symbol, timeframe,
offset, start_utc, end_utc. Satu record formal menyatakan satu interval
kontigu; otoritas bertanggung jawab atas validitas bukti independen di
seluruh interval itu. Contoh lengkap yang membuat key uji ephemeral,
menandatangani keputusan, melakukan replay, dan mengekspor sampel ada di
[tes integrasi](../../tests/integration/test_historical_clock_proof.py).

HistoricalClockProofAdapter(broker, trusted_root=..., packet=..., wp8_report=...)
memverifikasi paket. export_m5_sample(out, start, end) menggunakan writer
WP8a untuk membekukan artefak khusus sample-manifest.json beserta receipt.
Loader dataset lengkap memerlukan manifest.json WP8a. CLI legacy tetap
menggunakan WP8c/d dan pemeriksaan terminal riset existing.

### Akuisisi development dan recovery

Flag --resume pada exporter WP8a mengaktifkan checkpoint SQLite privat
per chunk. Gunakan sejak percobaan pertama dan gunakan output serta plan
yang sama saat restart. Lock penulis dilepas OS setelah crash. Kuota database
768 MiB, cadangan disk 2 GiB + 8 MiB, batch 1–7 hari, serial satu kueri aktif,
maksimum payload checkpoint 8 MiB dan manifest 16 MiB. Replay memeriksa ulang
server, metadata, proof chunk, digest payload dan partisi interval sebelum
manifest final diterbitkan. Arsip yang terputus dibangun ulang dari awal
dengan chunk yang sudah dikomit; respons tanpa histori tetap tercatat sebagai
gap. Direktori checkpoint wajib privat dan tepercaya: hash lokal mendeteksi
kerusakan, sedangkan penggantian DB beserta seluruh digest memerlukan
pengamanan filesystem dan backup independen. Untuk freeze resmi, pin SHA
manifest akhir di luar direktori dataset. Loader tick riset membatasi satu
shard eager sampai 500.000 tick dan 128 MiB serta memeriksa digest byte CSV
yang benar-benar diparse. Bukti clock tick, sesi dan biaya menggunakan
kontrak tick/WP14 existing dan memerlukan sumber independen.

### R3/N1 — kontrak sebelum regresi

Schema 2 menyimpan OHLC native MT5, epoch open server asli, UTC open/close,
timeframe, serta proof untuk interval bersangkutan. Satu candle lengkap
memerlukan (UTC open + shift) pada grid timeframe server dan close eksklusif
di dalam satu interval terbukti, termasuk pada cutoff. Exporter memotong
kueri ke candle lengkap; sisa interval, sesi kosong dan batas DST menjadi
gap eksplisit. Boundary hint hanya membatasi permintaan proof; offset berasal
dari verifikasi simbol/timeframe/interval. Checkpoint mengikat versi dan grid.

Konsumsi formal (stream, eager, simulator dan replay) memerlukan pin eksternal
SHA-256 atas byte persis manifest.json dari channel independen Owner. Pin
diperiksa sebelum parse, kemudian digest internal, proof, partisi gap dan hash
arsip diperiksa. Schema 1 memerlukan ekspor ulang dari raw terverifikasi.
Fixture sintetis menerbitkan pin uji sendiri. Simpan pin freeze di ledger
terpisah; sidecar yang ikut dikirim dengan dataset tidak menetapkan trust.

Provider shift per interval menyatakan raw_exclusions, daftar interval epoch
server [awal,akhir) yang ambigu termasuk alias dari luar rentang permintaan.
Daftar kosong mengesahkan keunikan mapping untuk scope itu. Exporter dan
loader juga mendeteksi overlap dari segmen yang diberikan. Candle yang
menyentuh fold dibuang. WP8c memiliki resolusi tanggal pada hari transisi;
hari transisi tersebut dikecualikan. Untuk M15/H1/H4, wrapper WP8c meminta
bukti native terpisah yang cocok pada simbol, timeframe dan offset. MT5 tanpa
provider ini diblokir. E2 tetap hanya M5.

CLI export mencetak manifest_file_sha256 untuk dipin oleh otoritas eksternal.
Berikan nilai tepercaya sebagai --manifest-sha256 ke simulate_setups,
replay_technical_signals atau check_stage0_health --audit --dataset.
Untuk load_dev_dataset dan iter_dev_bars gunakan keyword manifest_pin.
Digest manifest_sha256 internal tetap mengikat body sebelum field digest
ditambahkan. Arsip lama harus diekspor ulang; mengganti nomor schema saja
tidak menyediakan epoch raw dan bukti timeframe yang diperlukan.
