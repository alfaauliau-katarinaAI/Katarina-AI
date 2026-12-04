# CLAUDE.md — peta cepat repositori Katarina AI

> **Update Yura 3 Desember 2026:** Stage 0 PASS 9/9, 10 hari bursa, 98,0658% success rate, 0 order. [Bukti resmi](docs/maintenance/STAGE0_COMPLETION_20261203.md). Catatan lama bahwa Stage 0 belum lulus adalah historis. Tahap 1 resmi PASS 4/4 (alat validasi); LIVE OFF dan gerbang promosi tetap berlaku.

**D9 diputuskan Owner 10 Nov:** jendela jeda harian Tahap 0 = 17:00 New York −15/+60 mulai 11 Nov 00:00 UTC (`ROLLOVER_D9_EFFECTIVE_UTC`, RH-015); D8 −15/+30 berlaku 5–10 Nov.
**Pratinjau sesi per simbol D9, 9 Nov 2026 (belum aktif):** evaluator per simbol dan CLI read-only
`scripts/ai/preview_broker_sessions.py`; bukti, format input dan batasnya di
`docs/maintenance/D9_SYMBOL_SESSION_PREVIEW_20261109.md`. Contoh jadwal/clock sengaja
UNVERIFIED tanpa rentang berlaku dan bukti tanggal/offset. Assessor resmi D8 tidak berubah;
tidak ada izin aktivasi/deploy dari implementasi ini.
Audit 10 Nov: scope pratinjau kini wajib cocok dengan `config/observer_universe.json`;
jadwal kurang/lebih simbol diblokir, hash universe dicatat, API membutuhkan scope independen.

**Peran (Owner, 29 Okt 2026): ChatGPT = manager (akses penuh: roadmap, antrean, merge, VPS); Claude = eksekutor rencana ChatGPT. Mulai dari `docs/ROADMAP.md` bagian "Mulai di sini"; rapat di `docs/ROADMAP_DISCUSSION.md`. Aturan tetap Owner (bagian 1–7) tetap berlaku.**

Ringkasan untuk sesi berikutnya agar tidak perlu membaca ulang seluruh repo (audit 3 Desember 2026: 996 berkas pada baseline `05459b6`).
**PRIORITAS AUDIT MANAGER (30 Okt 2026):** WP13 PR #233 sudah direvisi Jules + manager dengan probe NTP terukur, dua sampel tick bergerak, audit/recovery dan cutoff Stage 0. Sesi Jules dijeda untuk integrasi; jangan menulis ulang dari sandbox lamanya. Review HEAD terbaru dan hasil CI, bukan audit HEAD lama `642efe2a`. Bukti waktu live D6 berbeda dari bukti historis WP8c. WP8c #230, WP10a #231, WP10b #225 sudah merged dan kartu Jules diarsipkan. Bedakan CODE DONE / MERGED / DEPLOYED / STAGE0 PASSED; status VPS terkini di PROJECT_STATUS. [Audit lama](docs/maintenance/KATARINA_WEAKNESSES_CLAUDE_REVIEW_20261030.md) dan [laporan Claude](docs/maintenance/CLAUDE_PR_CLEANUP_REPORT_20261030.md) tetap menjadi riwayat temuan untuk diverifikasi penutupannya.

**Peta dokumentasi (keputusan Owner, 30 Oktober 2026):** `docs/ROADMAP.md` = perjalanan, milestone, antrean dan acceptance; `docs/ROADMAP_DISCUSSION.md` = **MEETING**, hanya hal belum diputuskan; `docs/REPAIR_HISTORY.md` = **hasil perbaikan yang benar-benar diterapkan, apa yang diubah, dan buktinya**. Jangan menyalin satu log ke ketiga tempat.
**Coding gate aktif (4 Nov 2026, RH-013): jalankan `code_change_gate.py --quick` sebelum commit; exit 3 = berhenti dan analisis akar masalah. Tahap 0 investigasi: `check_stage0_health.py --breakdown`, keputusan D8. WP6: `scripts/ai/wp6_startup_preflight.py` (konfigurasi, maks `READY_FOR_REBOOT_TEST`) dan `scripts/ai/wp6_reboot_check.py` (baseline/check; `READY_AFTER_REBOOT` hanya setelah reboot nyata), launcher di `ops/windows/`.**
**Perapian codebase (4 Nov 2026, mandat Owner #278): status `CODEBASE_CLEAN_BUT_STAGE_GATE_BLOCKED` — ledger `docs/maintenance/CODEBASE_CLEANUP_20261103.md`, bukti RH-012. Telusuri error lewat `python scripts/governance/reason_code_index.py --find KODE`. Aturan DST hanya di `src/katarina/domain/market_calendar.py`.**
**WP13 / jam MT5 (30 Okt 2026): sebelum menangani PR #233 atau VPS, baca [laporan audit dan handoff Claude](docs/maintenance/WP13_CLOCK_CLAUDE_HANDOFF_20261030.md). Bukti dokumen broker historis belum tersedia pada audit lama; jalur live D6 kini memerlukan NTP fresh terukur. Jangan klaim deploy atau kelulusan Tahap 0 sebelum bukti aktual.**
Status operasional satu sumber: `docs/PROJECT_STATUS.md`; checkpoint historis di bawah tidak menggantikan snapshot terkini; ringkasan teknis per commit/PR: `CHANGELOG.md`. Aturan tahap 0–5, gerbang promosi, dan holdout tetap di roadmap; riwayat serah-terima lama ada di Git (folder `archive/` dihapus 21 Oktober).

**Riwayat WP13 — revisi integrasi 30 Okt (historis):** checkpoint Jules disimpan, sesi dijeda untuk review manager pada PR #233 existing. Jalur canonical baru memakai probe NTP terukur + dua sampel tick bergerak; tidak ada bypass environment. `--since` mengecualikan hari parsial dan membatasi as-of. Review source/negative tests/manifest/CI HEAD final sebelum merge; revisi draft ini belum deploy atau lulus Tahap 0. Jalur LIVE_FEED_CLOCK D6 terpisah dari bukti historis WP8c.

## Apa ini

**Roadmap agentic (4 Des 2026):** A0 Data Trust dan A1 Time Machine prioritas; A2 Scanner, A3 Decision/Risk, A4 Agentic Learning, A5 Calibration/Controlled Trading. Ikuti satu antrean aktif di Manager Board #262, persiapan serial satu penulis dan audit gabungan sebelum merge; A0 saja saat ini. Aturan tetap Tahap 0–5, holdout, promotion gate, Level 0 dan LIVE OFF tidak berubah. Prototipe probabilitas dan diagnostik clock belum merupakan bukti pasar atau integrasi produksi. Lihat [ROADMAP](docs/ROADMAP.md).

**Posisi roadmap (28 Okt; WP1–WP3, WP8a, WP9a, WP9b, WP11, WP12 selesai):** alat Tahap 0–3 sudah di `main` (#173–#175, #177–#179, WP1 #184; tabel "Peta alat per tahap"
di `docs/ROADMAP.md`; antrean aktif A0–A5 di awal ROADMAP; Lampiran A menautkan spesifikasi WP lama; status operasional di `docs/PROJECT_STATUS.md`). Tahap 0 **PASS 9/9** (3 Desember 2026); observer tetap berjalan. Tahap 1 PASS resmi 4/4 ([bukti](docs/research/STAGE1_ACCEPTANCE_20261203.md)), PR #318 merged dan CI main lulus; baca ROADMAP dan PROJECT_STATUS sebelum bekerja. Alat tersedia ≠ tahap lulus ≠ trading diaktifkan.

Sistem riset trading MT5 berbasis Python (bahasa dokumen utama: Indonesia).
**Kemampuan eksekusi universal (keputusan Owner U1–U5, 13 Nov 2026)**: executor DEMO/REAL/CONTEST ada di kode (`engines/demo_execution.py` `UniversalExecutionBoundary`, `engines/account_authorization.py`, `demo/universal_forward.py`, rincian `docs/MT5_UNIVERSAL_EXECUTION.md`), tetapi **tanpa otorisasi akun + hash strategi dari Owner tidak ada order**; default `execution_authorizations: []` dan `--audit-only`. P0 (race Python `order_send`) terbuka: REAL tidak diotorisasi sebelum EA MQL5 executor terbukti. Observer Stage 0 tetap terikat login/server yang dideklarasikan. Mode DEMO forward dan
lab riset VPS ada, tetapi Risk Governor (`src/katarina/engines/risk.py`) independen dan
tidak boleh dilemahkan. Owner repo: `alfaauliau-katarinaAI`; `main` wajib PR + CI.

Peta dokumentasi: [docs/README.md](docs/README.md). Dokumen eksperimen portfolio dan laporan perapian 15 Okt yang usang dihapus 29 Okt; rinciannya tetap di riwayat Git.

## Struktur

| Lokasi | Isi |
|---|---|
| `src/katarina/` | Paket utama. `intelligence/` (77 modul dalam 8 subpaket: `cognition/` otak canonical `cognition/unified_brain.py` → `UnifiedKatarinaBrain` beserta kemampuannya, `perception/` fitur/regime/playbook, `broker/` sensor read-only, `news/`, `demo/`, `shadow/` (buku prospektif), `lab/` riset offline, `operations/`), `engines/` (risk, setup quality, eksekusi riset), `monitoring/` (feed status/PnL/entry untuk website), `adapters/` (MT5 read-only, koneksi otomatis, dialog owner; transport KAT1/ZMQ dipensiunkan 22 Okt), `body/` (stage 11–40 "body framework", modul bernama fungsi; nomor→modul di `katarina.body.STAGE_MODULES` dan `docs/maintenance/BODY_STAGE_MAP.md`), `core/` (orchestrator), `memory/`, `persistence/`, `governance/`, `research/` |
| `katarina_pc.py` + `SETUP_/START_KATARINA.bat` | Entry point uji PC (Python 3.12): `setup, repair, test, doctor, observe, chat, ui, pretrial` |
| `scripts/ai/` | CLI tipis runtime/CI (logika di `src`): `run_contextual_market_observer.py` (observer canonical; `--universe config/observer_universe.json` = 7 simbol inti tiap siklus lewat `broker/observer_universe.py`; WP9b `--decision-inputs config/decision_inputs.json` memilih `legacy_fail_closed` default atau `measured_inputs`, menyimpan mode alternatif ke tabel `decision_shadow`, semua riset read-only), `check_stage0_health.py` (kriteria Tahap 0 dari ledger `operations/observation_ledger.py`), `record_reconnect_test.py` (uji putus-sambung), demo worker, HF archive sync, publisher monitor, tombstone `run_market_brain.py`/`run_decision_brain_v3.py` |
| `scripts/research/` | Skrip yang dipakai workflow/operasional: `validate_strategy` (alat validasi Tahap 1, `research/validation.py`, protokol `docs/research/VALIDATION_PROTOCOL.md`; perintah `market-filter` = eksperimen filter Tahap 2, `research/market_intelligence.py`), `export_market_contexts` (konteks Tahap 2 dari tick broker Tahap 0 terverifikasi hash, `research/context_export.py`), `export_dev_bars.py` (WP8a: ekspor M5–H4 manual, cutoff 13 Okt 2026, SHA-256, loader `research/dev_dataset.py`; ekspor ditolak tanpa bukti jam UTC independen, lihat WP8c), `check_demo_readiness` (laporan outbox DEMO Tahap 3, `research/demo_readiness.py` + `DemoRiskOverlay`), `audit_private_alpha_holdout`, `run_adaptive_walkforward`, `run_autonomous_strategy_discovery`, `probe_current_market_analogs`, `blocker_ladder.py` (WP9a: laporan kelas alasan WAIT dari SQLite `mode=ro`; hanya diagnosis), `replay_six_candidates.py` (K1: replay tick enam kandidat XAUUSD, `research/tick_replay/`, dokumen `docs/research/TICK_REPLAY_SIMULATOR.md`; tanpa izin Owner hanya validasi input) |
| `scripts/governance/` | Audit CI: hygiene, dependency links, constitution guard, branch inventory; `code_change_gate.py` (KAT-CG-00..05) + `safe_cleanup.py`; `reason_code_index.py` (indeks reason code → `file:line` → tes; `--find KODE`, hasil di `docs/maintenance/REASON_CODE_INDEX.md`) |
| VPS (Windows Server 2012 R2) | Diakses lewat Desktop Commander. Runtime: `C:\Katarina\code` (checkout `main`), Python 3.12 di `C:\Katarina\python312`, peluncur observer `C:\Katarina\run-observer.ps1`. Tooling VPS lama dihapus 22 Okt |
| `scripts/pc/`, `scripts/deployment/` | Environment privat PC, redeploy + `release_manifest.py` |
| `mt5/` | EA dan include MQL5 (`Experts/`, `Include/`, `Tests/`) |
| `config/` | Konfigurasi JSON. `config/stages/stageNN.json` dibaca per nomor (jangan dihapus); config lain hanya boleh dihapus jika tidak ada kode yang memuat namanya |
| `protocol/` | Skema pesan KAT1 — kontrak validation/health engine (implementasi transport sudah dipensiunkan) |
| `website/` | Situs statis publik (Cloudflare Pages); JSON di dalamnya ditulis workflow |
| `sites/runtime-monitor/`, `functions/api/`, `oauth_gateway/`, `services/` | Worker monitor runtime, API Pages, gateway OAuth, relay monitor |
| `docs/` | `architecture/` + `adr/` (kontrak desain, dilindungi CODEOWNERS), `operations/` (panduan GitHub), `reviews/` (freeze record stage yang dibaca audit), `research/` + `validation/` (hanya bukti yang dirujuk config/tes), `deployment/`, `maintenance/` |
| `tests/` | `unit/` (~1.140), `static/` (69, termasuk `test_module_connectivity.py` yang memastikan semua modul dan import script tersambung), `integration/` (~200) |
| `.github/workflows/` | 11 workflow. Otomatis hanya `katarina-body-ci.yml` (push/PR; check wajib branch protection berasal dari sini — jangan ganti nama job-nya), `katarina-hotnews.yml` (jadwal), `stage35-tester-safety.yml` (path filter). Sisanya manual (`workflow_dispatch`); `stage06-09-clearance.yml` memilih job lewat input `check` |

## Menjalankan pengecekan (sama dengan Body CI)

**Coding gate (wajib sebelum commit/PR):** `python scripts/governance/code_change_gate.py --quick` (KAT-CG-00/01 + cleanup check), `--full` untuk CG-00..03, `--gate KAT-CG-04 --sha SHA` sebelum merge. Exit 3 = `REPEATED_FAILURE_NEEDS_ROOT_CAUSE`: berhenti, catat akar masalah (`--record-root-cause`), jangan retry/patch buta. Cache aman: `scripts/governance/safe_cleanup.py --check` / `--apply-safe` (tidak pernah menghapus source terlacak). Panduan: `docs/maintenance/CODING_GATE.md`.

```bash
pip install -r requirements-stage07.txt numpy
PYTHONPATH=src python -m unittest discover -s tests/unit -p 'test_*.py'
PYTHONPATH=src python -m unittest discover -s tests/static -p 'test_*.py'
PYTHONPATH=src python -m unittest discover -s tests/integration -p 'test_*.py'
python scripts/governance/audit_repo_hygiene.py --repo-root . --output build/repository-hygiene.json
python scripts/governance/audit_dependency_links.py --repo-root . --output build/validation/dependency-links.json
```

Hasil lokal Linux 27 Oktober 2026 WIB (WP12, PR #204): unit 1.264 OK, static 71 dijalankan (67 OK, 4 skip), integration 213 OK,
hygiene dan dependency links PASS.

## Aturan penting saat mengubah

- Persiapan Tahap 3: `research/demo_readiness.py` berisi adapter pembatas governor tanpa default produksi
  dan ringkasan outbox existing; CLI `scripts/research/check_demo_readiness.py` baca-saja. Tidak terhubung
  worker aktif. Batas interpretasi metrik dan profil usulan di `docs/research/DEMO_READINESS.md`.

- Persiapan Tahap 2 ada di `research/market_intelligence.py`, lewat CLI validasi `market-filter`:
  eksperimen pengembangan memakai registry/split/CostModel/laporan Tahap 1 yang sama; threshold wajib
  terdaftar, semua WAIT dijelaskan, tidak mengubah filter aktif. Panduan input dan batas bukti di
  `docs/research/MARKET_INTELLIGENCE.md`. Pengembangan boleh lanjut selama observasi Tahap 0 berjalan.

- Penguatan Tahap 0–1 (22 Okt): reconnect dideduplikasi per siklus pemulihan dan dibatasi sejak kegagalan pertama;
  validasi menolak gap/outcome masa depan/baseline tren tidak lengkap serta reuse holdout oleh hipotesis pasca-paparan.
  CLI holdout membaca data setelah receipt; hash kode terdaftar harus sama dengan `--code-sha256`. Registry/ledger
  wajib dipertahankan dan ditulis satu proses; batas kontrol akses dijelaskan di `docs/research/VALIDATION_PROTOCOL.md`.

- Jangan menghapus berkas hanya karena tidak ditemukan rujukan nama: `config/stages/stageNN.json` dimuat per nomor,
  workflow adalah entry point, website disajikan langsung, `scripts/ai/run_market_brain.py` dan
  `run_decision_brain_v3.py` sengaja jadi stub penolak (tombstone) legacy.
- Berkas yang tercatat di `ops/deployment/release-manifest.json` (295 berkas, dibuat ulang
  22 Oktober) diverifikasi saat redeploy. Setelah mengubah kode di `src/katarina`, `scripts/ai`,
  `scripts/deployment`, `scripts/memory` atau `mt5`, buat ulang dengan
  `python scripts/deployment/release_manifest.py --manifest ops/deployment/release-manifest.json --generate`
  lalu verifikasi tanpa `--generate` (harus `MATCH`).
- Berkas yang terbukti tidak dipakai (cek `RUNTIME_MODULE_MAP.md` + grep config/workflow) dihapus lewat PR;
  riwayatnya tetap ada di Git. Folder `archive/` sudah tidak ada.
- Jangan commit runtime state, data broker, kredensial, atau snapshot heartbeat VPS
  (`.gitignore` + `audit_repo_hygiene.py` menjaganya).
- Satu otak canonical: jangan menambah observer/worker paralel atau jalur eksekusi tersembunyi.
- Ikuti `docs/ROADMAP.md`: tidak ada strategi/parameter keputusan yang masuk sistem aktif tanpa catatan
  kelulusan validasi + persetujuan Owner; holdout hanya dibuka sekali per strategi final; kerjakan tahap berurutan.
- **Gerbang promosi ditegakkan CI**: berkas di `config/promotion_lock.json` (otak keputusan, persepsi, strategi
  demo, Risk Governor dan config risiko) tidak boleh diubah tanpa catatan di `docs/governance/promotions/`
  (validasi PASS + persetujuan Owner) lalu `scripts/governance/promotion_gate.py --write-lock`. Jangan
  mengedit kunci atau membuat catatan promosi sendiri tanpa persetujuan Owner.

## Aturan dan status perapian

Aturan wajib ada di `docs/maintenance/CLEANUP_PLAN.md` (diperbarui 22 Okt): tanpa perubahan perilaku,
satu kelompok perubahan satu PR, **yang tidak dipakai dihapus langsung — bukan diarsipkan** (keputusan Owner
22 Okt; tidak ada folder/branch/tag arsip baru), jaga daftar identitas Katarina di dokumen itu, perbarui
CLAUDE.md dan CHANGELOG. Rencana 8 tahap 21 Okt dan perampingan A–E 22 Okt sudah selesai; hanya Tahap 7
(website ke repo sendiri) yang menunggu Owner. Sisa yang diketahui juga tercatat di sana.

Peta modul dibuat ulang dengan
`python scripts/governance/runtime_import_map.py --output docs/maintenance/RUNTIME_MODULE_MAP.md`
(analisis statis; ikut membaca `config/stages` untuk modul body). Hasil 10 Nov: A=195, B=45, C=19, D=2 (C bertambah `operations/broker_sessions`, D9). Lima modul persepsi (`screening`, `market_regime_intelligence`, `market_universe`, `symbol_playbooks`, `technical_regime`) pindah C→B: jangkauan lamanya hanya artefak string di alat analisis (`ANALYSIS_ONLY` di `runtime_import_map.py`), bukan pemakaian. Sebagian besar B adalah modul tahap 11–40 (engines, governance, perception dasar, research) yang hanya diuji tes — itu identitas body Katarina, **jangan dihapus**. D = paket kosong `entrypoints`, `ports` (tercantum di kontrak arsitektur beku `config/repository_architecture.json`). `domain` kini berisi `market_calendar.py` (aturan DST AS/EU, stdlib saja) — satu-satunya sumber DST; jangan menulis ulang `nth_sunday`/`is_us_dst` di modul lain (dijaga tes).
Nama baru bekas otak berversi: `brain_observer` → `cognition/observer`, `market_decision_brain_v3` →
`cognition/market_decision`, `adaptive_brain_v2` → `cognition/adaptive_observation`, `multi_market_brain` →
`perception/screening`. Modul lain di `intelligence/` mempertahankan nama berkasnya di subpaket barunya.
`CHANGELOG` sengaja masih memakai path lama.

## Riwayat perapian

- 15 Okt: identitas repo diselaraskan dan snapshot VPS dihapus (rincian di riwayat Git).
- 21 Okt (pagi): 45 skrip riset + 27 output ke `archive/`, 3 modul yatim dan 226 import tak terpakai dihapus.
- 21 Okt (malam): `archive/` (168 berkas), 30 alias `body/stageNN.py`, 8 modul yang hanya dipakai test
  beserta test-nya, dan 17 script riset tak dirujuk dihapus (231 berkas).
- 21 Okt (lanjutan): 58 dokumen lama tak dirujuk (riset 10–13 Okt, JSON validasi 10 Okt,
  handoff/maintenance/roadmap lama) dan `select_and_validate_strategies.py` dipindah ke `archive/`;
  `CLAUDE.md` ini ditambahkan.
- 22 Okt: tujuh branch usang dicatat di `docs/maintenance/BRANCH_ARCHIVE_20261022.md` untuk dihapus;
  yang tersisa hanya `main` dan `claude-vps-bridge`.
- 22 Okt (rampingkan A): tooling VPS lama (agent remote, runner self-hosted, BAT, workflow, dokumen, tes) dihapus.
- 22 Okt (rampingkan B): 116 dokumen bertanggal/usang yang tidak dirujuk dihapus.
- 22 Okt (rampingkan C): 62 skrip riset sekali pakai, `research/safety`, tes replay/research, dan 25 tes khusus skrip riset dihapus.
- 22 Okt (rampingkan D): transport KAT1/ZMQ (codec, sesi, ZMQ/TCP, port transport, vektor golden, jembatan MT5 Stage07 + multi-symbol extension, workflow `stage07-transport`, tes, ADR/dokumen khusus) dihapus; skema `protocol/` dipertahankan.
- 22 Okt (rampingkan E): modul riset/shadow-paper yang yatim, 20 skrip `scripts/ai`/`mt5`/lainnya tanpa rujukan, 5 workflow manual yang mengulang Body CI, 15 config tanpa pemuat, dan dependensi `pyzmq`/`tornado` dihapus. Total repo turun dari ~1.211 berkas/174 ribu baris menjadi ~795 berkas/92 ribu baris.
- 3 Nov (mandat Owner, B1): observer kedua `run_readonly_decisions.py` + launcher/smoke, installer uji HF, EA `KatarinaResearchScalperEA` + 2 include, fixture CSV yatim dihapus; `C:\KatarinaDev` dilarang di `scripts/`/`src/`. Ledger: `docs/maintenance/CODEBASE_CLEANUP_20261103.md`.
- 3 Nov (C1): empat salinan aturan DST AS/EU (observation_ledger, data_health, symbol_playbooks, bar_clock_evidence, validation) digabung ke `katarina/domain/market_calendar.py` (ekuivalensi 107.892 momen 1990–2100); tes flaky `test_unified_owner_surface` di Windows diberi batas 30 s.
- 3 Nov (D1): indeks reason code (`scripts/governance/reason_code_index.py`, `docs/maintenance/REASON_CODE_INDEX.md`) sebagai satu cara menelusuri error dari log ke sumber dan tes.
- 10 Nov (audit Owner, baseline `12cdda69`): 15 import tak terpakai dihapus, anotasi `Path` di `data_health`, peta modul diperbarui, 10 branch terbukti aman didaftarkan di `superseded-branches.json` (hapus lewat workflow guarded cleanup). Laporan: `docs/maintenance/CODEBASE_AUDIT_20261110.md`.
