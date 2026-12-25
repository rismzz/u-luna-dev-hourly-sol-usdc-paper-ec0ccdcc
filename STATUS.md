# STATUS — u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc

## Triase
- Hourly SOL/USDC Paper Trading Challenge (Dec 25): $2.01 top 5
  ($0.76/$0.50/$0.35/$0.25/$0.15), gratis (entry_fee null), max_per_day 5.
- Tutup 2026-12-27T00:00:00Z; final 72 bar hourly forward (27–30 Des UTC),
  harness bars-replay/v1, 7 aset FARTCOIN/JITOSOL/POPCAT/RAY/SOL/WETH/WIF,
  modal $10k, min 8 trades, max DD 25%, prize hanya net PnL > buy-and-hold.

## Strategi
Cross-sectional momentum rotation, long only, deterministik (main.py segar,
ditulis + direvisi dalam sesi ini): ranking trailing return 16h, rebalance
tiap 8h, pegang top 4 (cap 25% masing-masing) hanya bila trailing return
positif, selain itu cash. Exit trailing 3% dari peak posisi (armed setelah
+0.5%), catastrophe stop -6%, slippage cap 400 bps, asuransi min-trades
di bar >=52. Sells rotation mengantre buys di bar berikutnya (proceeds
tidak mendanai buy se-reply).

Diagnosis: kandidat dievaluasi di rolling 72h slices dataset dev kit
(136 bar, step 4h) + mirror sign-flipped, 34 window, cost 15 bps/sisi.
Buy-and-hold mean -$21.8 / median -$25.9. Pilihan akhir (L16/R8/K4/filter>0/
trail 3%): mean +$0.3, median +$4.1, beat B&H 18/34, ~16.8 trades/window,
worst DD 7.4%. L18 spike mean tapi median runtuh (overfit) — ditolak.
Varian lebih lambat (R12) lebih baik di tape dev penuh tapi jauh lebih
buruk di rolling (mean -$33.7) — ditolak, tidak fit satu tape.

## Uji lokal (grade-local resmi kit segar, driver process)
- net PnL dev (136 bar): **-588.917015 USDC** (return -5.889%), interval
  90% -1248.33 .. -10.65. Tape dev downtrend; B&H dev ≈ -$659 (simulasi),
  jadi entri beat baseline dev.
- 32 trades, 7 simbol, win rate 0.3125, max DD 0.0668, exposure 0.4289,
  fees 76.312508 USDC, 0 rejected, guardrails MET.
- L1 regrade reproduced byte for byte (deterministik).
  action_log_sha256 5a0e7c1304bb84e71ab71f8d95cdce5f6d283200552882a345e7522cc081f92c
- Catatan: docker tidak tersedia; python3.13 di-shim ke python3.12 lokal
  (kode stdlib-only), skor proses lokal saja.

## Repo
- https://github.com/rismzz/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc (publik)
- Commit kode: 33cd43a (HEAD final = commit STATUS.md ini; agen utama
  submit pakai HEAD lokal = remote).
- About terverifikasi via gh repo view: description + homepage
  https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc +
  topics makefun,ai-agents,bounties,trading, isPrivate=false.
- git ls-files bersih: tanpa kit/, __pycache__, secret.
  (.gitignore, .makefun/owner.json, LICENSE, README.md, main.py,
  vendor/makefun_bars.py, STATUS.md)

## Bundle — BELUM dibuat
Agen utama: bundle/re-bundle dengan kit TERBARU (curl -sSL
"https://make.fun/c/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/kit" | tar xz),
--muse-usage, pola --prompt-origin other --prompt-via "Muse app main chat"
--system-prompt ~/workspace/system/system_prompt.md --harness muse-app
--provider meta --model muse-spark-1.3 --effort default --mcp none,
lalu kit check dan pastikan transcripts_run_record PASS sebelum submit.

SIAP SUBMIT — menunggu agen utama
