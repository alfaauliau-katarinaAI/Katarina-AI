# Tahap 1 — Bukti acceptance teknis, 3 Desember 2026

**Verdict: PASS resmi 4/4 — 3 Desember 2026.**
Scope: alat Scientific Validation, bukan performa strategi, izin promosi, atau kewenangan trading. Acuan: [ROADMAP](../ROADMAP.md#tahap-1--validasi-ilmiah) dan [VALIDATION_PROTOCOL](VALIDATION_PROTOCOL.md). Tidak mengubah kriteria.

## Provenance

- Source VPS: `05459b68818fa8f9e6b8fc6be8166f4e4d733459` (worktree bersih sebelum tes).
- Blob Git validator `7f02f1a2c4501a808db25c851ac6d225cbdef174`, CLI `a28e0cbc0c1712cbf262e7cdd5313c6bda3075ce`, test_validation `069c1f4af32fb1609b8672ad55b95b9f014c6e2a`, test_validation_guard_codes `32663b5d6f814835078b7c571b814e539fe8546c`.
- VPS, 3 Des sekitar 15:36–15:37 WIB: 32/32 tes, 2,805 detik, exit 0; observer Running, heartbeat 15:36:47 WIB, 0 consecutive failures, 0 order, production_execution=false.
- [CI #318 run 47015365562](https://github.com/alfaauliau-katarinaAI/Katarina-AI/actions/runs/47015365562) pada HEAD dokumentasi sebelum laporan `4925aa0bfb4da3c05376c971c0917e1c12bede23`: Body/Ubuntu/Windows/KAT-CG-04 success. Penambahan dokumen ini memerlukan CI exact HEAD baru dan review; bukan klaim approval independen.

## Acceptance

| Kriteria roadmap | Bukti | Hasil |
|---|---|---|
| Determinisme | test_same_data_and_code_give_identical_report; dua workspace temporary independen dengan input dan as_of identik | PASS |
| Holdout receipt | test_holdout_requires_recorded_opening_and_opens_once; test_holdout_loader_runs_only_after_persisted_opening; pembukaan awal dan kedua ditolak, loader fixture dipanggil sekali sesudah receipt tersimpan | PASS |
| Anti-lookahead | test_future_information_is_rejected; test_future_outcomes_cannot_be_used_in_as_of_report; fixture negatif menghasilkan FAIL + LOOKAHEAD_DATA_AFTER_ENTRY | PASS |
| Statistik/baseline | test_net_r_and_baselines; test_more_trials_widen_the_confidence_bound; inspeksi report schema dan fixture dengan expectancy bersih, batas bawah bootstrap, trade count, trial count, 3 baseline, walk-forward dan biaya | PASS |

## Hasil fixture sintetis (XAUUSD.SYNTH, bukan strategi pasar)

Input: SPEC, SPLIT, COSTS, trades() dari tests/unit/research/test_validation.py, 24 minggu mulai 2026-01-05 UTC, prefix d, 5 trade/minggu, registry registered_utc 2026-01-01 UTC; as_of 2026-07-10 UTC. Dua workspace baru, tanpa data broker, tanpa ledger asli. Masing-masing menjalankan evaluate_development dan write_report; hasil identik.

| Metrik | Nilai |
|---|---:|
| Trade / minggu / percobaan | 120 / 24 / 1 |
| Net expectancy R | 0,804167 |
| Gross expectancy R / biaya rata-rata R | 0,854167 / 0,05 |
| Confidence nominal / bootstrap lower R | 95% / 0,733333 |
| Baseline no-trade / random / trend R | 0 / -0,05 / 0,154167 |
| Walk-forward folds | 7 |
| Verdict fixture / fixture negatif | PASS / FAIL |

Hash report internal: `b781461fa9d06062e210243f4cb12b159f63a69fb40e9cac60e42ea1ae648c9e`.  
Hash file bytes: `79f53261f07b1a4e60cfe7623789cc350fe56ab56040b0b2a020766a50f8561b`.  
File laporan sementara dihapus oleh TemporaryDirectory; hash dapat direproduksi, bukan klaim artefak mentah tersimpan.

## Reproduksi

Dari checkout source SHA di atas, PYTHONPATH=src, PYTHONDONTWRITEBYTECODE=1:
```text
python -m unittest discover -s tests/unit/research -p "test_validation*.py" -v
```
Untuk reproduksi hash fixture, tambahkan tests/unit/research ke PYTHONPATH dan jalankan Python berikut pada workspace development/testing (bukan ledger asli):
```python
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from katarina.research import validation as v
from test_validation import SPEC, SPLIT, COSTS, trades
def report():
    with TemporaryDirectory() as temp:
        root = Path(temp)
        reg = v.HypothesisRegistry(root / "registry.jsonl")
        hid = reg.register(SPEC, registered_utc=datetime(2026,1,1,tzinfo=timezone.utc))["hypothesis_id"]
        rows = trades(datetime(2026,1,5,tzinfo=timezone.utc),24,prefix="d")
        vault = v.HoldoutVault(rows,SPLIT,reg,root/"openings.jsonl",holdout_loader=lambda: [])
        r = v.evaluate_development(vault,hid,costs=COSTS,as_of=datetime(2026,7,10,tzinfo=timezone.utc))
        return r["report_sha256"],v.write_report(r,root/"report.json")
assert report() == report()
print(report())
```

## Batas dan handoff

Tes memverifikasi alat validasi dan mekanisme akses yang ditetapkan kode, bukan jaminan filesystem tidak bisa diakses oleh operator. Data dan biaya aktual broker masih perlu dibuktikan (#255). Holdout 70 sel asli (13 Okt 2026–30 Apr 2027) tetap terkunci; fixture sintetis tidak dihitung sebagai forward. Belum ada perubahan kode, risiko, deployment, atau kewenangan Level 0. Pengesahan formal dicatat di bawah. Data broker dan Time Machine adalah pekerjaan berikutnya, bukan syarat tambahan yang disisipkan ke empat kriteria alat Stage 1.

## Pengesahan formal

- Review teknis Claude pada `d940bed66419700d0d25d0ff17a10e026e7a6b94`: PASS; 32 tes dan kedua hash fixture direproduksi, inkonsistensi P5 roadmap diperbaiki. Review GitHub COMMENTED, bukan APPROVED karena akun sama.
- Owner menyetujui pengecualian khusus [PR #318](https://github.com/alfaauliau-katarinaAI/Katarina-AI/pull/318#issuecomment-7375898728); tidak mengubah aturan approval umum.
- [CI pra-merge 47086685067](https://github.com/alfaauliau-katarinaAI/Katarina-AI/actions/runs/47086685067) PASS; squash merge `52a721787891487af6f87238473521229da4a1f3` pada 3 Des 17:52:45 WIB; [CI main 47090432320](https://github.com/alfaauliau-katarinaAI/Katarina-AI/actions/runs/47090432320) Body/Ubuntu/Windows/KAT-CG-04 PASS. [Receipt manager #262](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/262#issuecomment-7376525804).
- Status `STAGE1_PASS`; bukan promosi strategi atau izin kenaikan Level 0. Holdout asli tetap terkunci; LIVE OFF.
