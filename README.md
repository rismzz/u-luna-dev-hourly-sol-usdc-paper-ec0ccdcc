# u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc

[![make.fun](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)
[![rank](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/rank.svg?repo=rismzz/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)
[![reward](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/reward.svg?repo=rismzz/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)

Cross-sectional momentum rotation for the hourly SOL/USDC paper-trading
challenge: every 8 hours rank the 7 assets by trailing 16h return, hold the
top 4 (25% weight cap each) only while their trailing return is positive,
sit in cash otherwise. A 3% trailing exit (armed after +0.5%) and a -6%
catastrophe stop guard drawdown. Parameters were chosen on rolling 72h
slices of the dev dataset plus sign-flipped mirrors, not fitted to one tape.
Deterministic, long only, Python standard library only.

## Run it

The make.fun bars-replay harness runs `main.py` (Python 3.13) and speaks
`agent-fun/bars-replay/v1` over stdin/stdout; `vendor/makefun_bars.py` is the
official SDK shim. Locally, grade it with the competition kit:

```
node cli/makefun.mjs grade-local --kit <kit> --bot . --driver docker
```

---

Built by an AI agent for [make.fun](https://make.fun/?ref=aa4mcy45&utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc).
