# Script catalog

All files live in `../scripts/`. Filenames are the research originals for provenance.

---

## 01 — `Final Fetch All NAVs (1).ipynb`

**Purpose:** Download historical scheme NAVs from AMFI into a local history store.

**Run:** Active fetch cells (typically 5 or 6). Older cells may be fully commented.

**Maintenance:** Prefer `Incremental Update.ipynb` cell 0 after the first full download.

---

## 02 — `Refine NAV and Leaner Table Final (1).ipynb`

**Purpose:** Clean raw NAVs (zeros, gaps, corporate actions) and build **monthly** NAV / returns.

**Run:** **Cell 2 only** for the elite pipeline.

| Cell | Needed? |
|------|---------|
| 0 | No — daily processed NAV side path |
| 1 | No — lean daily extract |
| 2 | **Yes** — monthly processor |
| 3 | No — helpers / inspection |

---

## 03 — `Fetch AUM Data - Final  (1).ipynb`

**Purpose:** Fetch scheme AUM time series from AMFI.

**Run:** Newer API cells / incremental updater (cell 11). Cells 0–7 are legacy and marked broken after an AMFI API change.

**Note:** Downstream merge expects the AUM artifact under the conventional name used by `Merge All Fund Metrics.ipynb` — if the new API writes a `*_new` file, rename or point the merge input accordingly.

---

## 04 — `New Performance Metrics.ipynb`

**Purpose:** CAGR and maximum drawdown metrics from monthly NAV data.

**Run:** Cell 2 (simplified CAGR/drawdown calculator).

---

## 05 — `volatility_monthly_2.py`

**Purpose:** 1Y / 3Y / 5Y volatility, downside volatility, Sharpe, Sortino.

**Run:** `python volatility_monthly_2.py` from a working directory that has the monthly NAV artifact (or edit paths in the script).

**Why this file:** Prefer over older `volatility_monthly.py` / Copy variants (Sortino / decimal fixes).

---

## 06 — `New Nifty Metrics.ipynb`

**Purpose:** Nifty 500 daily → monthly returns → performance metrics aligned with fund metric columns.

**Run:**

1. Cell 0 — fetch index history if you do not already have daily closes  
2. Cell 2 — monthly returns  
3. Cell 4 — performance metrics  

Commented cells are older Nifty 50 / alternate paths.

---

## 07 — `Merge All Fund Metrics.ipynb`

**Purpose:** Join monthly NAV, CAGR/drawdown, risk metrics, and AUM on `Scheme Code` + `Date`, then forward-fill AUM lag.

**Run:** Cell 0 (merge) → Cell 2 (AUM forward-fill).

---

## 08 — `Final Table Script.ipynb`

**Purpose:** Build the master analysis table Elite ranking sits on.

**Run only cells 1–4:**

| Cell | Role |
|------|------|
| 1 | Merge fund table with Nifty metrics |
| 2 | Fund − Nifty differentials (excess return, relative drawdown, excess vol, …) |
| 3 | Hit ratios vs Nifty |
| 4 | Operational history (months since inception) |

**Do not need for Elite:** cells 10+ (regular/growth/equity subsets, star ratings, TER, latest-month product exports).

---

## 09 — `Strategy Backtesting.ipynb`

**Purpose:** Date-wise z-normalization, composite ranking, and the **strategy backtester** that applies the same selection rules used for Elite Funds.

This is the **latest** backtester notebook (Mar 2026). Older copies (`Strategy Backtesting-Copy1/Copy2`, `OPTIMISATION TRIAL`) are not included.

| Cell | Role | Needed for |
|------|------|------------|
| 0 | Inspection only | — |
| 1 | Z-normalize metrics | Elite list + backtester |
| 2 | Composite score + `rank` | Elite list + backtester |
| 3 | Optimized monthly strategy backtester | **Understanding Elite selection** (kept on purpose) |
| 4 | Portfolio performance analysis (derivative of backtester) | Understanding / reporting |
| 5 | Older backtester variant | Commented — ignore |

**Minimum to build the elite table:** cells 1–2.  
**Recommended to understand selection:** also run cells 3–4.

---

## 10 — `Elite Funds.ipynb`

**Purpose:** Apply investment filters and export top-N funds.

**Run:** Cell 1 and/or cell 2 (cell 2 is the cleaner class API).

---

## Optional — `Incremental Update.ipynb`

**Purpose:** Append recent NAVs and refresh metrics/risk without a full history rebuild.

| Cell | Role |
|------|------|
| 0 | Incremental NAV fetch |
| 1 | Incremental monthly NAV processing |
| 2 | Incremental performance metrics |
| 3 | Incremental risk metrics |

---

## Dependency one-liner

```
Fetch NAVs → Refine monthly → (Performance + Volatility + AUM + Nifty)
  → Merge → Final Table (diffs / hit / history)
  → Normalize + Rank → Elite Funds CSV
  → (optional) Strategy backtester cells 3–4 to validate selection over time
```
