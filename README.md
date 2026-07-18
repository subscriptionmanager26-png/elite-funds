# Elite Funds

Open-source pipeline for selecting **Elite Funds** — a filtered, ranked list of Indian mutual funds built from AMFI NAV history, AUM, risk metrics, and Nifty 500-relative performance.

This folder contains **scripts and documentation only** (no data tables). Intermediate datasets are produced when you run the pipeline.

## Quick start (run order)

| Step | Script | Purpose |
|------|--------|---------|
| 1 | `scripts/Final Fetch All NAVs (1).ipynb` | Download AMFI NAV history |
| 2 | `scripts/Refine NAV and Leaner Table Final (1).ipynb` | Clean NAVs → monthly returns |
| 3 | `scripts/Fetch AUM Data - Final  (1).ipynb` | Download / update AUM |
| 4 | `scripts/New Performance Metrics.ipynb` | CAGR & drawdowns |
| 5 | `scripts/volatility_monthly_2.py` | Volatility, Sharpe, Sortino |
| 6 | `scripts/New Nifty Metrics.ipynb` | Nifty 500 metrics |
| 7 | `scripts/Merge All Fund Metrics.ipynb` | Merge fund tables |
| 8 | `scripts/Final Table Script.ipynb` | Vs-Nifty diffs, hit ratios, history |
| 9 | `scripts/Strategy Backtesting.ipynb` | Z-normalize + composite rank + **strategy backtester** |
| 10 | `scripts/Elite Funds.ipynb` | Filter & export top funds |

The backtester (Strategy Backtesting cells 3–4) is **intentionally included** — it shows how the same filters/ranking that define Elite Funds behave over time in a portfolio. Latest notebook only (`Strategy Backtesting.ipynb`, Mar 2026); Copy1/Copy2/OPTIMISATION TRIAL are not packaged.

Optional maintenance: `scripts/Incremental Update.ipynb`

## Documentation

- [Pipeline & dependency graph](docs/ELITE_FUNDS_PIPELINE.md) — how scripts connect (worked backwards from Elite Funds)
- [Script catalog](docs/SCRIPTS.md) — what each file does, which cells to run

## Layout

```
Elite Funds/
├── README.md
├── .gitignore
├── docs/
│   ├── ELITE_FUNDS_PIPELINE.md
│   └── SCRIPTS.md
└── scripts/
    ├── Final Fetch All NAVs (1).ipynb
    ├── Refine NAV and Leaner Table Final (1).ipynb
    ├── Fetch AUM Data - Final  (1).ipynb
    ├── New Performance Metrics.ipynb
    ├── volatility_monthly_2.py
    ├── New Nifty Metrics.ipynb
    ├── Merge All Fund Metrics.ipynb
    ├── Final Table Script.ipynb
    ├── Strategy Backtesting.ipynb
    ├── Elite Funds.ipynb
    └── Incremental Update.ipynb
```

## Notes for open-source

- Notebooks still use original research filenames; cell-level guidance is in `docs/SCRIPTS.md`.
- Composite ranking weights in Strategy Backtesting currently emphasize **3Y CAGR** — review before treating as a multi-factor score.
- AUM fetch: older AMFI API cells are marked broken; use the newer API cells / incremental updater.
- Data artifacts (`.pkl`, large `.csv`) are gitignored; regenerate locally by running the scripts.
