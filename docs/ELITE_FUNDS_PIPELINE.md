# Elite Funds — Script Pipeline

How the scripts in `scripts/` connect. Worked **backwards** from `Elite Funds.ipynb`.

This doc describes **scripts**, not checked-in data. Running the pipeline creates intermediate files on disk.

---

## What Elite Funds produces

`Elite Funds.ipynb` exports a **filtered + ranked top-N fund list** (default top 20) for a chosen month.

It is **not** the rolling win-rate “elite performers” analysis that lives elsewhere under Asset Allocation notebooks.

### Active cells

| Cell | Status | Role |
|------|--------|------|
| 0 | Commented | Legacy filter path |
| 1 | Active | `get_top_20_funds_backtester_logic()` |
| 2 | Active | `TopFundsSelector` |

**Reads:** composite-ranked master table produced by Strategy Backtesting (cells 1–2).  
**Writes:** e.g. `top_20_funds.csv`.

### Selection logic (summary)

1. One monthly `Date` snapshot  
2. Filters: min history, min AUM, relative drawdown / excess vol bounds, optional hit ratios  
3. Name rules: growth schemes; exclude direct / liquid / debt / index / etc.  
4. Rank by composite `rank` (fallback CAGR 5Y)

---

## Script dependency graph

```mermaid
flowchart TB
  EF["10 Elite Funds.ipynb"]
  SB["09 Strategy Backtesting.ipynb<br/>cells 1–2 only"]
  FT["08 Final Table Script.ipynb<br/>cells 1–4 only"]
  MG["07 Merge All Fund Metrics.ipynb"]
  NP["04 New Performance Metrics.ipynb"]
  VOL["05 volatility_monthly_2.py"]
  NI["06 New Nifty Metrics.ipynb"]
  AUM["03 Fetch AUM Data"]
  RF["02 Refine NAV"]
  FE["01 Final Fetch All NAVs"]
  INC["Incremental Update.ipynb<br/>optional maintenance"]

  FE --> RF
  RF --> NP
  RF --> VOL
  RF --> MG
  AUM --> MG
  NP --> MG
  VOL --> MG
  NI --> FT
  MG --> FT
  FT --> SB
  SB --> EF
  INC -.-> FE
  INC -.-> RF
  INC -.-> NP
  INC -.-> VOL
```

---

## Run order (canonical)

| # | Script | Run | Feeds |
|---|--------|-----|-------|
| 1 | `Final Fetch All NAVs (1).ipynb` | Active fetch cell (5 or 6) | Refine NAV |
| 2 | `Refine NAV and Leaner Table Final (1).ipynb` | **Cell 2** | Performance, volatility, merge |
| 3 | `Fetch AUM Data - Final  (1).ipynb` | New API / incremental path | Merge |
| 4 | `New Performance Metrics.ipynb` | Cell 2 | Merge |
| 5 | `volatility_monthly_2.py` | Full script | Merge |
| 6 | `New Nifty Metrics.ipynb` | Fetch if needed → monthly → metrics | Final Table |
| 7 | `Merge All Fund Metrics.ipynb` | Cell 0 → cell 2 | Final Table |
| 8 | `Final Table Script.ipynb` | **Cells 1→2→3→4** | Strategy Backtesting |
| 9 | `Strategy Backtesting.ipynb` | **Cells 1→2** (list); **3→4** (backtester) | Elite Funds + understanding |
| 10 | `Elite Funds.ipynb` | Cell 1 and/or 2 | CSV output |

Optional: `Incremental Update.ipynb` after the first full build.

The **strategy backtester** (cells 3–4) is packaged deliberately: it reuses the Elite filter/rank logic in a rolling portfolio so you can see *why* funds get chosen. Latest file only — no Copy notebooks.

---

## Not in this package

- Multi-index, Asset Allocation, Ratings, Fund-to-Sell, iNAV, CAMS, agents (separate packages)  
- Duplicate / copy notebooks (`Strategy Backtesting-Copy*`, `Untitled*`, old merge/hit-ratio scripts)  
- `New Volatility.ipynb` — superseded by `volatility_monthly_2.py`  
- `Lean Data.ipynb` — not on the elite path  

---

## Open-source caveats

1. **Composite weights** in Strategy Backtesting cell 2 currently put essentially all weight on normalized 3Y CAGR — review before publishing as a multi-factor ranker.  
2. **AUM**: older AMFI API cells are marked broken; use the newer API / incremental updater.  
3. Notebooks still contain research-era cell clutter; `docs/SCRIPTS.md` says which cells matter.  
4. External deps: AMFI NAV + AUM APIs; Nifty 500 history source used by New Nifty Metrics.
