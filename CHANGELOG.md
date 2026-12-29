# Perubahan material Katarina AI

## 2026-12-29 - Perapian struktur dan satu jalur menuju Katarina agentic

- Hanya dokumen: ringkas CLAUDE/MEETING, satu antrean A0–A5 serial, status #322/pilot 250k terbaru, aturan Owner dari `## Prinsip utama` ke akhir ROADMAP tidak berubah. Substansi runtime, policy, risk, promotion lock, manifest, data dan test tidak diubah.
- Pindahkan audit MT5 universal ke `docs/maintenance/MT5_UNIVERSAL_DEPLOYMENT_AUDIT.md` dengan blob yang sama; hapus handoff integrasi usang dan laporan cleanup PR sekali pakai dari working tree (riwayat [pinned](https://github.com/alfaauliau-katarinaAI/Katarina-AI/blob/258bbcddf20728689b08974b83131f73cc13a2ae/docs)). P0 account-switch/EA lifecycle dan acceptance tetap terbuka. Tidak ada deployment.
- VPS: 935 file/111 direktori ekstrak duplikat source lama dihapus setelah verifikasi byte/hash dengan ZIP 935/935 yang dipertahankan. 32 log installer dipindahkan dan diverifikasi hash. Observer WAITING, 0 kegagalan/order, checkout produksi tidak berubah. #262 adalah antrean aktif.

## 2026-12-04 - Audit R3/N1 (Claude): arsip dev diparse dari handle yang sama dengan yang di-hash

- `dev_dataset._iter_archive` dulu meng-hash arsip lalu membukanya ulang lewat path; file yang ditukar (rename) atau ditulis ulang setelah hash, berukuran sama, diparse dengan harga berbeda walaupun pin manifest benar. Kini satu handle dipakai untuk hash awal dan parse, dan byte yang benar-benar diparse di-hash ulang sebelum iterator selesai (`development_file_hash_mismatch`).
- Tes regresi swap/rewrite dan penolakan schema 1 di `tests/integration/test_a0_qa_regressions.py`. Tidak ada perubahan kontrak, threshold, observer, Risk Governor atau promotion lock.

## 2026-12-04 - Audit akhir engineering A0 (Claude): verifier SSH terisolasi dan recheck sebelum publish

- `historical_clock_proof._signed_record` menjalankan Git tanpa konfigurasi global/sistem dan tanpa variabel `GIT_*`, dengan `gpg.ssh.program=ssh-keygen` terpin. Sebelumnya konfigurasi ambient (mis. `GIT_CONFIG_GLOBAL` atau `GIT_CONFIG_COUNT`) dapat memilih program verifikasi yang melaporkan status `G` palsu untuk commit yang ditandatangani kunci tak dipercaya.
- `dev_dataset._freeze` menerima `before_publish`: sample A0 memeriksa ulang trust snapshot, expiry, server dan WP8 tepat sebelum `sample-manifest.json` terlihat; ekspor `--resume` memeriksa ulang server. Sebelumnya pencabutan setelah chunk terakhir tetap menerbitkan manifest.
- Tes regresi `tests/integration/test_a0_qa_regressions.py`; harness tes proof menandatangani dengan `ssh-keygen` eksplisit agar hermetik. Tidak ada perubahan kontrak, threshold, trust model, observer, Risk Governor atau promotion lock.

## 2026-12-04 - Audit gabungan A0 (Claude): exporter dev menolak bar di luar rentang chunk

- Akar masalah A0-D2: `common.ini` terminal MT5 VPS `MaxBars=100000`; `copy_rates_range` hanya melayani ~100.000 bar M5 terakhir per simbol dan menjawab permintaan sebelum jendela itu dengan satu bar tertua yang tersimpan (XAU 2025-07-08, EUR/GBP 2025-07-31). File history lokal 2024 tetap ada (`2024.hcc`). Bukan bukti histori broker 2024 hilang.
- `research/dev_dataset._bar_stream` kini membuang baris yang jatuh di luar chunk yang diminta (setelah cek holdout) dan mencatat gap `BROKER_RETURNED_OUT_OF_RANGE`. Sebelumnya bar itu dikonversi memakai shift jam chunk lain; lintas DST menghasilkan error menyesatkan `development_bar_time_unaligned`. Tes regresi `test_dev_dataset_out_of_range.py`. Tidak ada perubahan threshold, observer, Risk Governor atau promotion lock.

## 2026-12-04 - Integrasi staging A0 untuk audit gabungan

- Konsolidasi #319, #320, #321, #322 ke satu paket audit; tidak merge main, deploy, atau mengubah aturan Owner. Semua riwayat asal dipertahankan.
- Historical Clock Validator V2.3: F1-F8 sudah diaudit; commit baa9a7a1, 35/35 tes VPS, CI 47236909047. Replay final 9/28; empat XAU tambahan 4/4 PASS. Gabungan 13/32 diagnostik (XAU 12, EUR 1); XAU UNIQUE EU +2/+3 hanya untuk sampel M5 teramati, EUR AMBIGUOUS. Formal UTC, data, tick, sesi, biaya dan backtest tetap BLOCKED.
- Antrean integrasi serial dan audit sekali pada paket final mengikuti #262. Tidak mengubah algoritma atau threshold; sumber private tetap di VPS.

## 2026-12-04 - A0 Historical Clock Validator V2 specification

- Proposal review V2 cross-feed with explicit raw range rejection, reference lineage, fixed correlation diagnostics, scope and no extrapolation. Evidence 2025 three late-date PASS and four older queries rejected; formal clock and dataset gates remain BLOCKED. No source/runtime changes, no orders.

## 2026-12-04 — Roadmap Agentic Trading (mandat Owner)

- Konsolidasikan antrean menjadi A0–A5, satu jalur agentic dari data trust, Time Machine, scanner, decision/risk, riset mandiri sampai kalibrasi dan trading terkendali. Bagian aturan tetap Owner dan prasyarat akun riil dipertahankan byte-for-byte secara teks; detail WP lama tersedia pada revisi Git yang ditautkan di ROADMAP.
- Sinkronkan CLAUDE dan PROJECT_STATUS dengan bukti #255/#262: XAU 20/20 dan EURUSD 5/5 diagnostik, prototipe probabilitas sintetis 9/9 serta 10.000 jalur. Belum ada kelulusan formal V2, kalibrasi nyata, perubahan kode produksi, order, promosi atau otorisasi baru. PR #319 menjadi dependensi closeout, bukan waiver review.

## 2026-12-03 — Penutupan formal Tahap 1

- #318 squash-merged `52a721787891487af6f87238473521229da4a1f3` 17:52 WIB; review teknis Claude pada `d940bed6` PASS, CI pra-merge 47086685067 dan pasca-merge 47090432320 PASS. Owner menyetujui pengecualian approval akun berbeda khusus #318 (komentar 7375898728). Tahap 1 alat validasi resmi PASS 4/4; Level 0 dan LIVE OFF tetap.
- Branch #317 `07c43d04297f04778452e5c60efd84dd2e61a82c`: seluruh perubahan roadmap terintegrasi melalui #318; didaftarkan untuk guarded cleanup, belum diklaim terhapus. #255 tetap DATA_BLOCKED.

## 2026-12-03 — Tahap 0 PASS (bukti operasional)

- Validasi resmi VPS 07:30 WIB: 9/9, streak 10/10, 98,0658% (22.106/22.542), 105.315 rekonsiliasi cocok, 0 order. [Laporan](docs/maintenance/STAGE0_COMPLETION_20261203.md).
- Konsolidasi prioritas Time Machine dan empat modul dari #317 ke #318; PROJECT_STATUS menjadi satu snapshot terkini, status lama dipertahankan di Git, tabel Stage 0 dan handoff diselaraskan.
- Audit 996 berkas baseline `05459b6`: duplikat blob nonkosong hanya 2 tombstone pengaman dan 9 file inisialisasi paket/tes; keduanya dilindungi. Tidak ada penghapusan source tanpa bukti dependensi.
- Acceptance teknis Stage 1: 32/32 tes VPS dan 4/4 kriteria, fixture deterministik dengan hash identik; [bukti](docs/research/STAGE1_ACCEPTANCE_20261203.md), formal review/Owner pending.
- Dokumentasi saja; tidak mengubah runtime, cutoff, threshold, otorisasi, atau gerbang promosi.

## 2026-11-13 — Satu tubuh: executor universal MT5 + riset adaptif + probe sesi masuk `main`

- Keputusan Owner U1–U5 (13 Nov 02:23–02:27 WIB): kemampuan penuh LIVE/DEMO di software, arsitektur EA executor disetujui, P-0001 disahkan untuk software executor saja, uji terminal setelah Stage 0, uji strategi diinginkan.
- Executor universal (#309, kandidat Codex + audit Claude): otorisasi per akun (mode/login/server/strategi/batas/kedaluwarsa), ledger per identitas, rekonsiliasi berhenti saat identitas berubah, kill switch sebelum `order_send`. Audit Claude: 2 tes Windows diperbaiki, observer tetap terikat login/server (A3). P0 terbuka.
- #306 limiter riset adaptif (RAM/CPU/disk) dan #310 (dari draft #305) probe MQL5 sesi broker baca-saja digabung.
- Tidak ada akun/strategi diaktifkan; `execution_authorizations: []`.

## 2026-11-12 — Indeks cache berita (tindak lanjut RH-015, siklus lambat saat cache dingin)

- `ContextStore` membuat `snapshots_source_fetched (source, fetched)` dan `snapshots_source_id (source, id)`; `_schema` artikel membuat `contextual_market_articles_published`. Bukti VPS 12 Nov (`mode=ro`): kueri `latest` per siklus masih `SCAN snapshots` + `TEMP B-TREE` pada DB 327 MB; dengan indeks menjadi `SEARCH ... USING INDEX`.
- Hanya struktur pencarian; tidak ada baris ledger/berita yang diubah (dijaga tes). Indeks dibuat sekali saat observer start sesudah deploy.

## 2026-11-10 — K3: persiapan uji reboot WP6 (tanpa reboot, tanpa autologon)

- `operations/post_reboot.py` + `scripts/ai/wp6_reboot_check.py`: `baseline` sebelum reboot (hash task/launcher, proses, ledger baca-saja, backup SQLite online opsional dengan `integrity_check` pada salinan). `check` setelah reboot memberi `READY_AFTER_REBOOT` hanya bila boot lebih baru dari baseline, satu rantai observer + satu MT5 di sesi interaktif yang sama, siklus OK ber-jam ≤ 20 menit, jeda reboot terlihat tanpa backfill, `quick_check=ok` dan 0 order. Selain itu `NOT_READY`/`NOT_TESTED`.
- Rantai redirector venv Python 3.12 (`Scripts\python.exe` → `python312`) dihitung satu instance (bukti VPS 10 Nov).
- Verdict preflight konfigurasi diganti `READY_AFTER_REBOOT` → `READY_FOR_REBOOT_TEST` agar tidak mengklaim hasil reboot.
- `docs/operations/WP6_OBSERVER_STARTUP.md`: audit K3, evaluasi autologon (Sysinternals LSA direkomendasikan, `DefaultPassword` ditolak, sesi 0 `BLOCKED_EVIDENCE`), prosedur uji, rollback. VPS tidak diubah. LIVE tetap OFF.

## 2026-11-10 — K1: simulator tick replay enam kandidat XAUUSD.vx (offline, research-only)

- Paket baru `src/katarina/research/tick_replay/` (kontrak input, candle BID, struktur pivot/BOS/zona/breakout, engine `TickReplay`, loader CSV+manifest) mengikuti D10-K1..K27. BUY masuk ASK/keluar BID, SELL masuk BID/keluar ASK, fill hanya pada tick sesudah candle sinyal tutup, urutan milidetik tak terbukti → `BLOCKED_INTRABAR_ORDER`, tanpa fallback OHLC.
- CLI `scripts/research/replay_six_candidates.py`: tanpa `--owner-approval-ref` hanya memvalidasi input; output ledger + hitungan event, tanpa metrik profit.
- 47 tes T01–T12 dengan fixture sintetis (teknis saja). Manifest +6 entri, MATCH 323. Dokumen: `docs/research/TICK_REPLAY_SIMULATOR.md`.
- Belum ada backtest; data tick, sesi resmi dan biaya ber-hash masih blocker. LIVE tetap OFF.

## 2026-11-10 — Perampingan lanjutan: website yatim, topik MEETING selesai, sisa folder VPS

- Hapus `website/market-news.js` dan `market-news.json`: tidak dimuat halaman mana pun sejak 11 Okt (digantikan `pulse.js`). Izin Owner.
- `ROADMAP_DISCUSSION.md`: D3, D5 dan D6 dipindah dari agenda ke "Keputusan terakhir".
- VPS: 5 worktree review, 6 entri worktree basi, 3 clone lama dan 4 folder kosong dibersihkan. Commit dan perubahan yang belum di-commit diamankan dulu dalam bundle/patch terverifikasi di `C:\Katarina\backups\vps-cleanup-20261110`. Rincian di `docs/maintenance/CODEBASE_AUDIT_20261110.md` §7. LIVE tetap OFF.

## 2026-11-10 — D9: jendela jeda harian Tahap 0 −15/+60 prospektif (keputusan Owner)

- `observation_ledger.py`: `ROLLOVER_D9_DECIDED_UTC`, `ROLLOVER_D9_EFFECTIVE_UTC = "2026-11-11T00:00:00+00:00"`, `ROLLOVER_D9_AFTER_MINUTES = 60`. `stage0_session_open` mengecualikan 17:00 New York −15/+60 sejak saat itu; sebelumnya D8 (−15/+30) identik.
- `data_health.py`: laporan memuat `rollover_d9_effective_utc` dan `session_rule` diperbarui.
- Tes: D9 prospektif (identik sampai 1 µs sebelum efektif), batas musim dingin 21:45–23:00 UTC, musim panas 20:45–22:00 UTC, tanggal efektif tanpa zona ditolak.
- RH-015: merge #297/#295, 10 branch dihapus, deploy `e954c7a0`, insiden handle DC. Awal hitungan, ambang 98 % dan ledger tidak diubah. LIVE tetap OFF.

## 2026-11-10 — Audit dan perapian codebase (perintah Owner, baseline `12cdda69`)

- Hapus 15 import tak terpakai (3 `src/`, `katarina_pc.py`, 11 tes); `data_health.py` mengimpor `Path` yang dipakai di anotasi `audit()` (F821). Tanpa perubahan perilaku.
- Manifest: hanya 3 entri yang berubah diperbarui (`data_health`, `observation_ledger`, `symbol_playbooks`), MATCH 317. `RUNTIME_MODULE_MAP.md` dibuat ulang (C=19, termasuk `broker_sessions` D9).
- `docs/maintenance/superseded-branches.json`: 10 branch PR tertutup yang terbukti terintegrasi atau sengaja ditolak didaftarkan untuk workflow guarded cleanup.
- Laporan: `docs/maintenance/CODEBASE_AUDIT_20261110.md`. LIVE tetap OFF.

## 2026-11-10 — D9: cegah pengurangan simbol wajib melalui file jadwal

- Pratinjau mengikat scope ke `config/observer_universe.json`, bukan daftar simbol
  dalam input jadwal. Kekurangan/kelebihan simbol menghasilkan UNVERIFIED dan exit 2.
- Laporan mencatat hash universe dan perbedaan scope; output tidak boleh menimpa
  konfigurasi universe. API mewajibkan daftar simbol independen dari schedule.
- Reproduksi menunjukkan schedule yang dipersempit sebelumnya menyembunyikan quote
  XAU/NAS yang hilang. Empat tes regresi baru menutup celah ini. Aturan resmi tetap D8.

## 2026-11-09 — D9: evaluator sesi per simbol dan pratinjau read-only (belum aktif)

- `broker_sessions.py` memisahkan quote/trade, tanggal broker, batas sesi dan bukti offset UTC
  per rentang. Identitas, validitas, DST/hari libur yang tidak terbukti tetap UNVERIFIED.
- `preview_broker_sessions.py` membaca ledger dalam satu transaksi read-only; menunjukkan
  quote yang tetap wajib tersedia ketika CFD tutup, tanpa mengubah hasil/cutoff resmi D8.
- Bukti GUI broker 7 simbol, contoh input yang belum mengesahkan tanggal, tes sintetis dan
  batas integrasi ada di `docs/maintenance/D9_SYMBOL_SESSION_PREVIEW_20261109.md`.
  Tidak ada aktivasi, perubahan risk/promotion, merge atau deployment.
- Fixture integrasi menutup koneksi SQLite secara eksplisit setelah transaksi; CI Windows
  pertama menemukan `WinError 32` saat cleanup. Tes referensi kuat mendeteksi kebocoran
  yang sama di Linux tanpa bergantung pada garbage collection atau menambah skip.

## 2026-11-04 — Uji putus-sambung formal #2–#3, peta sesi broker, agenda D9 (dokumen)

- Uji `KILL_TERMINAL_MID_CYCLE` (17 s) dan `KILL_TERMINAL` (55 s) lolos; `reconnect_recoveries` 3/3 uji formal (RH-014).
- `docs/maintenance/MT5_SESSION_MAP_20261104.md`: jeda quote per simbol dari arsip tick Tahap 0. Jeda XAU/NAS 65/63 menit tidak tertutup jendela D8 −15/+30 → agenda D9 di MEETING. Hanya dokumen; LIVE tetap OFF.

## 2026-11-04 — RH-014: deploy `main` ke VPS, WP6 task, uji putus-sambung formal #1 (dokumen)

- VPS `fd6cff16` → `ee572571` → `82d93ef2` (backup terverifikasi, manifest MATCH 315, smoke `LIVE_FEED_CLOCK_VERIFIED`, 0 order). Task WP6 diterapkan (autologon masih menunggu Owner). Sidecar Stage 0 memakai checker terkini. Uji `KILL_TERMINAL` formal #1 pulih dalam 46 s. Penyimpangan urutan gate (deploy sebelum CI push `main` selesai, tree identik dengan HEAD yang hijau) dicatat. Hanya dokumen; LIVE tetap OFF.

## 2026-11-04 — WP6: skrip apply kompatibel PowerShell 4 (ditemukan saat deploy)

- Saat deploy `ee572571`, `wp6_apply_observer_startup.ps1 -Apply` gagal di VPS (Windows Server 2012 R2, PowerShell 4.0) karena `[IO.MemoryStream]::new()` dan `Get-FileHash -InputStream` hanya ada di PowerShell 5. Skrip berhenti sebelum mengubah task (fail-closed). Hash kini dihitung dengan `SHA256.Create().ComputeHash`.
- Tes `PowerShell4CompatibilityTests` (RED sebelum perbaikan) melarang sintaks khusus PS5 di `ops/windows/*.ps1`; tes parse CI Windows (PS5) tidak menangkapnya. LIVE tetap OFF.

## 2026-11-04 — D8: rollover WP15 aktif prospektif, hitungan Tahap 0 dari deploy WP13 (keputusan Owner)

- `observation_ledger.py`:
  - `ROLLOVER_RULE_EFFECTIVE_UTC = "2026-11-05T00:00:00+00:00"`. Mulai saat itu jendela 17:00 New York −15/+30 menit (DST-aware) dikecualikan; sebelum itu perilaku identik dengan aturan lama;
  - `ROLLOVER_RULE_DECIDED_UTC` dicatat;
  - `STAGE0_COUNT_SINCE_UTC = "2026-11-03T15:18:14+00:00"` ditambahkan.
- `check_stage0_health.py --since official` membaca konstanta itu.
- Tiga tes yang sebelumnya mengunci status "nonaktif" kini mengunci keputusan Owner dan sifat prospektifnya (efektif > waktu keputusan; riwayat sebelum efektif identik).
- Sidecar harian `ops/windows/run-stage0-health-since-wp12.ps1` kini memakai checker `C:\Katarina\code`, `--since official`, dan breakdown harian; sebelumnya memakai checkout lama `b3fd2e6`.
- Ambang, denominator, dan data ledger tidak diubah. LIVE tetap OFF.

## 2026-11-04 — E2: dokumentasi penutup gate, Stage 0 dan WP6

- RH-013 (`docs/REPAIR_HISTORY.md`): gate KAT-CG aktif, bukti CI negatif, bukti cleanup, tiga bug yang ditemukan. `CODING_GATE.md` mencatat status `GATE_ACTIVE_VERIFIED` / `AUTO_CLEANUP_SAFE_VERIFIED`. `PROJECT_STATUS.md`: banner, baris codebase/reboot, blocker P1/P2. Tanpa perubahan kode; LIVE tetap OFF.

## 2026-11-04 — ERR-TEST / STAGE1-PREFLIGHT: tes kode P0 dan leakage guard

- `tests/unit/adapters/test_p0_reason_codes_production_path.py`: 15 kode P0 pada jalur observer canonical kini diuji secara literal, yaitu jam broker, universe, identitas dengan pesan rahasia dibuang, read lokal, cloud tanpa URL, dan fallback offline dengan retry terbatas serta 0 order.
- `tests/unit/research/test_validation_guard_codes.py`: alasan leakage guard Tahap 1 `DUPLICATE_OR_EMPTY_ID`, `INVALID_PRICES` dan `OVERLAPPING_POSITION`, yang sebelumnya tanpa tes, ditambah `CROSSES_PERIOD_END` di batas dev/holdout. Tanpa perubahan source; LIVE tetap OFF.

## 2026-11-04 — WP6-PREFLIGHT: kesiapan observer setelah reboot (belum diterapkan)

- Launcher produksi `run-observer.ps1` kini diversikan di `ops/windows/` (commit baseline byte-identik dengan VPS). Commit berikutnya menangani `AbandonedMutexException` supaya launcher yang mati saat reboot tidak membuat start pertama gagal.
- `src/katarina/intelligence/operations/startup_task.py` + `scripts/ai/wp6_startup_preflight.py` (baca-saja; `--live` di Windows): menilai task XML, launcher dan status autologon dengan reason code `WP6_*` dan verdict `READY_AFTER_REBOOT`/`NOT_READY`/`BLOCKED_EVIDENCE`. Produksi hari ini: NOT_READY (`WP6_NO_AUTOLOGON`).
- Usulan definisi task `ops/windows/observer-task.autologon.xml` dan `ops/windows/wp6_apply_observer_startup.ps1`: dry-run default; dengan `-Apply` melakukan backup + hash, mendaftarkan task, memverifikasi, dan memulihkan bila gagal; tersedia `-Rollback`. Panduan: `docs/operations/WP6_OBSERVER_STARTUP.md`. Task aktif dan VPS tidak diubah; LIVE tetap OFF.

## 2026-11-04 — S0: breakdown kegagalan Tahap 0 (diagnostik, read-only)

- Modul baru `src/katarina/intelligence/operations/stage0_breakdown.py` dan opsi `check_stage0_health.py --breakdown`: kegagalan siklus dipecah menurut hari, jam UTC, simbol yang tanpa quote, dan fase pasar DST-aware (`DAILY_BREAK_NY17` = 17:00 New York −15/+60 menit, `WEEK_EDGE`, `SESSION`). Tampilan aturan sesi alternatif berlabel `diagnostic_only`, dengan `official_verdict_effect` = `NONE`.
- Data VPS 28 Okt–4 Nov: 192/200 kegagalan berada dalam jeda harian 17:00 NY. Rinciannya di `docs/maintenance/STAGE0_FAILURE_INVESTIGATION_20261104.md` dan keputusan Owner di D8. Kriteria, cutoff, denominator dan data ledger tidak diubah. LIVE tetap OFF.
- `runtime_import_map.py`: nama modul bertitik yang disimpan sebagai data oleh alat analisis (`runtime_import_map`, `reason_code_index`, `safe_cleanup`, `code_change_gate`) tidak lagi dihitung sebagai edge; path skrip yang dijalankan tetap dihitung. Sebelumnya `katarina.entrypoints`/`ports` tampak terpakai (D=0 setelah G1), dan lima modul persepsi tampak dipakai script. Tes regresi RED pada kode lama, GREEN sesudah perbaikan.

## 2026-11-04 — G1: coding gate KAT-CG-00..05 dan safe cleanup (mandat Owner #278 §6)

- `scripts/governance/code_change_gate.py`: gate bertahap fail-fast. Isinya baseline/diff/konflik; AST+JSON file:line + `audit_dependency_links` + `audit_repo_hygiene`; suite tes; promotion gate + Constitution Guard + manifest `MATCH`; CI Body/Ubuntu/Windows per SHA; preflight deploy dari receipt tanpa akses VPS. Ledger fingerprint menghentikan error berulang setelah satu upaya perbaikan (`REPEATED_FAILURE_NEEDS_ROOT_CAUSE`, exit 3) sampai akar masalah + tes reproduksi dicatat.
- `scripts/governance/safe_cleanup.py`: `--check`/`--dry-run` (default) dan `--apply-safe`, yang hanya menghapus cache/laporan build tak terlacak dari allowlist. Ditolak: symlink/junction, path escape, state/backups/private/logs/docs/governance, SQLite/WAL, `main`, checkout produksi, worktree yang berubah. Source terlacak hanya dilaporkan (`DELETE_CANDIDATE`/`PROTECTED_KEEP`).
- `katarina-body-ci.yml`: langkah KAT-CG-00/01 (menggantikan compileall + dependency step), cleanup `--check`, KAT-CG-02 = langkah regression yang ada, KAT-CG-03 (menggantikan Constitution/promotion step; **manifest `MATCH` kini diwajibkan CI**), job agregat `KAT-CG-04 CI gate`. Tanpa `schedule:`. Hook opsional `ops/git-hooks/pre-commit`.
- Bug ditemukan saat tes negatif: `safe_cleanup` crash di folder non-root worktree, kini fail-closed `NOT_A_GIT_WORKTREE_ROOT`. Panduan: `docs/maintenance/CODING_GATE.md`. Tanpa perubahan logika trading; LIVE tetap OFF.

## 2026-11-04 — perapian E1: gate akhir dan status codebase

- Dokumen canonical diperbarui: RH-012 (`docs/REPAIR_HISTORY.md`), baris codebase/PR/blocker di `docs/PROJECT_STATUS.md`, ledger E1 (gate, inventaris VPS/branch, keputusan `CODEBASE_CLEAN_BUT_STAGE_GATE_BLOCKED`), peta modul dibuat ulang. Tanpa perubahan kode; LIVE tetap OFF.

## 2026-11-03 — perapian D1: indeks reason code untuk penelusuran error

- Alat baru `scripts/governance/reason_code_index.py` + hasil `docs/maintenance/REASON_CODE_INDEX.md`: setiap reason code (540; P0 101/P1 229/P2 210) dipetakan ke `file:line` sumber dan tes yang menyebutnya; `--find KODE` untuk satu kode, termasuk keluarga dinamis `PREFIX_*`. Kode protokol beku hanya ditampilkan.
- Tes jam live: `LIVE_FEED_CLOCK_VERIFIED` dan `CLOCK_BROKER_IDENTITY_MISSING` kini diuji secara literal. Tanpa perubahan kode runtime; LIVE tetap OFF.

## 2026-11-03 — perapian C1: satu kalender DST, tes owner surface stabil

- Aturan DST AS (Minggu ke-2 Maret 07:00 UTC – Minggu ke-1 Nov 06:00 UTC) dan EU (Minggu terakhir Maret/Okt 01:00 UTC) sebelumnya ditulis ulang di lima modul (`observation_ledger`, `data_health`, `symbol_playbooks`, `bar_clock_evidence`, `validation`). Sekarang satu sumber: `src/katarina/domain/market_calendar.py` (stdlib, sesuai `DEPENDENCY_RULES.md`). Ekuivalensi diperiksa terhadap kode lama pada 107.892 momen 1990–2100 (setiap 30 menit ±2 hari di sekitar transisi + acak); tes penjaga menolak implementasi DST kedua. API lama (`data_health.dst_transitions`, `bar_clock_evidence.is_us_dst/is_eu_dst`, `validation.is_us_dst`) tetap ada.
- `observer.py`: kegagalan `account_info()` kini eksplisit `broker_server = None` dengan catatan bahwa jam live menolak dengan `CLOCK_BROKER_IDENTITY_MISSING` (tanpa perubahan perilaku).
- `tests/integration/test_unified_owner_surface.py`: batas socket/antrean 5 s → 30 s. Penyebab flaky Windows (Body CI 40969779432 dan PR #279): surface menjawab di thread otak setelah siklus observer, yang bisa > 5 s di runner Windows. Tanpa berkas terkunci; LIVE tetap OFF.

## 2026-11-03 — perapian B1: hapus jalur MT5 lama dan path `C:\KatarinaDev`

- Dihapus (terbukti tidak dipakai, rincian bukti di `docs/maintenance/CODEBASE_CLEANUP_20261103.md`): observer kedua `scripts/ai/run_readonly_decisions.py` + `RUN_READONLY_DECISIONS.cmd` + `smoke_closed_market_decision.py` (memanggil MT5 langsung), installer uji `install_hf_archive_test.py`, EA `KatarinaResearchScalperEA.mq5` beserta dua include riset (otak trading kedua di MT5, tidak terpasang di VPS), fixture CSV yatim.
- Default path Windows `hf_archive_sync.py` dan stage35 tester pindah ke layout `C:\Katarina`; tes statis kini menolak `KatarinaDev` di `scripts/`, `src/`, `katarina_pc.py`. Observer canonical, Risk Governor dan berkas terkunci tidak berubah; LIVE tetap OFF.

## 2026-11-03 — deploy WP13 + integrasi riset ke VPS (dokumen)

- VPS `C:\Katarina\code` diperbarui dari `64497b5` ke `main` `fd6cff16` dengan izin Owner: backup konsisten, manifest MATCH 317, smoke `LIVE_FEED_CLOCK_VERIFIED`, 0 order. Bukti dan rollback di RH-011; status di PROJECT_STATUS; baris R5 WP13/WP4/WP14 diperbarui. Tanpa perubahan kode; LIVE tetap OFF.

## 2026-11-03 — K-04: `clock_shift_stable` hanya memaafkan langkah DST satu jam

- `data_health.assess`: perubahan shift dekat transisi DST hanya PASS bila besarnya tepat 1 jam (`dst_plausible`). Data VPS 30 Okt–1 Nov (2 → −1 → −8 → 2, vote quote basi akhir pekan pada kode produksi lama) sebelumnya lolos karena berada dalam ±3 hari dari akhir DST AS. Pemeriksaan menjadi lebih ketat; tidak ada data/ledger yang diubah. LIVE tetap OFF.

## 2026-11-02 — review Claude atas integrasi #265: tiga perbaikan

- WP14: audit menyelesaikan path arsip tick relatif terhadap `--state-dir` (ledger menyimpan `broker-ticks/...`), dan berkas tick tanpa hash tercatat menjadi `BLOCKED` (`TICK_FILE_HASH_NOT_RECORDED`).
- WP8b: stop/target SELL diperiksa di ASK (bid bar + spread × point); semua harga eksekusi (entry ASK/BID, exit stop/target/timeout) dikonversi ke mid sebelum `CostModel` memotong setengah spread, sehingga net R = P&L ASK/BID persis, juga saat spread entry ≠ exit.
- WP4: tes integrasi observer — kegagalan candidate ledger tidak mengubah keputusan, ledger, atau order (ide tes dari PR Jules #261). Tanpa berkas terkunci; LIVE tetap OFF.

## 2026-11-02 — WP14: auditor bukti data read-only, deterministik, fail-closed

- Perluas `src/katarina/intelligence/operations/data_health.py` dengan fungsi `audit()`: membaca SQLite via `mode=ro` dan `PRAGMA query_only = ON` tanpa modifikasi DB, mengevaluasi siklus/outage, quote spread negatif & umur, shift harian seragam (kecuali `NO_MARKET_DATA`), broker tick days, data gaps, rekonsiliasi snapshot, kelengkapan decision shadow per cycle×symbol, serta manifest WP8a dan `clock_evidence`.
- CLI `scripts/ai/check_stage0_health.py` tambah opsi `--audit` dan `--dataset`; keluaran deterministik `report_sha256`, ringkasan simbol×hari (layak/terbatas/karantina), dan bukti hash DB tidak berubah sebelum/sesudah audit.
- Tanpa dependensi baru, tanpa MT5/jaringan, Risk Governor dan promotion lock tidak disentuh.

## 2026-10-31 — WP15: rollover Tahap 0 mengikuti 17:00 New York

- Modul `katarina.intelligence.operations.observation_ledger`: tambah `stage0_session_open(moment)` khusus penghitung siklus Stage 0 dengan jendela rollover relatif ke 17:00 New York (-15m, +30m) untuk timestamp >= `ROLLOVER_RULE_EFFECTIVE_UTC`; default `None` (nonaktif sampai waktu UTC yang tidak lebih awal dari merge disahkan manager). Aturan DST AS deterministik tanpa dependensi zoneinfo/tzdata.
- `fx_session_open` dipertahankan tanpa perubahan untuk klasifikasi gap/arsip tick. Timestamp sebelum tanggal berlaku tetap identik dengan versi lama.
- Modul `katarina.intelligence.operations.data_health`: `assess` memakai `stage0_session_open` untuk kriteria Stage 0 dan mengidentifikasi `session_rule` + `rollover_rule_effective_utc` di laporan.
- Tambah uji batas DST AS 8 Mar/1 Nov 2026, cutoff nonretroaktif dan denominator sintetis. CI final wajib pada HEAD baru. Tidak ada berkas terkunci diubah; LIVE tetap OFF.

## 2026-10-30 — WP13: trust NTP nyata, tick bergerak, dan cutoff Stage 0 (#233)

- Observer canonical memakai status Windows NTP terukur (leap/source/stratum/state/error/umur sync/offset), dua snapshot tick bermilidetik yang bergerak, identitas server dan pemeriksaan UTC vs monotonic. Platform/format tidak didukung tetap untrusted; tidak ada flag environment untuk melewati guard. Perubahan offset dikarantina sampai konfirmasi baru; bukti ini hanya LIVE_FEED_CLOCK, bukan DST historis WP8c.
- Kegagalan menyimpan audit privat dan alasan FAILED; tidak menerbitkan quote/tick UTC valid. Uji lifecycle NTP gagal → pulih membuktikan worker tetap hidup, tanpa restart dan 0 order. Fixture synthetic PC terpisah dari mode observe dan tidak mengubah gerbang produksi.
- `--since` membatasi periode hingga as-of, mengecualikan hari cutoff parsial dari streak dan tick-day, menjaga konteks outage/regresi lintas cutoff serta NO_DATA yang jujur.
- Integrasi manager dari checkpoint Jules, satu PR existing; dokumen kanonis dan perbaikan Claude dipertahankan. Status: revisi draft menunggu review/CI final, belum MERGED/DEPLOYED/STAGE0 PASSED. VPS, Risk Governor, promotion lock dan holdout tidak diubah.

## 2026-10-31 — WP8d: mapping simbol broker dan urutan bukti

- Kolektor memetakan simbol canonical ke nama broker; CLI `--broker-suffix` default `.vx` sesuai universe, sementara kunci konsensus tetap canonical.
- Bar campuran timestamp epoch/ISO diurutkan secara kronologis; provenance memakai nama kalender tanpa path privat dan mencatat mapping broker.
- Regresi broker suffixed, mapping tidak lengkap, timestamp campuran, determinisme dan round-trip laporan diuji dengan broker sintetis; tanpa MT5/VPS/order.

## 2026-10-31 — WP8d: CLI sampel bukti jam bar resmi (#245)

- Tambah fungsi murni `collect_release_samples` dan helper `_normalize_raw_bar` di `src/katarina/research/bar_clock_evidence.py` untuk mengumpulkan sampel shift terverifikasi dari rilis kalender dan bar M5 broker di sekitar jendela shift kandidat (-12..+14 jam ±4 jam + 12 bar konteks), dengan hash deterministik `bars_sha256` dari JSON kanonik bar mentah seluruh simbol. Rilis tanpa konsensus dicatat di `rejected`.
- Tambah skrip CLI tipis `scripts/research/build_bar_clock_evidence.py` dengan parameter `--calendar`, `--out`, dan `--max-releases`. Path keluaran `--out` wajib di luar repo (menolak path repo/symlink). MetaTrader5 diimpor hanya di dalam `main()`.
- Tambah unit dan integrasi tes deterministik di `tests/unit/research/test_bar_clock_evidence.py` dengan broker sintetis, menguji shift +2/+3, penolakan tanpa konsensus, determinisme hash, pembacaan `load_evidence_report`, penolakan path repo, dan kalender kosong → `CALENDAR_EVIDENCE_EMPTY`. MT5 tidak pernah diimpor selama tes.
- Tidak ada berkas terkunci diubah; LIVE tetap OFF.

## 2026-10-31 — WP16: OAuth gateway tanpa paparan profil

- Amankan `oauth_gateway/server.js`: hilangkan `profile` dari `lastAuth` dan respons status `/oauth/status`. Status kini hanya mengembalikan `{ok, at, error}`.
- Ubah default host network binding dari `0.0.0.0` ke `127.0.0.1` (`HOST = process.env.HOST || '127.0.0.1'`) dengan catatan risiko binding eksternal.
- Tambah tes statis deterministik `tests/static/test_oauth_gateway_guard.py` yang membaca `server.js` tanpa dependensi npm/internet. Tidak ada berkas terkunci diubah; LIVE tetap OFF.

## 2026-10-31 — D7: selaraskan roadmap dan gerbang closeout

- Ringkas checkpoint D7 yang berulang, pertahankan keputusan D7-M7–M15 dan bedakan bukti historis NTP dari status terbaru.
- Selaraskan antrean/R0/R5 dan handoff WP13 #233, WP15 #244, WP8d #248, WP16 #247 dengan #249; hentikan penugasan ulang batch lama.
- Approval independen dan CI final tetap wajib; tanpa merge/deploy/VPS/trading dari perubahan dokumen ini.

## 2026-10-31 — roadmap: keputusan D7 dan perintah induk Google Jules

- Antrean, R0, R1 T13, R4, R5, R6, R7 diselaraskan dengan D7-M7–M15: WP13 MERGE BLOCKED (regresi bot Jules `3532399`), dipulihkan manager/Claude, bukan Jules; NTP VPS `MaxPollInterval` 13.
- Spesifikasi R4 WP13 diganti desain NTP host + tick bergerak (spesifikasi lama "tidak memblokir berdasarkan NTP" bertentangan dengan D6/D7). Paket baru WP15 (rollover 17:00 New York), WP8d (CLI sampel bukti jam bar), WP16 (OAuth tanpa profil).
- R6.J: perintah induk Jules (urutan paket, anti-regresi, cara kode dan pengecekan standar Claude); R7 butir 10–11. Perintah paket selesai dihapus. Hanya dokumen; LIVE OFF.

## 2026-10-30 — laporan perapian PR Claude untuk manager

- `docs/maintenance/CLAUDE_PR_CLEANUP_REPORT_20261030.md`: hasil per PR (#238, #231, #230, #218, #216 merged; #219 closed; #233 untuk Jules), error yang diperbaiki, cek VPS 06:08 WIB, sisa untuk manager/Owner. RH-004/RH-005, PROJECT_STATUS, roadmap dan CLAUDE.md diselaraskan. Tanpa perubahan kode.

## 2026-10-30 — WP8c: bukti jam bar historis fail-closed (#230)

- Modul baru `katarina.research.bar_clock_evidence` (Jules) dengan perbaikan review Claude: lonjakan volume M5 wajib punya **24 bar** sekitar (12+12) atau ditolak; segmen DST hanya `VERIFIED` bila ada sampel yang diukur **di dalam segmen itu** (perpanjangan ±200 hari dihapus); sampel wajib ada di kalender rilis (`source_url` https) dan membawa `bars_sha256`; `BarClockEvidenceAdapter` kini menerima laporan, menghitung ulang hash **dan** timeline dari sampel, serta menolak timeline tulisan tangan atau yang di-hash ulang.
- `config/research/us_release_calendar.csv` masih kosong (hanya header) → ekspor development tetap ditolak sampai kalender resmi dan laporan sampel dibuat. Status: CODE DONE, belum ada bukti nyata; tidak menyentuh holdout, VPS, atau berkas terkunci. LIVE OFF.

## 2026-10-30 — WP10a: profil spread broker deskriptif (#231)

- Review Claude: parser tick ketat 4 kolom (gagal pada baris rusak), hari arsip sebelum WP12 dikecualikan
  (`excluded_sources`), quote terakhir per menit menurut timestamp, SQLite URI aman + `query_only`.

- Refactor `katarina.research.context_export.iter_verified_ticks` dua pass streaming untuk verifikasi SHA-256 dan pembacaan tick terverifikasi. Refactor `_ticks` menggunakan `iter_verified_ticks` tanpa perubahan keluaran.
- Tambah `src/katarina/research/spread_profile.py` dan CLI `scripts/research/spread_profile.py` (SQLite `mode=ro` hari `STORED`/`STORED_WITH_GAPS` dalam rentang `[since, until]`).
- Profil spread (ask - bid) berbasis quote terakhir per menit UTC per simbol x jam UTC 0–23 dan total simbol dengan nearest-rank p50/p90/p99/max dan minute count. Label deskriptif `"usage": "DESCRIPTIVE_ONLY_NOT_FOR_TUNING"`.
- Pagar static test `tests/static/test_spread_profile_guard.py` memastikan tidak ada importer lain di `src/katarina` dan `scripts` selain CLI.
- Tes sintetis unit/integration (parity, hash mismatch, sampling, percentiles, streaming 2M ticks < 50MB peak, connection closure, determinisme). Tidak ada berkas terkunci diubah; LIVE tetap OFF.

## 2026-10-30 — WP10b: swap dan sensitivitas biaya di alat validasi (#225)

- Modul `katarina.research.validation`: `CostModel` menambah `swap_long_per_night`, `swap_short_per_night`, dan `triple_swap_weekday` (default 0 dan 2, backward compatible). Rollover dihitung pukul 17:00 waktu New York (21:00 UTC saat DST AS, 22:00 UTC di luar DST AS) memakai ulang helper `_nth_sunday` dari `data_health.py` untuk posisi terbuka `entry_at < rollover <= exit_at`. Swap kredit ditulis nol (konservatif).
- Pembanding sisi acak (`baselines`) menggunakan biaya ekspektasi 50/50 rata-rata BUY/SELL per trade.
- Tambah blok `cost_sensitivity` di laporan validasi: `net_expectancy_r_1_5x`, `net_expectancy_r_2_0x`, `breakeven_cost_multiple`, dan `cost_verdict` (`NO_GROSS_EDGE`, `NOT_ECONOMIC_AFTER_COSTS`, `POSITIVE_AFTER_COSTS`). Verdict promosi dan aturan gate tidak berubah.
- Update `docs/research/VALIDATION_PROTOCOL.md` (paragraf biaya) dan 7 unit tes baru di `tests/unit/research/test_validation.py`. **PR #225 merged** sebagai squash `8cc3d677` pada 30 Okt; CI Body/Linux/Windows PASS. Berkas terkunci tidak diubah; LIVE OFF; tanpa perubahan VPS.

## 2026-10-30 — prioritas operasional dan handoff Google Jules

- Sinkronkan antrean darurat di `docs/ROADMAP.md`: Tahap 0 observer/10 hari bursa, WP13 jam broker, WP8c, delegasi WP10b via Jules, konflik PR docs, dan WP6 reboot. Tidak ada paket atau gerbang trading baru.
- `docs/PROJECT_STATUS.md` diperbarui dari bukti VPS 30 Okt 00:28 WIB: 27/27 siklus observer sukses, lima simbol, nol order; laporan Tahap 0 lama tetap NOT_MET, PR #219 masih konflik, Issue Jules #220 belum ada respons.
- Kelulusan data, status kerja Jules, dan koneksi akun tidak diklaim selesai. Dokumen perbaikan lama tidak digandakan; LIVE OFF.

## 2026-10-30 — pemisahan roadmap, meeting dan riwayat perbaikan

- Tegaskan `docs/ROADMAP.md` sebagai perjalanan, prioritas, milestone dan acceptance, tanpa log perbaikan.
- Tegaskan `docs/ROADMAP_DISCUSSION.md` sebagai **MEETING** untuk topik belum diputuskan; selaraskan peran ChatGPT/Yura sebagai manager yang sama.
- Tambah **satu** file `docs/REPAIR_HISTORY.md` untuk bukti hasil perbaikan (kasus observer #221/#222, normalisasi waktu WP12), dengan status merge/deploy/tes/kelulusan dipisahkan.
- Tautkan pembagian sumber ini di `docs/README.md` dan `CLAUDE.md`. Status operasional tetap di `PROJECT_STATUS.md`; detail teknis commit tetap di CHANGELOG/PR. LIVE OFF.

## 2026-10-29 — Owner mengukuhkan visi agentic AI mandiri

- `docs/ROADMAP.md`: sasaran riset mandiri, lima kemampuan, siklus evaluasi, bukti keuntungan bersih,
  serta batas promosi dan modal. Rapat hanya merujuk keputusan kanonis; belum ada kode atau izin trading berubah.

## 2026-10-29 — rapikan dokumentasi yang tidak dipakai

- Hapus dokumen eksperimen portfolio yang tidak dirujuk dan menunjuk modul/skrip yang telah dipensiunkan.
- Hapus laporan perapian 15 Okt yang deskripsinya sudah digantikan aturan perapian terkini; sesuaikan rujukan CLAUDE.
- Tambahkan peta dokumentasi `docs/README.md` untuk menemukan roadmap, status, panduan dan bukti.

## 2026-10-29 — peran baru: ChatGPT manager, Claude eksekutor

- Keputusan Owner: ChatGPT memegang roadmap, antrean, spesifikasi, review/merge dan VPS dengan akses penuh; Claude
  mengeksekusi rencana ChatGPT. Tabel "Boleh dan tidak boleh" diganti tabel akses + aturan tetap Owner (LIVE OFF,
  Risk Governor/35%, gerbang promosi, holdout, kenaikan kewenangan). R0, R6.0, rapat dan `CLAUDE.md` disesuaikan.
- Rapat D1 (izin tulis GitHub ChatGPT) selesai: branch dan PR #213 berhasil dibuat.

## 2026-10-29 — review usulan agentic AI; ruang diskusi roadmap

- Arah lanjutan: hasil review kesiapan agentic AI (P1–P5 dipetakan ke yang sudah ada / belum terbukti / perlu
  dibangun), usulan WP14 auditor data baca-saja (menunggu Owner), urutan dan ukuran keberhasilan berangka.
- Berkas baru `docs/ROADMAP_DISCUSSION.md`: pelaksana boleh mengusulkan perubahan roadmap lewat PR khusus berkas itu;
  Claude memutuskan dan memindahkan hasilnya ke roadmap. Berkas itu menjadi rapat tertulis (peserta, kewenangan,
  format topik, agenda D1–D3, keputusan terakhir).
- WP14 disetujui Owner (29 Okt): spesifikasi R4, perintah R6, antrean #6 setelah WP13 dan WP8c. Gerbang tidak berubah.

## 2026-10-29 — roadmap dirapikan: aturan pelaksana dan antrean kerja

- "Mulai di sini" kini memuat antrean kerja berurutan (WP13 → WP8c → WP10b → WP10a → WP4), batas dua PR terbuka,
  dan tabel "Boleh dan tidak boleh" untuk pelaksana (termasuk larangan mengoperasikan VPS).
- Spesifikasi dan perintah paket yang sudah selesai dihapus dari R4/R6 (ada di riwayat Git); R0/R5 hanya memuat
  paket tersisa; usulan agentic AI diringkas dengan hasil review Claude. 1.417 → ±1.110 baris.

## 2026-10-28 — WP12/WP9b/WP8a diterapkan; PR bertumpuk ditutup; aturan pelaksana diperketat

- VPS `main` `18e2515` sejak 28 Okt 16:57 UTC: quote observer kini harga sekarang (T11 selesai); satu observer resmi,
  tugas worker uji dan salinan repo dihapus; laporan harian Tahap 0. Data forward harga sah mulai saat itu.
- #206–#209 ditutup (gabungan/bertumpuk, asumsi jam lama, penjaga NTP yang menghentikan observer). Temuan T12, T13;
  paket WP8c (bukti jam historis bar) dan WP13 (jam tahan quote basi, `--since`).
- R0/R6.0: pelaksana dilarang mengoperasikan VPS, membuat PR gabungan/bertumpuk, atau menulis dokumen handoff.

## 2026-10-23 — WP8a: ekspor bar data pengembangan saja (#195)

- Tambah ekspor historis M5, M15, H1, H4 untuk core simbol observer, simpan spread point, gap dan metadata broker.
- Tambah dataset gzip deterministik + manifest SHA-256 serta pemuat offline yang memeriksa hash, bar tertutup dan cutoff
  13 Okt 2026 00:00 UTC; tes sintetis menolak holdout di kedua jalur dan modifikasi data.
- CLI hanya untuk eksekusi manual Claude saat pasar tutup; file terkunci tetap, LIVE OFF; tidak mengubah VPS.
- Ekspor menuntut bukti jam UTC independen per batch (bar MT5 = jam server, R1 T11); loader streaming. Paket WP8c
  (bukti dari jam rilis NFP) ditambahkan ke roadmap.

## 2026-10-23 — WP9b: input keputusan terukur dan shadow (#205)

- Mode baru opsional `measured_inputs`; default `legacy_fail_closed` mempertahankan blokir lama.
- Bandingkan keputusan aktif dan bayangan melalui evaluasi kontekstual yang sama; alasan shadow tersimpan di SQLite.
- Syarat quote, bar, izin simbol, jam broker dan siklus ledger sebelumnya wajib terpenuhi;
  kalender bersih tanpa artikel tidak otomatis diartikan sebagai berita berdampak tinggi.
- Tes konfigurasi, risiko kalender dan broker sintetis. Berkas terkunci tidak berubah;
  LIVE tetap OFF, tanpa order baru, tanpa perubahan VPS.

## 2026-10-27 — usulan agentic AI untuk review Claude

- Atas permintaan Owner, catat lima fondasi perbaikan, kemampuan agentic dan target auditor data di roadmap.
- Usulan belum menjadi paket implementasi; gerbang tahap/promosi tetap, tanpa perubahan runtime, LIVE OFF.

## 2026-10-23 — WP12: jam tick MT5 server ke UTC (#204)

- Konversi timestamp dan jendela tick menggunakan offset jam broker yang terverifikasi, tanpa menebak saat bukti hilang.
- Fixture tes Windows menutup koneksi SQLite dan membandingkan path kanonik; assertion fungsional tetap.
- Regresi dua jalur legacy, integritas arsip +3 setelah peralihan +2, dan suite Windows lengkap ditambahkan; berkas terkunci tidak diubah.
- Arsip hari ber-offset campuran ditandai GAP (siklus gagal atau tanpa data pasar diabaikan); konteks riset menolak hari lama tanpa basis waktu; LIVE OFF.

## 2026-10-23 — status setelah merge; temuan T11 dan paket WP12

- WP2, WP3, WP9a, WP11 di-merge dan diterapkan ke VPS (`d8b003a`, manifest MATCH); 5 simbol sejak 00:16 UTC.
- Temuan T11: jam tick MT5 = jam server (+3 jam); quote observer berumur ±3 jam. Paket WP12 (prioritas tertinggi);
  data forward sebelum WP12 hanya bukti operasional; 10 hari Tahap 0 dihitung sejak WP12 diterapkan.
- WP8a diminta perbaikan (`import io`, verifikasi jam bar); temuan VPS lama diberi nomor T9, temuan jam parsial T10.

## 2026-10-23 — WP9a: peta pemblokir keputusan baca-saja (#196)

- Tambah `research/blocker_ladder.py` + CLI laporan SQLite mode=ro dari `contextual_decisions`.
- Kelompokkan alasan A/B/C/M/UNKNOWN, hitung frekuensi, 10 kombinasi terbanyak dan tangga kumulatif
  per simbol/total; M/UNKNOWN tidak dianggap pulih. Tes sintetis membuktikan determinisme.
- Diagnostic-only: keputusan, Risk Governor, live/DEMO dan VPS tidak diubah.

## 2026-10-23 — WP3: diagnosis jalur berita observer (#191)

- Catat item feed usang/tanggal invalid, umur item terbaru, serta kegagalan artikel tanpa mengubah pemilihan atau blackout.
- Ringkasan per siklus disimpan di `observer_news`; laporan Tahap 0 memisahkan tanpa rilis vs gagal ambil.
- Tes sintetis memastikan `data_health.verdict` dan keputusan tetap; berkas terkunci tak berubah, LIVE OFF, VPS tak diubah.

## 2026-10-23 — WP11: verifikasi jam sebagian pasar tutup (#201)

- Mayoritas jam MT5 dihitung dari quote yang bersuara segar, bukan semua simbol; minimum 3 dan ambang 70% tetap.
- Tambah daftar simbol basi terurut di `ClockFinding`; keputusan observer, risk dan backoff tidak diubah.
- Tes jam dan siklus broker palsu memeriksa 3 FX segar + 2 snapshot basi; LIVE OFF, VPS tidak disentuh.

## 2026-10-23 — WP2: tick broker streaming per jam (PR #190)

- Mengganti koleksi tick sehari dalam RAM dengan `_download_day`: satu jam per batch, CSV gzip deterministik,
  dedup, SHA-256, indeks baris per jam dan file sementara atomik; alasan gap dipertahankan.
- Rekonsiliasi snapshot hanya mendekode jam relevan, tanpa menampung semua tick satu hari.
- Tes pembanding terhadap penulis sebelum WP2 dan uji memori dua juta tick ada di PR.
  Tidak ada berkas terkunci diubah; LIVE tetap OFF, VPS tidak diubah.

## 2026-10-23 — roadmap: holdout WP9d satu kali, R5 WP8a/WP9a sinkron

- WP9d: varian detektor hanya dibandingkan pada data pengembangan; holdout dibuka satu kali untuk kandidat final.
- R5: WP8a dan WP9a ditandai sedang dikerjakan (#195, #196) agar tidak diambil dua kali.

## 2026-10-23 — WP6 dijeda; WP11 jam broker saat sebagian pasar tutup

- Mode 5 simbol di VPS (22 Okt 19:58–22:02 UTC): RAM dan durasi siklus aman, tetapi 21:00–22:02 UTC semua siklus
  gagal `BROKER_CLOCK_NOT_VERIFIED` karena emas/indeks jeda harian (R1 T9). VPS kembali ke 3 simbol.
- Lampiran A: temuan T9, paket WP11 (pecahan mayoritas jam dihitung atas suara segar) dengan perintah R6; WP6
  menunggu WP11. PROJECT_STATUS dan cakupan simbol di "Pemisahan data" diperbarui.

## 2026-10-23 — roadmap: WP10 biaya trading, counterfactual di WP9d, R0 dirapikan

- Lampiran A ditambah WP10: WP10a profil spread broker deskriptif (label `DESCRIPTIVE_ONLY_NOT_FOR_TUNING`,
  pagar impor) dan WP10b swap + sensitivitas biaya di `CostModel` (default 0, verdict tidak berubah); perintah R6.
- WP9d memuat aturan counterfactual kelas C: hanya `dev_dataset`, kartu WAIT forward dilarang untuk untung-rugi.
- Tabel R0 diurutkan per fase; status WP8a (#195) dan WP9a (#196); "Arah lanjutan" menunjuk WP9d/WP10.

## 2026-10-23 — roadmap: enam arah lanjutan dengan batas data dan prasyarat

- Tambahkan arah Autonomous Research, Market Intelligence, Counterfactual, Cost Intelligence,
  Scientific Memory dan Champion–Challenger sebagai panduan, **bukan** paket kerja baru.
- Tegaskan counterfactual untung-rugi hanya dari data pengembangan sebelum 13 Okt 2026,
  sedangkan kartu WAIT forward/holdout hanya untuk frekuensi pemblokir.
- Izinkan pengukuran spread forward **deskriptif saja**, tanpa penyetelan strategi atau filter.
  Prasyarat dan gerbang promosi tidak berubah; tidak ada perubahan kode, VPS atau trading.

## 2026-10-23 — roadmap: WP9 membongkar tembok blokir keputusan

- Lampiran A ditambah WP9 (prioritas Owner): klasifikasi pemblokir (A input observer, B syarat bukti terkunci,
  C persepsi, M filter pasar sah), WP9a peta tembok blokir baca-saja, WP9b input keputusan terukur + evaluasi
  bayangan di balik opsi (default perilaku lama), WP9c syarat bukti proporsional di berkas terkunci lewat gerbang
  promosi, WP9d detektor entry lewat hipotesis. Perintah siap pakai WP9a–WP9c di R6; R0/R1/R5 diperbarui.
  Hasil terbaik WP9 adalah kandidat paper, bukan izin order. Tidak ada perubahan kode.

## 2026-10-23 — WP6 tahap A di VPS; status roadmap diperbarui

- VPS: kode = `main` 23 Okt (manifest MATCH); `run-observer.ps1` memakai `--universe` bila
  `C:\Katarina\private\observer_universe.json` ada; observer mengamati 5 simbol (+XAUUSD, NAS100) sejak 22 Okt
  19:58 UTC. WP6 dimajukan sebelum WP2 karena RAM terukur cukup; jalan mundur dengan mengganti nama berkas itu.
- Roadmap: kolom Status di R1, status WP6 di R0/R5, cakupan simbol forward + CELAH per simbol di "Pemisahan data".
  PROJECT_STATUS: 100% WAIT dan penyebabnya, cakupan simbol, angka tes terbaru.

## 2026-10-23 — roadmap: aturan PR paralel yang menyentuh berkas sama

- R0: WP2 dan WP3 sama-sama mengubah `observation_ledger.py` dan semua PR membuat ulang manifest; Claude me-merge
  berurutan (WP2 → WP3 → WP8a) dan membuat ulang manifest/peta modul dengan alatnya. Kosakata status R5 wajib dipakai
  persis. Status WP2 (#190) dan WP3 (#191) diperbarui; rujukan basi di `CLAUDE.md` diperbaiki. Tidak ada perubahan kode.

## 2026-10-23 — roadmap: titik masuk pelaksana AI, cara mengambil paket, standar teknis (R10)

- Bagian baru "Mulai di sini — untuk pelaksana AI" di awal roadmap: lima langkah dari membaca aturan sampai berhenti
  setelah PR; R6.0 berlaku walau tidak dikirim terpisah. `CLAUDE.md` menunjuk ke bagian ini.
- R5: cara mengambil paket (pilih "Siap dikerjakan", cek belum diambil, tandai lewat PR draft) dan status baku;
  WP8 dipecah WP8a/WP8b. R10: standar teknis (Python 3.12, Linux + Windows, batas VPS, struktur/penamaan, data dan
  waktu, Git/PR, keamanan). R7 merujuk R10. Tidak ada perubahan kode.

## 2026-10-23 — roadmap: alur kerja lengkap, cara menulis kode (R8) dan dokumen (R9)

- Lampiran A R0 ditulis ulang: siklus tujuh langkah satu paket (Owner → pelaksana → Claude review → merge → VPS) dan
  urutan fase terkini (WP2, WP3, WP8a paralel; WP6 dan ekspor dataset; WP8b dan WP4; hipotesis nyata; WP5).
- R8 menjelaskan cara Claude menulis kode (pahami dulu, diff minimal, tes gagal dulu, kode mudah diaudit, akar
  masalah, periksa diff sendiri). R9 menetapkan tempat dan batas panjang dokumen/PR, dengan contoh buruk (R5A) dan
  contoh baik. R6.0 dan R7 merujuk R8/R9. Tidak ada perubahan kode.

## 2026-10-23 — roadmap: WP8 riset historis setup BUY/SELL antarpair

- Lampiran A ditambah WP8 (paralel dengan WP2/WP3): ekspor bar broker pengembangan ber-hash (WP8a), detektor setup
  liquidity sweep/pullback/Fibonacci/struktur pasar per sisi, simulasi ke format `Trade`, uji dengan alat Tahap 1, dan
  tabel perbandingan antarpair setelah biaya (WP8b). Data hanya sebelum 13 Okt 2026 00:00 UTC (ditolak kode bila
  melewati), BUY/SELL terpisah, tiap varian = percobaan, maks. 5 hipotesis per instrumen per sisi (batas, bukan
  target), hasil berlabel riset. Perintah siap pakai WP8a/WP8b di R6. Masukan review PM. Tidak ada perubahan kode.

## 2026-10-23 — roadmap: peta alat per tahap, status hanya di PROJECT_STATUS

- Tabel "Posisi saat ini" di roadmap diganti "Peta alat per tahap" tanpa tanggal/perkiraan; status operasional
  (observer, VPS, perkiraan kelulusan) dipindah ke `docs/PROJECT_STATUS.md`. Tahap 4–5 kini menyebut modul
  riset/adaptasi yang sudah ada dan menegaskan bahwa yang belum dimulai adalah **pembuktian resmi**. Pembagian peran
  dokumen (roadmap, PROJECT_STATUS, PR, CHANGELOG) ditulis di bagian cara membaca. Masukan review PM.

## 2026-10-23 — WP1: daftar simbol inti observer (PR #184)

- Menambah `config/observer_universe.json` dengan tujuh simbol program holdout (XAUUSD pertama),
  serta `observer_universe` yang mempertahankan nama broker persis dan mencatat simbol hilang.
- Opsi `--universe` diteruskan melalui observer canonical, tanpa mengubah perilaku bila tidak dipakai.
  Slot rotasi dikecualikan dari core, dan simbol tidak tersedia menjadi kartu WAIT dengan ledger FAILED.
- Tes unit dan integrasi baru menjaga batas read-only serta tidak ada order.
  Tidak ada berkas terkunci diubah; LIVE tetap OFF. VPS aktif tidak diubah.

## 2026-10-23 — roadmap dirapikan

- `docs/ROADMAP.md` disusun ulang: aturan tetap (prinsip, kewenangan, pemisahan data, gerbang promosi, Tahap 0–5)
  di depan, rencana kerja pelaksana menjadi **Lampiran A** di akhir. Ditambah cara membaca, daftar isi, dan tabel
  posisi saat ini. Bagian "Catatan implementasi 22 Okt" dilebur ke paragraf "Alat" Tahap 2 dan 3 (rinciannya sudah
  ada di CHANGELOG); kalimat basi Tahap 0 diperbarui.
- Aturan dokumentasi pelaksana (R2 langkah 7, R6, R7): log kerja dan hasil tes rinci ditulis di deskripsi PR, bukan
  di roadmap; roadmap hanya diubah di tabel R5 dan paragraf "Alat" tahap terkait. Isi aturan dan kriteria tahap
  tidak berubah. R6 diberi blok "R6.0 Aturan umum" (pahami dulu, larangan, pengecekan wajib, templat PR,
  daftar periksa R7, berhenti setelah PR) yang selalu dikirim bersama perintah paket; rujukan bagian diperbaiki.

## 2026-10-22 — rencana kerja perbaikan di roadmap

- `docs/ROADMAP.md`: bagian "Rencana kerja perbaikan" berisi temuan VPS 22 Okt (3 simbol saja, 100% WAIT dengan 7
  pemblokir permanen, jalur berita tanpa artikel, pengunduh tick memakan memori) dan paket kerja WP1–WP7 untuk
  pelaksana (daftar simbol eksplisit 7 simbol inti, tick streaming, diagnosis berita, jurnal kandidat riset,
  hipotesis perankingan antarpair, penerapan VPS bertahap, keputusan Owner), cara kerja standar Claude untuk
  pelaksana (urutan kerja, standar kode, pengecekan, PR), peta alur berkas observer, urutan pengerjaan (R0),
  perintah siap pakai per paket (R6) dan daftar periksa review (R7). Tidak ada perubahan kode.

## 2026-10-22 — ekspor konteks Tahap 2 ber-lineage dari tick broker Tahap 0

- `katarina.research.context_export` + `scripts/research/export_market_contexts.py` membangun `contexts.jsonl`
  untuk `validate_strategy.py market-filter` dari file tick broker ledger Tahap 0: hanya hari `STORED`/
  `STORED_WITH_GAPS` dengan hash file cocok, hanya tick sebelum entry, range/ATR dari bar tertutup, dan
  `source_sha256` yang mengikat ke file tick + parameter. Jendela yang menyentuh celah tick, CELAH split, atau
  keluar dari periode pengembangan tidak diberi konteks; alasannya dicatat di manifest. Tidak ada interpolasi.
- 8 tes alat. Tidak ada berkas terkunci yang diubah; tidak ada akses broker atau order.

## 2026-10-22 — review dan penggabungan alat roadmap Tahap 0–3

- PR #177 (penguatan reconnect/validasi), #178 (eksperimen filter Tahap 2), #179 (pembatas DEMO + laporan outbox
  Tahap 3) direview dan digabung berurutan; PR #176 (alat filter alternatif) ditutup sebagai duplikat #178.
- Catatan "belum digabung" di roadmap dan CLAUDE.md diperbarui; peta script di CLAUDE.md mencakup
  `validate_strategy.py market-filter` dan `check_demo_readiness.py`. Tidak ada perubahan kode.

## 2026-10-22 — catatan roadmap untuk review Claude/Owner

- Roadmap mencatat implementasi PR #177–#179, urutan integrasi, branch review, bukti tes/CI
  Tahap 3 dan pekerjaan yang belum terbukti. CLAUDE.md menunjuk catatan tersebut.
- Status persiapan alat dibedakan dari kelulusan tahap; kriteria roadmap dan kebijakan risiko tetap.

## 2026-10-22 — persiapan Tahap 3: pembatas DEMO dan laporan outbox

- Adapter `DemoRiskOverlay` mempertahankan veto governor lalu membatasi anggaran dan DD harian lebih ketat;
  nilai wajib eksplisit, usulan 0,5%/3% hanya dipakai tes. Boundary existing tetap menolak volume berlebih.
- `check_demo_readiness.py` membaca outbox existing secara read-only: expectancy/PF/P&L bersih, drawdown
  strategi terealisasi menurut waktu observasi, kelompok simbol/BUY/SELL/regime, biaya, slippage dan WAIT.
- Status tak jelas, outcome invalid dan position ID ganda menghalangi kelengkapan rekonsiliasi; data kosong
  bukan kelulusan. Laporan tidak memuat ID broker mentah dan tidak menghitung biaya dua kali.
- Tes sintetis dan panduan disertakan. Worker aktif, governor utama, berkas promosi dan VPS tidak diubah;
  profil final dan kelulusan berdasarkan bukti tetap diperlukan sebelum aktivasi.

## 2026-10-22 — persiapan Tahap 2 selama pengumpulan data Tahap 0

- `research/market_intelligence.py` dan perintah `validate_strategy.py market-filter` membandingkan kelompok
  pengembangan lengkap vs terfilter menggunakan alat Tahap 1, registry hipotesis dan split ber-hash yang sama.
- Filter eksperimen memakai spread/risiko, biaya/range, jam UTC, ATR/risiko, usia konteks dan aktivitas tick.
  Semua threshold wajib terdaftar; outcome dan spread exit tidak dipakai untuk memilih sinyal.
- Laporan memuat alasan WAIT, rasio biaya/MFE, dua laporan validasi, dan hash input. Menolak holdout, CELAH,
  konteks masa depan, outcome belum tersedia, duplikat, serta mismatch instrumen/split/kode.
- Dokumentasi dan tes sintetis disertakan. Ini persiapan alat, bukan kelulusan Tahap 2 atau aktivasi strategi;
  pengembangan berlanjut sambil observer mengumpulkan bukti Tahap 0.

## 2026-10-22 — verifikasi Tahap 0–1: cegah bukti kelulusan palsu

- Pemeriksa Tahap 0 menghitung satu pemulihan hanya sekali meskipun beberapa catatan uji menunjuk siklus OK
  yang sama. Pemulihan spontan dibatasi 10 menit sejak kegagalan pertama, bukan retry terakhir.
- Validasi Tahap 1 menolak outcome yang belum diketahui pada waktu laporan, posisi melintasi CELAH, pembanding
  tren tidak lengkap, kode yang tidak cocok dengan hash terdaftar, dan pendaftaran dari masa depan. Baris CELAH
  tetap terlihat sebagai penolakan; data rusak menghasilkan FAIL walau sampelnya sedikit.
- Hipotesis yang didaftarkan setelah paparan holdout tidak boleh memakai rentang holdout yang bertumpang tindih.
  CLI baru membaca berkas holdout setelah receipt tersimpan; `--code-sha256` mengikat evaluasi ke definisi kode.
- Tes regresi memakai data sintetis. Ini perbaikan alat bukti, bukan kelulusan strategi, promosi, atau verifikasi VPS.

## 2026-10-22 — Tahap 0: uji putus-sambung tercatat; observer VPS aktif

- Observer read-only berjalan di VPS sejak 22 Okt 04:24 UTC (akun demo, Algo Trading OFF); CELAH holdout
  13–22 Okt dicatat di roadmap.
- `observation_ledger.record_reconnect_test` + `scripts/ai/record_reconnect_test.py`: mencatat waktu mulai uji
  putus-sambung MT5. `data_health` menilai tiap uji dari ledger (siklus OK ≤ 10 menit setelah gangguan) dan
  menghitungnya bersama pemulihan spontan. Observer yang menyalakan ulang terminal sendiri tanpa siklus gagal kini
  terhitung lulus.

## 2026-10-22 — Tahap 1: alat validasi ilmiah

- `katarina.research.validation`: registry hipotesis append-only berantai hash (ID = hash definisi; definisi berubah =
  percobaan baru), `DataSplit` pengembangan/holdout/CELAH ber-hash, `HoldoutVault` (holdout hanya keluar lewat
  pembukaan tercatat, satu kali per hipotesis, setelah periode selesai), `CostModel` (½ spread entry + ½ spread exit +
  slippage + komisi → R bersih), penolakan kebocoran (data setelah entry, lintas batas periode, CELAH, tumpang
  tindih), pembanding tanpa trade / sisi acak / tren sederhana, walk-forward 28 hari, bootstrap blok mingguan dengan
  koreksi Bonferroni, laporan deterministik ber-hash. Holdout: ≥100 trade, PF ≥1,2, batas bawah >0; sampel kurang =
  PENDING.
- `scripts/research/validate_strategy.py` (register / development / holdout) dan protokol
  `docs/research/VALIDATION_PROTOCOL.md`. Tidak ada strategi baru dan tidak ada berkas terkunci yang diubah.

## 2026-10-22 — Tahap 0: ledger observasi, tick broker, pemeriksa kesehatan data

- `katarina.intelligence.operations.observation_ledger`: observer mencatat bid/ask/spread setiap simbol setiap siklus
  (WAIT ikut dicatat; simbol gagal dengan alasan) dan jam broker; loop kontinu menutup setiap siklus dengan status
  `OK`/`PARTIAL`/`NO_MARKET_DATA`/`FAILED` beserta alasan. Tick broker hari UTC yang selesai dan diamati diunduh per
  jam (maks satu simbol-hari per siklus, di thread pemilik), disimpan gzip CSV deterministik, celah dicatat tanpa
  interpolasi, dicoba ulang 3 kali, lalu direkonsiliasi dengan snapshot observer.
- `katarina.intelligence.operations.data_health` + `scripts/ai/check_stage0_health.py`: menilai sembilan kriteria
  Tahap 0 dari ledger secara read-only dengan hash laporan deterministik. Tidak ada berkas terkunci yang diubah;
  keputusan dan risiko tidak berubah; LIVE tetap OFF.

## 2026-10-22 — gerbang promosi ditegakkan CI

- `config/promotion_lock.json` mengunci SHA-256 19 berkas yang menentukan keputusan dan risiko aktif (otak keputusan,
  persepsi, strategi demo, Risk Governor, risiko adaptif/manual/akun, batas eksekusi demo, gerbang risiko riset,
  config risiko dan unified). Baseline `docs/governance/promotions/P-0000-baseline-20261022.json` = keadaan `main`
  saat gerbang diperkenalkan, disetujui Owner, **bukan** klaim performa.
- `katarina.governance.promotion_gate` + `scripts/governance/promotion_gate.py` (`--check`, `--hashes`, `--write-lock`):
  catatan `PROMOTION` wajib validasi PASS dengan laporan ber-hash dan persetujuan Owner. Body CI menjalankan
  `--check`; tes statis dan unit (manipulasi laporan, perubahan berkas, CRLF) ditambahkan. CODEOWNERS mencakup kunci
  dan folder promosi. Tidak ada perubahan perilaku trading; LIVE tetap OFF.

## 2026-10-22 — roadmap disempurnakan; dokumen lama disinkronkan

- `docs/ROADMAP.md`: Tahap 0 membedakan **snapshot observer** dan **tick broker** (disimpan terpisah, celah dicatat
  tanpa interpolasi, pemulihan diverifikasi); aturan **paralel vs berurutan** (pengembangan boleh paralel, kelulusan
  dan kewenangan tetap berurutan); periode tanpa data observer asli sejak 13 Okt dicatat sebagai **CELAH**, backfill
  tidak pernah dihitung forward, sampel kurang di akhir holdout = **PENDING**; profil DEMO ditegaskan sebagai lapisan
  tambahan di atas profil utama.
- `docs/architecture/RISK_PROFILE_V2.md`: hubungan profil DEMO dengan profil tunggal dan Stage 38.
- Dokumen/config yang masih menggambarkan transport ZeroMQ/TCP (`KATARINA_FINAL_WORKFLOW.md`,
  `config/transport_policy.json`, `config/execution_workflow.json`, draf bridge MT5) ditandai dipensiunkan dan
  menyebut jalur sekarang (paket MetaTrader5 Python); `KATARINA_ENVIRONMENT_RECOVERY.md` tidak lagi menyebut
  `pyzmq`/`tornado`. Tidak ada perubahan perilaku.

## 2026-10-22 — roadmap berbasis bukti

- `docs/ROADMAP.md` ditetapkan Owner sebagai dasar pengembangan: prinsip "kewenangan bertambah berdasarkan bukti",
  empat keputusan Owner, tangga kewenangan (level 0–4), aturan pemisahan data dan holdout sekali-buka, gerbang
  promosi (catatan kelulusan validasi + persetujuan Owner), serta Tahap 0–5 dengan kriteria kelulusan berangka.
- Batas drawdown harian 35% tidak berubah; profil DEMO direncanakan sebagai lapisan tambahan yang hanya memperketat.
- `PROJECT_STATUS.md`, README, dan CLAUDE.md menautkan roadmap. Tidak ada perubahan kode.

## 2026-10-22 — aturan perapian baru dan path VPS di dokumen

- `docs/maintenance/CLEANUP_PLAN.md` ditulis ulang: aturan "arsipkan, jangan hapus" diganti keputusan Owner
  "hapus langsung lewat PR, riwayat di Git", daftar identitas Katarina yang dipertahankan, status semua tahap,
  dan sisa perapian yang diketahui. Bagian perapian di CLAUDE.md dan aturan `config/` disesuaikan.
- Tiga dokumen arsitektur (full system test, portable host, unified cognitive cycle) kini memakai layout VPS
  sekarang (`C:\Katarina\code`, `C:\Katarina\python312`, `C:\Katarina\state`) alih-alih `C:\KatarinaDev`.
  Tidak ada perubahan kode.

## 2026-10-22 — sinkronisasi stop drawdown harian 35% dan status proyek

- Stop entry baru di drawdown harian **35%** (keputusan Owner) kini sama di semua tempat: `config/risk_governor_v2.json`,
  `RiskGovernor`, `DailyDrawdownTracker`, `EvidenceRiskGate` (riset; sebelumnya 2%), manifest tahap 01–40 dan dokumen
  operational hardening (sebelumnya menulis 10% harian / 20% total; config sebenarnya 35% / 35%).
- Tes baru `tests/unit/engines/test_daily_drawdown_sync.py` menggagalkan CI jika salah satu tempat berbeda.
- `docs/PROJECT_STATUS.md` dan README ditulis ulang sesuai kondisi nyata: observer VPS belum berjalan (menunggu login
  akun demo), DEMO forward tidak berjalan, edge belum terbukti, VPS dan repo setelah perampingan. LIVE tetap OFF.

## 2026-10-22 — rampingkan repo (E): sisa yang tidak terpakai

- Dihapus modul yang yatim setelah A–D: lab riset (replay kausal, rekonsiliasi tick, forensik bar, scalp
  intraday, setup precommitted, diagnostik biaya, readiness/ablation/intraday gate), perception riset
  (playbook alternatif, kalender historis, kandidat pola scalp, cost expectancy, multi-pair arbitrator) dan
  subsistem shadow/paper lama (journal, paper book, manifest, hypotheses, evidence, drift, siklus MT5 shadow,
  `mt5_shadow_lab`), beserta tesnya.
- Dihapus 20 skrip tanpa rujukan (patch VPS `install_*`, installer observer lama, skrip MT5 Stage06 interaktif,
  audit stage 01–40 dan 11–40, dll.), 5 workflow manual yang mengulang Body CI, 15 config tanpa pemuat, serta
  dependensi `pyzmq`/`tornado` (`requirements-stage07.txt` kini kosong; cek environment PC disesuaikan).
- Dipertahankan: otak canonical, observer, demo forward, Risk Governor, modul tahap 11–40, buku shadow
  prospektif (dipakai Body CI), website, EA MT5 dashboard dan bridge Stage 06. LIVE tetap OFF.

## 2026-10-22 — rampingkan repo (D): pensiunkan transport KAT1/ZMQ

- Dihapus: `adapters/transport` (codec, sesi, ZMQ, TCP, recovery), `ports/transport`, `scripts/stage07`,
  `scripts/protocol`, vektor golden, workflow `stage07-transport`, jembatan MT5 Stage07 + multi-symbol extension
  (EA, include, tes MQL5), config draft komunikasi/bridge, ADR 0009/0011/0012, dan dokumen/tes khusus transport.
- Dipertahankan: skema pesan `protocol/` (kontrak validation & health engine), EA status dashboard, EA bridge Stage 06,
  audit stage 08–10. Observer tetap memakai paket MetaTrader5 Python; tidak ada perubahan perilaku. LIVE tetap OFF.

## 2026-10-22 — rampingkan repo (C): skrip riset sekali pakai

- Dihapus 62 skrip `scripts/research` yang hanya dirujuk tesnya sendiri, `research/safety/reselection_guard.py`,
  registri regime 11 Okt, `tests/replay`, `tests/research`, dan 25 tes unit yang hanya menguji skrip tersebut.
- Dipertahankan 4 skrip yang dipakai workflow/operasional. Tidak ada modul runtime yang kehilangan tes.

## 2026-10-22 — rampingkan repo (B): dokumen bertanggal dan usang

- Dihapus 116 dokumen yang tidak dirujuk kode, config, tes, workflow, maupun dokumen inti: laporan riset,
  validasi, dan review bertanggal 10–21 Oktober beserta output-nya, catatan operasi bertanggal/usang, dan
  dokumen root lama (roadmap, runtime HP, akses gratis, dll.). Riwayatnya tetap di Git.
- Dipertahankan: arsitektur + ADR (identitas desain), freeze record stage yang dibaca audit, bukti yang
  dirujuk config/tes, status proyek, quickstart, panduan GitHub/deployment.

## 2026-10-22 — rampingkan repo (A): pensiunkan tooling VPS lama

- Dihapus: agent/remote-lab VPS lama (`scripts/vps`, `scripts/vps2012`, `ops/vps`, `ops/github-vps`,
  `ops/bridge`, `vps_bridge`, `scripts/windows`), tiga workflow self-hosted VPS, tiga launcher `VPS_*.bat`,
  `config/vps_remote_lab_policy.json`, dokumen dan tes khususnya. Akses VPS kini lewat Desktop Commander;
  runtime VPS memakai `katarina_pc.py` + observer canonical dari checkout `main`.
- Body CI tidak lagi menjalankan audit rilis VPS lama. Tidak ada perubahan otak, risiko, atau observer; LIVE tetap OFF.

## 2026-10-22 — guarded branch cleanup: daftar branch usang yang sudah ditinjau

- `scripts/governance/guarded_branch_cleanup.py` kini juga menerima branch yang tercatat di
  `docs/maintenance/superseded-branches.json`, **hanya** selama branch itu masih menunjuk ke commit yang
  dicatat persis. Penjaga lama tetap berlaku: bukan `main`, tidak diproteksi, tidak dipakai PR terbuka,
  SHA dicek ulang sesaat sebelum hapus, maksimal 10 per run, mode dry-run default.
- Daftar berisi tujuh branch dari `BRANCH_ARCHIVE_20261022.md`. `claude-vps-bridge` sengaja tidak masuk.
  Workflow tetap satu-satunya yang punya hak tulis; tidak ada perubahan perilaku trading, live tetap OFF.

## 2026-10-22 — arsip branch usang

- Tujuh branch diperiksa per berkas terhadap `main`: isinya sudah ada di `main` (PR #139/#152, pindah ke
  subpaket baru) atau sengaja dihapus. Commit terakhir dan alasannya dicatat di
  `docs/maintenance/BRANCH_ARCHIVE_20261022.md` sebelum branch dihapus. `claude-vps-bridge` dipertahankan
  sebagai kanal pesan GitHub↔VPS. Tidak ada perubahan kode, perilaku, atau risiko; live tetap OFF.

## 2026-10-21 — jalur order demo: penolakan pasti, pengiriman yang tak pernah terisi, slippage dan biaya

- Retcode broker yang menyatakan order **tidak dieksekusi** (requote, reject, price changed/off, invalid
  volume/price/stops, market closed, no money, dll.) kini dicatat `REJECTED` (final), bukan `UNKNOWN`.
  Sebelumnya satu requote membuat outbox demo terkunci permanen, karena `UNKNOWN` tanpa deal tidak pernah selesai.
- `reconcile()` menandai kiriman `SUBMITTING`/`UNKNOWN` sebagai `NOT_FILLED` hanya jika sudah lebih dari 15 menit,
  tidak ada deal dengan komentar intent tersebut, dan tidak ada pending order dengan komentar itu. Timeout dan
  error yang ambigu tetap memblokir sampai terbukti.
- Outcome posisi yang tutup kini mencatat slippage entry (positif berarti merugikan), serta komisi, swap, dan fee
  secara terpisah. Data ini menjadi bahan model biaya riset dari histori demo.
- Tidak ada retry otomatis. Setelah `REJECTED`, produsen boleh mengirim intent baru dengan harga segar
  lewat Risk Governor seperti biasa. Hanya untuk akun demo; live tetap OFF.

## 2026-10-21 — lab riset: holdout prospektif, exit SL/TP, dan swap

- **Holdout prospektif.** Kandidat pertama yang lolos aturan untuk suatu instrumen dicatat sekali di
  `lab_nominations` (metode, sisi, exit, dan stempel bar terakhir saat lolos). Setelah itu, kandidat itu
  hanya dinilai dengan trade yang sinyalnya muncul *sesudah* stempel tersebut: `FORWARD_PENDING` (< 30 trade),
  `FORWARD_CONFIRMED` (rata-rata positif, t ≥ 1,65), atau `FORWARD_FAILED`. Nominasi tidak pernah diganti.
  Hanya `FORWARD_CONFIRMED` yang memberi `next_step=DEMO_FORWARD_TEST`; `live_authorized` tetap false.
- **Exit kedua.** Selain tutup di bar ke-12, setiap pola juga diuji dengan bracket ATR (SL 1 ATR, TP 1,5 ATR,
  maksimal 12 bar). Kalau satu bar menyentuh SL dan TP sekaligus, dicatat sebagai SL (asumsi konservatif).
- **Swap.** Kalau broker memakai swap dalam poin (`swap_mode=1`), setiap malam broker yang dilewati dihitung
  sebagai biaya (atau kredit). Mode swap lain belum dimodelkan, begitu juga komisi dan swap tiga kali lipat.
- Karena kandidat kini 12 per run, ambang t pengembangan dinaikkan ke 2,65 (Bonferroni satu sisi 5% untuk 12).
  Perubahan ini dilakukan sebelum ada hasil v3 di VPS, jadi aturannya tetap terkunci sebelum hasil keluar.
- Status publik menampilkan jenis exit, status forward, dan jumlah nominasi.

## 2026-10-21 — lab riset: aturan lolos dikunci sebelum hasil (`broker-lab-v3`)

- Setiap kandidat kini mencatat t-stat pengembangan dan review. Kandidat terpilih diberi `verdict`
  dengan aturan yang ditetapkan sebelum ada hasil v3: minimal 30 trade per bagian, t pengembangan ≥ 2,4
  (Bonferroni satu sisi 5% untuk 6 kandidat), dan sepertiga terakhir harus positif setelah biaya dengan t ≥ 1,65.
- Lolos hanya berarti `next_step=DEMO_FORWARD_TEST`; `live_authorized` tetap false.
- Uji: 200 random walk tanpa drift seluruhnya ditolak; drift persisten lolos.
- Status publik (`research_lab_status`) kini ikut menampilkan t-stat dan `verdict` (nilai di luar daftar putih dibuang).
- Label biaya diperbaiki ke `TYPICAL_SPREAD_PLUS_0.20_ATR_PROXY` (sebelumnya masih menyebut kutipan saat ini).
- Versi naik ke `broker-lab-v3`, sehingga lab VPS menghitung ulang semua dataset dengan biaya spread
  yang benar dan aturan baru. Hasil v2 tetap tersimpan.

## 2026-10-21 — hapus 231 berkas tak terpakai (atas persetujuan Owner)

- Dihapus: seluruh `archive/` (168 berkas), 30 alias `katarina.body.stage11–40`, 8 modul yang hanya dipakai
  test beserta test-nya (`engines.setup_quality`, `news.news_consensus`, `lab.regime_research_router`,
  `lab.strategy_selector`, `perception.flow_efficiency_index`, `research.experimental_strategy_evidence_portfolio`,
  `research.owner_structure_candidate`, `research.real_tick`), dan 17 script riset yang tidak dirujuk di mana pun.
- Dipertahankan: tooling VPS (`scripts/ai/install_*`, `scripts/vps*`), `config/`, Risk Governor, dan
  `adapters.transport.kat1_execution` (fondasi jalur kirim order).
- Release manifest dan `RUNTIME_MODULE_MAP.md` dibuat ulang (B=13, D=2). Semua berkas tetap ada di riwayat Git.
- Tidak ada perubahan perilaku runtime, strategi, atau flag live.

## 2026-10-21 — penjaga konektivitas antar file

- Audit jalur: 305 modul `katarina` ter-import tanpa error, dan semua import `katarina.*` di `scripts/`
  serta `katarina_pc.py` mengarah ke modul/nama yang ada. Unit, static, integration, hygiene, dependency
  links, dan release manifest lulus.
- Tes statis baru `tests/static/test_module_connectivity.py` menjaga dua hal itu di Body CI (proses
  terpisah, sekitar 1 detik), supaya pemindahan/penggantian nama berikutnya tidak memutus jalur diam-diam.
- Tidak ada perubahan perilaku, strategi, Risk Governor, atau flag live.

## 2026-10-21 — persiapan pemisahan website (perapian tahap 7, belum selesai)

- `scripts/deployment/export_website_repo.py` (+ tes) mengekspor berkas situs publik ke layout repo mandiri
  dengan manifest SHA-256. Panduan `docs/deployment/STANDALONE_WEBSITE_EXTRACTION.md` ditulis ulang dengan
  langkah Owner.
- Repo baru belum dibuat (integrasi GitHub menolak dengan 403) dan Cloudflare Pages belum dipindah, jadi
  `website/` dan kawan-kawan tetap di repo ini. Tidak ada perubahan perilaku situs.

## 2026-10-21 — satu sumber status (perapian tahap 8)

- `docs/PROJECT_STATUS.md` ditulis ulang sebagai satu-satunya dokumen status (per 21 Oktober, mencakup
  perubahan 17–21 Oktober). README tinggal ringkasan dan tautan; bagian bertanggal 16 Oktober yang
  menduplikasi dokumen arsitektur dihapus dari README.
- Diarsipkan ke `archive/docs/`: status 16 Oktober, `CURRENT_PROJECT_HANDOFF.md`, handoff 10 dan 13 Oktober,
  dan snapshot status GitHub-first 11 Oktober.

## 2026-10-21 — logika verifier dipindah ke `src` (perapian tahap 6, tanpa perubahan perilaku)

- `scripts/ai/verify_unified_katarina.py` → `katarina.governance.unified_verification` dan
  `scripts/ai/audit_self_evolution_runner.py` → `katarina.governance.self_evolution_audit`. Kedua script
  kini CLI tipis yang mengekspor ulang nama lama; output verifier identik (selain cap waktu yang memang
  berubah tiap run). Workflow, tes, dan `verify_master_design_traceability` mengimpor dari `src`.
- Tidak dipindah: `hf_archive_sync.py` (layanan mandiri stdlib yang dimuat lewat path dari venv HF
  terpisah, systemd, dan installer) dan `mt5_shadow_lab.py` (sudah CLI yang mendelegasikan ke `src`).
- Script riset tidak diubah logikanya. `broker_entry_diagnostics_v9`, `broker_multitf_risk_v10`,
  `frozen_xau_sell_tick_verdict` (hanya dipanggil workflow yang diarsipkan di tahap 5, tanpa tes) diarsipkan.

## 2026-10-21 — workflow CI disederhanakan (perapian tahap 5, tanpa perubahan perilaku)

- 12 workflow manual `stage07-*` digabung menjadi `stage07-transport.yml`; `stage06-static`,
  `stage06-modern-compile`, `stage08-validation`, `stage09-health-safety` menjadi `stage06-09-clearance.yml`.
  Input `check` memilih satu job atau `all`. Langkah tiap job identik (diverifikasi lewat YAML); env tingkat
  workflow dipindah ke job, nama tampilan job = nama workflow lama.
- Tidak digabung ke `katarina-body-ci.yml` karena pemicunya berbeda (manual vs push/PR). Nama job Body CI
  yang menjadi check wajib tidak berubah.
- Workflow riset `broker-entry-research-v9`, `broker-multitf-research-v10`, `public-strategy-tournament`,
  `katarina-strategy-replay`, `frozen-xau-tick-verdict` tidak pernah dipicu dalam 30 hari terakhir dan dipindah
  ke `archive/.github/workflows/` (tidak aktif di luar `.github/`). Jumlah workflow 39 → 20.

## 2026-10-21 — modul body bernama fungsi (perapian tahap 4, tanpa perubahan perilaku)

- `src/katarina/body/stageNN.py` (11–40) diganti nama sesuai fungsinya, mis. `stage16` → `risk_governor`,
  `stage35` → `strategy_tester`. Tabel lengkap: `docs/maintenance/BODY_STAGE_MAP.md`.
- `implementation_module` di `config/stages/stageNN.json` dan `SPEC` modul memakai nama baru; nama file
  manifest tetap karena dimuat per nomor. Konstanta `katarina.body.STAGE_MODULES` dan tes konsistensinya
  ditambahkan; tes dan audit lintas-stage memakai konstanta itu.
- Alias `katarina.body.stageNN` (`sys.modules` + `DeprecationWarning`) dipertahankan satu rilis.
- Generator `upgrade_functional_body.py` menulis berkas sesuai manifest (hasilnya identik). Bootstrap
  sekali pakai `scripts/body/bootstrap_fast_body.py`, yang membuat ulang layout lama, diarsipkan.

## 2026-10-21 — shim lokasi lama `intelligence/` dihapus (perapian tahap 3b)

- 104 shim `katarina.intelligence.<nama_lama>` dari tahap 3a dihapus; semua rujukan aktif sudah memakai
  subpaket baru. Pemanggil luar repo (mis. checkout VPS lama) harus memakai path baru atau tetap pada
  commit sebelum perubahan ini.

## 2026-10-21 — `intelligence/` dikelompokkan ke 8 subpaket (perapian tahap 3a, tanpa perubahan perilaku)

- 104 modul dipindah ke `cognition/`, `perception/`, `broker/`, `news/`, `demo/`, `shadow/`, `lab/`,
  `operations/`. Empat modul berversi diberi nama kemampuan: `brain_observer` → `cognition.observer`,
  `market_decision_brain_v3` → `cognition.market_decision`, `adaptive_brain_v2` →
  `cognition.adaptive_observation`, `multi_market_brain` → `perception.screening`. Isi modul tidak berubah
  kecuali `demo_forward`: pencarian `config/risk_governor_v2.json` kini `parents[4]` karena satu level lebih dalam.
- Semua import, string patch tes, path di config, workflow, launcher dan dokumen aktif diganti ke lokasi baru.
- Lokasi lama berisi shim (`sys.modules` alias + `DeprecationWarning`) untuk pemanggil di luar repo;
  dihapus di tahap 3b. Dokumen bertanggal, arsip, dan payload `scripts/ai/install_*` tidak diubah.

## 2026-10-21 — pensiun `KatarinaAIBrain` lama (perapian tahap 2a, tanpa perubahan perilaku)

- `intelligence/brain.py` beserta seluruh dependennya dipindah ke `archive/`: modul riset
  `independent_audit`, `indicator_combinations`, `mt5_journal`, `loss_diagnostics`; CLI
  `scripts/ai/validate_brain.py`, `validate_mt5_journal.py`; empat eksperimen zone/scalp/strategi
  10 Oktober; delapan berkas tes; dua dokumen operasi yang menjelaskan CLI tersebut.
  Tidak satu pun terjangkau dari entry point runtime atau workflow.
- Satu tes integrasi brain dipisah dari `test_strategy_selector.py` ke arsip; tes selector lainnya tetap.
- `multi_market_brain` dipertahankan: modul ini library fitur/screening yang dipakai 40+ berkas aktif.
- Penelusur peta modul kini mengenali import nama polos lewat `sys.path`; manifest rilis dibuat ulang.

## 2026-10-21 — peta modul runtime (perapian tahap 1, tanpa perubahan perilaku)

- `scripts/governance/runtime_import_map.py` menelusuri import secara statis dari entry point runtime,
  launcher (.bat/.ps1/.sh/service), dan workflow, termasuk modul body yang dimuat dari `config/stages`.
- Hasilnya `docs/maintenance/RUNTIME_MODULE_MAP.md`: A=214 dipakai runtime/workflow, B=19 hanya tests,
  C=35 hanya script riset, D=2. Tidak ada berkas yang dipindah atau dihapus.
- Rencana perapian 8 tahap dicatat di `docs/maintenance/CLEANUP_PLAN.md`.

## 2026-10-21 — biaya riset memakai spread tipikal

- Memori riset VPS 19 Oktober (11.516 eksperimen) menunjukkan instrumen menjelaskan 99% variasi
  hasil dan biaya tersirat ~1,26 range H1 per trade: spread diambil dari satu kutipan saat
  rollover/kutipan basi.
- Lab riset (`broker-lab-v2`) kini memakai median spread per candle H1 dari broker (minimal 100
  sampel); kutipan saat ini hanya cadangan. Sumber, jumlah sampel, kutipan saat ini, dan rasio
  spread/median range dicatat di setiap run.
- Instrumen dengan spread tipikal > 20% median range H1 ditandai `COST_PROHIBITIVE` dan tidak
  diuji worker. Cadangan slippage 0,2 range dan kriteria lolos tidak berubah.

## 2026-10-21 — perapian repositori (tanpa perubahan perilaku)

- 45 skrip riset sekali pakai dan 27 output riset 12 Oktober yang tidak dirujuk lagi
  dipindah utuh ke `archive/` (lokasi asal dipertahankan di bawahnya; lihat `archive/README.md`).
- Tiga modul yatim beserta tesnya dihapus: `adapters/mt5_ticks`, `intelligence/brain_gateway`,
  `research/validation_suite` (tidak dipakai runtime, dokumen, maupun konfigurasi desain).
  Modul yang hanya diuji tetapi tercatat di arsitektur/traceability tetap dipertahankan.
- 226 import tak terpakai dihapus; lima nama anotasi di `market_decision_brain_v3` kini diimpor
  lewat `TYPE_CHECKING`; enam variabel lokal sisa yang tidak berefek dihapus.
- Di `scripts/research` hanya import tak terpakai yang dihapus; logika riset tidak diubah agar hasil tercatat tetap dapat direproduksi.
- `ops/deployment/release-manifest.json` dibuat ulang setelah perapian (372 berkas, status MATCH).

## 2026-10-16 — jalur runtime sesuai diagram patokan Owner

- Catat diagram sebagai kontrak arsitektur dan pindahkan observer ke kemampuan
  internal otak. CLI menjadi delegasi; helper candle berpindah dari entry point
  legacy ke adapter broker read-only yang diinjeksi.
- Otak memiliki context/memori/journal/shadow, urutan settle/learn/propose,
  monitoring/foundation, publikasi, core tester serta modal/recovery offline.
- Tambahkan checkpoint dan audit internal; restore atomik mempertahankan reserve
  dan inflight tanpa replay order, migrasi modal broker atau perubahan posisi manual.
- Gerbang pengiriman memerlukan Risk Governor eksternal dan tetap menolak semua
  order nyata, termasuk ketika penilaian simulasi menyetujui review.
- Tutup dua CLI observer legacy agar tidak menyalakan loop atau otak paralel.
- Perbaiki import `replace` pada konteks berita yang terungkap lewat uji alur penuh.
- Lokal: 1.270 unit, 113 static (4 skipped), 61 integration. CI tetap wajib sebelum
  merge. Source engine trading/Risk Governor/MT5 tidak berubah; VPS belum diverifikasi.

## 2026-10-15 — satu otak; Management dan 11 spesialis dihapus

- Hapus tiga workflow Management/team, enam script, workplan, roadmap dan
  enam suite unit yang hanya menguji sistem spesialis yang telah dihapus.
  Hapus pula sembilan job spesialis/Management dari Body CI.
- Satu `UnifiedKatarinaBrain` menghubungkan persepsi pasar, kognisi, Neuro-Link
  dan sintesis riset entry/exit. Observer memakai instance yang sama setelah
  settlement dan sebelum proposal virtual, tanpa worker/scheduler baru.
- Neuro-Link mempertahankan waktu pertama ingest, dedup, checksum dan quarantine;
  Fast/Deep berbagi memori dan checkpoint. Rollback Owner memblokir sampling.
- Tambah tujuh regresi integrasi untuk restart/idempotensi, preview tanpa tulis,
  pemisahan outcome quote dari bukti broker, causal time, tampering dan rollback.
- Registry 14 modul; 1.270 unit, 109 static (4 skipped), 49 integration lulus lokal.
  CI GitHub tetap menjadi syarat merge. Batas produksi/broker/VPS tetap eksplisit.
- Engine trading, Risk Governor, konfigurasi risiko dan MT5 tidak diubah.

## 2026-10-15 — seluruh branch disatukan ke main

- PR #85 menyatukan ancestry 34 branch yang patch-nya sudah terwakili di main
  atau seluruh blob file perubahannya identik dengan main.
- PR #86 mengintegrasikan Neuro-Link recall, riset shadow paper/replay dan
  penelitian portfolio; varian engine eksperimen dipisahkan ke modul research.
  Jalur recall baru tetap memakai pemeriksaan checksum payload yang ada.
- Empat branch lama memakai main yang sudah lebih lengkap/diperkuat. Ekstraksi
  website didokumentasikan tanpa menghapus 799 file inti dari repository unified.
- Body CI PR dan main lulus: 1.309 unit, 110 static (4 skipped), 42 integration.
- Guarded cleanup menghapus seluruh 42 branch awal selain main dalam lima batch:
  10 + 10 + 10 + 10 + 2. Daftar branch diverifikasi setelah tiap eksekusi.
- Seluruh 42 head awal tersimpan sebagai ancestor main; main tetap dilindungi.
  Engine produksi, Risk Governor, konfigurasi risiko dan MT5 tidak berubah;
  live trading tidak diaktifkan. Sinkronisasi VPS belum diverifikasi.
- README, status proyek dan handoff diperbarui dengan tautan audit/receipt.

## 2026-10-15 — repository, akses dan status (snapshot sebelumnya)

- PR #81 menghapus empat snapshot VPS kedaluwarsa, menyamakan default repository
  pada installer/bridge, memindahkan dua dokumen, dan menambah guard kebersihan.
- PR #82 memulihkan executable bit agent Termux yang terdeteksi berubah saat
  publikasi. Source agent tidak diubah oleh koreksi metadata tersebut.
- PR #83 memperbaiki CODEOWNERS, mempin lima Actions resmi ke commit SHA,
  menghapus dispatch audit ganda, membatasi izin dan memperkuat guarded cleanup.
- Main dilindungi: wajib PR/body CI/up-to-date/resolved conversations, admin ikut
  aturan, force push dan penghapusan main ditolak. Tidak ada kolaborator tambahan.
- Secret scanning, push protection, dependency graph, Dependabot alerts dan
  pelaporan kerentanan privat diaktifkan. Approval bot dinonaktifkan.
- Cleanup terverifikasi menghapus 10 lalu 2 branch ancestor, menyisakan main dan
  42 branch unik. Dry-run penutup tidak menemukan kandidat.
- Scheduled news menghasilkan artifact untuk publikasi yang direview, bukan
  mendorong langsung ke main. Workflow stage/research manual dipertahankan.
- Verifikasi offline unified brain: 10 komponen terintegrasi, tidak ada order,
  live execution false. Strategi/Risk Governor tidak diubah.
- Dokumentasi status kini dipusatkan di `docs/PROJECT_STATUS.md`; handoff lama
  dipindahkan ke arsip bertanggal dan panduan CLI dipisahkan dari koneksi Work.

Angka pengujian dan tautan bukti ada di [status proyek](docs/PROJECT_STATUS.md).
Perubahan ini tidak mengklaim sinkronisasi VPS atau profitabilitas strategi.

## 2026-10-16 — portable host

- Replace fixed Windows observer state default with explicit/env/OS resolution.
- Add local host preflight and visible bounded observation budgets.
- Add broker-free, brain-owned local evidence lifecycle with checkpoint/lock.
- Test portable lifecycle on Linux, Windows and macOS in CI; retain live OFF.

## 2026-10-16 — automatic read-only connections

- Bind allowed broker account/server before selecting local or HTTPS sensor routes.
- Retry bounded whole passes and retain offline research when routes are unavailable.
- Add explicitly installed authenticated TLS sensor bridge; no execution APIs.
- Test route selection, disconnect/session recovery, real loopback TLS and data pipeline.

## 2026-10-16 — direct PC acceptance kit

- Replace default VPS supervisor launcher with one-pass PC acceptance.
- Add private Python 3.12 environment setup and optional Windows MT5 dependency.
- Separate invented demo state from bound read-only broker observation and report locally.
- Build source-only kit with commit/checksum manifest; test extracted kit on three OSes.

## 2026-10-16 — guarded PC environment recovery

- Validate private dependency environments at startup and build isolated replacements.
- Require actual synthetic acceptance before atomic selection; preserve old environments.
- Add validated previous-environment fallback, lock, failure cooldown and local redacted audit.
- Prove recovery from an unavailable interpreter in extracted packages on three OSes.

## 2026-10-16 — AI trading pretrial foundation

- Add configured JSON model dialog, heuristic Fast/Deep routing and bounded read tools to the single brain.
- Share dialog, Neuro-Link and market observation memory under one host lock.
- Add an authenticated foreground browser surface; require TLS for remote access.
- Add nonexecuting MT5/Hands WAIT feedback with account checks, TTL, dedup and receipts.
- Add portable pretrial acceptance; distinguish scripted fixtures from real model/broker proof.
- Local regression: 1,270 unit; 113 static (4 skips); 132 integration. Linux, Windows and macOS packaged CI passed (Actions run 38811219852).
- Trading/risk/MT5 source unchanged, real execution OFF. Owner authorized public GitHub publication, PR, CI and merged-branch cleanup; cross-platform results are recorded in the pretrial validation evidence.

### Repository maintenance

- Owner-authorized main-only Actions maintenance disables active workflow registrations whose YAML source is absent at the exact current main commit.
- Preserve source-backed workflows, built-in Dependency Graph, run history and artifacts.
- Verify main SHA again before mutation; default script execution is dry-run.
- Four maintenance safety tests pass; total unit suite is 1,274.
