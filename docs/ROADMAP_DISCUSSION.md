# MEETING — keputusan terbuka Katarina AI

**29 Desember 2026 — Yura.** Hanya keputusan yang masih membutuhkan keputusan Owner/manager. Antrean implementasi ada pada [ROADMAP](ROADMAP.md) dan [#262](https://github.com/alfaauliau-katarinaAI/Katarina-AI/issues/262). Snapshot di [PROJECT_STATUS](PROJECT_STATUS.md); perbaikan terverifikasi di [REPAIR_HISTORY](REPAIR_HISTORY.md). Konstitusi dan aturan tetap Owner tidak berubah. Riwayat, seluruh keputusan D7/D8/D9/D10-K1–K27, kutipan, tanggapan, dan audit awal utuh pada [snapshot Git sebelum perapian](https://github.com/alfaauliau-katarinaAI/Katarina-AI/blob/258bbcddf20728689b08974b83131f73cc13a2ae/docs/ROADMAP_DISCUSSION.md). Riwayat bukan perintah untuk mengeksekusi ulang.

## Agenda terbuka / ditangguhkan

| ID | Keputusan yang masih diperlukan | Kapan |
|---|---|---|
| A0-TRUST | Owner menetapkan trust store dan reviewer/authority yang berbeda; verifikasi bukti historis broker, bukan attestation buatan manager | A0, #255 |
| D2 | Aktivasi measured_inputs perlu perbandingan kelas A dan izin promosi; tetap mode legacy/shadow sampai sah | A2/A3 |
| D7 governance | Verifikasi admin bahwa approval independen, required CI dan stale approval benar-benar enforced; bukti review bukan COMMENTED saja | sebelum merge yang memerlukannya; tidak melemahkan D7-M14 |
| WP6 | Startup recovery/autologon dan native reboot test belum terbukti; rencana risiko, backup/rollback dan izin window khusus | A0 operasional; tidak reboot otomatis |
| D9 per-symbol sessions | Jadwal quote/trade broker efektif dan bukti historis per simbol belum lengkap; preview belum aktif | A0 data |
| U2 | Race account-switch Python order_send; bukti EA MQL5 lifecycle/in-flight/replay dan rekonsiliasi sebelum REAL | A3/A5; tidak mengaktifkan akun |
| Website | Pemisahan repo situs hanya setelah hosting terbukti dari repo baru dan Owner menyetujui, tanpa biaya tambahan | di luar critical path; ditangguhkan |

## Keputusan final, bukan agenda

- Visi agentic D4 telah masuk A0–A5 pada ROADMAP; WP14 merged melalui #322. A0 saja aktif.
- D7-M13/M14/M15: keputusan NTP dengan backup/rollback, review independen + required CI, rollover prospektif tetap berlaku; catatan lengkap pada snapshot Git dan REPAIR_HISTORY.
- D8: 17:00 New York −15/+30 berlaku 5–10 Nov 2026. D9: −15/+60 mulai 11 Nov 00:00 UTC; cutoff 3 Nov 15:18:14 UTC, ambang 98%, denominator dan ledger tidak berubah. Stage 0 PASS 9/9 3 Des, tidak perlu mengulang acceptance.
- D10-K1–K27: BUY dan SELL terpisah, preregistrasi, aturan strategi dan bukti broker mengikuti [SIX_CANDIDATE_PREREGISTRATION_SPEC](research/SIX_CANDIDATE_PREREGISTRATION_SPEC_20261104.md), [simulator contract](research/SIX_CANDIDATE_EXECUTION_SIMULATOR_CONTRACT_20261104.md), serta snapshot keputusan lengkap. Usulan lama yang bertentangan dengan keputusan final tidak berlaku. Tidak ada strategi baru atau perubahan parameter dari perapian ini.
- Owner 29 Des: existing VPS saja, maintenance terkontrol selesai dan rollback 100k diverifikasi; bukan izin bulk, reboot, order, holdout, promosi, deploy atau risk change.

## KEPUTUSAN MT5 universal — 13 November 2026 (Owner, chat dengan Claude 02:23–02:27 WIB)

Kandidat executor universal ada di branch `codex/mt5-universal-audit-handoff-20261113` (PR draft #309, audit Claude di PR).

| No | Keputusan Owner | Kutipan / batas |
|---|---|---|
| U1 | Kemampuan penuh LIVE dan DEMO dibuka di software | "aku ingin katarina memiliki kemampuan penuhnya dilive atau demo jadi buka semua kemampuannya". Risk Governor, kill switch, identitas akun dan persetujuan per akun + hash strategi (batas risiko, masa berlaku) tetap wajib; kemampuan ≠ aktivasi |
| U2 | Arsitektur pengirim order lewat EA MQL5 dengan intent terikat akun disetujui | "ya di setujui". P0 (race Python `order_send`) tetap terbuka sampai bukti lifecycle/in-flight/replay di terminal DEMO |
| U3 | P-0001 disetujui untuk perubahan software executor saja | "oke untu p-0001 aku menyetujui". Catatan agen tanggal 12 Nov diganti; tidak mengaktifkan akun/strategi |
| U4 | Uji terminal (ganti akun, order DEMO) memakai terminal yang sama dengan observasi, **setelah Stage 0 selesai** | "gabungkan saja dengan observasi stage 0" lalu "untuk uji terminal kita bisa tunggu dia selesai" |
| U5 | Owner ingin uji strategi | "namun aku ingin uji strategi juga". Data development sebelum cutoff 13 Okt; holdout tetap terkunci |

Status: `POLICY_DECIDED_CAPABILITY_OPEN`, `P0_OPEN`, `NO_ACCOUNT_OR_STRATEGY_ACTIVATED`, `STAGE0_IN_PROGRESS`. Belum merge/deploy.


**Status terbaru atas catatan historis universal:** Stage 0 kemudian PASS; kemampuan software telah masuk main dengan authorization kosong. P0 U2 tetap terbuka. Tidak ada aktivasi atau deployment dari perapian ini.

## Cara membuka topik

Tulis ID, masalah, bukti, opsi, pertanyaan, keputusan pihak berwenang, dan paket yang menerima tindak lanjut. Setelah keputusan final, pindahkan keputusan ke ROADMAP/kontrak yang berwenang dan keluarkan item dari agenda; versi sebelumnya tetap di Git.
