# SDG-DeP — Product Vision & Research Methodology (`docs/product-vision-and-methodology.md`)

## 1. Identity & Mission
**SDG-DeP** (*Sudanese Pound Devaluation Predictor*) is an AI-powered economic research and early-warning intelligence platform—not a conventional financial trading dashboard. It prioritizes scientific credibility, uncertainty quantification, data provenance, and institutional governance.

## 2. Core Research Objectives
1. **Early Warning:** Detect heightened probability of severe currency devaluation ahead of full price realization, explicitly distinguishing `Validated` thresholds from `Experimental` thresholds.
2. **Exchange-Rate Forecasting:** Produce probabilistic forecasts across four research horizons:
   - `7d` (Short-term tactical momentum)
   - `30d` (Monthly liquidity & parallel spread pressure)
   - `90d` (Quarterly macro-regime trajectory)
   - `6–12m exploratory` (Long-range structural exploration, always labeled high-uncertainty / exploratory)
3. **Severe Devaluation Risk Assessment:** Quantify tail risk alongside regime state and model disagreement.

## 3. Strict Epistemic Taxonomy
### Data States (Must be visually & structurally distinct everywhere)
- **Observed (`Observed`):** Raw documented measurement from a named source at time $t$.
- **Estimated (`Estimated`):** Imputed or proxy-estimated value filling observation gaps.
- **Derived (`Derived`):** Computed indicator (e.g., parallel market spread, rolling volatility, monetary pressure index).
- **Revised (`Revised`):** Historical value updated after initial publication, preserved alongside prior `Data Vintage` snapshots.

### Output Classes
- **Historical Observations** vs. **Model Forecasts** vs. **Early-Warning Signals** vs. **Confirmed Historical Events**.

## 4. Phase 1 Demonstration Data Rule
All numeric values displayed during Phase 1 (before live backend & verified econometric ingestion) MUST be clearly labeled `DEMO` and MUST NOT be represented as actual Sudanese market observations or validated forecasts.
