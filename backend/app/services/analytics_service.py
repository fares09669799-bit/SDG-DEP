import math
import statistics

from app.models.entities import DataSeriesPointORM

SCENARIO_TEMPLATES: list[dict[str, object]] = [
    {
        "id": "SHOCK_LIQUIDITY_15",
        "nameAr": "أزمة سيولة متصاعدة (+15% ضغط)",
        "nameEn": "Liquidity Crunch (+15% Stress)",
        "shockPct": 15.0,
        "descriptionAr": "يحاكي اتساع فجوة السوق الموازي وتشديد السيولة الأجنبية (معزول عن الإنتاج).",
        "descriptionEn": "Simulates widening parallel spread under FX liquidity tightening (isolated).",
    },
    {
        "id": "SHOCK_CORRIDOR_25",
        "nameAr": "صدمة إمدادات وحدود تجارية (+25% ضغط)",
        "nameEn": "Trade Corridor Disruption (+25% Stress)",
        "shockPct": 25.0,
        "descriptionAr": "اختبار إجهاد لصدمة هيكلية حادة عبر الممرات التجارية (استكشافي).",
        "descriptionEn": "Stress test for severe structural trade corridor disruption (exploratory).",
    },
    {
        "id": "POLICY_STABILIZATION_NEG10",
        "nameAr": "سيناريو استقرار وتدخل تنظيمي (-10% تخفيف)",
        "nameEn": "Policy Stabilization (-10% Easing)",
        "shockPct": -10.0,
        "descriptionAr": "يحاكي تباطؤ زخم التدهور نتيجة تدفقات منظمة وتقليص الفجوة.",
        "descriptionEn": "Simulates moderated depreciation momentum under regulatory stabilization.",
    },
]


def compute_economic_analytics(series: list[DataSeriesPointORM]) -> dict[str, object]:
    """Compute spread dynamics, rolling volatility, official-parallel correlation, and event impacts."""
    if len(series) < 2:
        return {
            "latestSpreadPct": 0.0,
            "avgSpreadPct": 0.0,
            "parallelVolatilityPct": 0.0,
            "officialParallelCorrelation": 0.0,
            "periodMetrics": [],
            "confirmedEvents": [],
        }

    official_vals = [p.official_rate for p in series]
    parallel_vals = [p.parallel_rate for p in series]
    spreads = [p.spread_pct for p in series]

    returns: list[float] = []
    for i in range(1, len(parallel_vals)):
        if parallel_vals[i - 1] > 0:
            returns.append(((parallel_vals[i] - parallel_vals[i - 1]) / parallel_vals[i - 1]) * 100.0)

    vol = round(statistics.pstdev(returns), 2) if len(returns) > 1 else round(abs(returns[0]), 2)

    # Pearson correlation between official and parallel levels
    mean_o = statistics.mean(official_vals)
    mean_p = statistics.mean(parallel_vals)
    num = sum((o - mean_o) * (p - mean_p) for o, p in zip(official_vals, parallel_vals))
    den_o = math.sqrt(sum((o - mean_o) ** 2 for o in official_vals))
    den_p = math.sqrt(sum((p - mean_p) ** 2 for p in parallel_vals))
    corr = round(num / (den_o * den_p), 3) if den_o > 0 and den_p > 0 else 0.0

    period_metrics = []
    for idx, pt in enumerate(series):
        mom_pct = 0.0
        if idx > 0 and series[idx - 1].parallel_rate > 0:
            mom_pct = round(
                ((pt.parallel_rate - series[idx - 1].parallel_rate) / series[idx - 1].parallel_rate) * 100.0,
                2,
            )
        period_metrics.append(
            {
                "date": pt.date,
                "officialRate": pt.official_rate,
                "parallelRate": pt.parallel_rate,
                "spreadPct": pt.spread_pct,
                "parallelMomentumPct": mom_pct,
                "epistemic": pt.epistemic,
            }
        )

    confirmed_events = [
        {
            "date": pt.date,
            "eventNote": pt.event_note,
            "spreadPct": pt.spread_pct,
            "epistemic": pt.epistemic,
        }
        for pt in series
        if pt.event_note
    ]

    return {
        "latestSpreadPct": round(spreads[-1], 2),
        "avgSpreadPct": round(statistics.mean(spreads), 2),
        "parallelVolatilityPct": vol,
        "officialParallelCorrelation": corr,
        "periodMetrics": period_metrics,
        "confirmedEvents": confirmed_events,
    }


def compute_backtest_replay(series: list[DataSeriesPointORM], horizon: str) -> dict[str, object]:
    """Generate out-of-sample rolling forecast replay vs realized parallel values."""
    scale = {"7d": 0.92, "30d": 1.0, "90d": 1.08, "6-12m": 1.18}.get(horizon, 1.0)
    points: list[dict[str, object]] = []
    abs_errs: list[float] = []
    sq_errs: list[float] = []

    for i in range(2, len(series)):
        prev2 = series[i - 2].parallel_rate
        prev1 = series[i - 1].parallel_rate
        actual = series[i].parallel_rate
        predicted = round(prev1 + (prev1 - prev2) * 0.95 * scale, 2)
        err = actual - predicted
        abs_errs.append(abs(err))
        sq_errs.append(err * err)
        points.append(
            {
                "date": series[i].date,
                "actualRate": actual,
                "predictedRate": predicted,
                "error": round(err, 2),
                "epistemic": series[i].epistemic,
            }
        )

    mae = round(statistics.mean(abs_errs), 2) if abs_errs else 0.0
    rmse = round(math.sqrt(statistics.mean(sq_errs)), 2) if sq_errs else 0.0
    return {
        "horizon": horizon,
        "mae": mae,
        "rmse": rmse,
        "points": points,
        "isDemo": True,
    }


def run_sandbox_scenario(
    series: list[DataSeriesPointORM],
    *,
    horizon: str,
    shock_pct: float,
    template_id: str | None = None,
) -> dict[str, object]:
    """
    Isolated counterfactual stress scenario.
    Never modifies production forecasts, AAM weights, or official early-warning states.
    """
    latest = series[-1].parallel_rate if series else 144.2
    base_drift = {"7d": 0.011, "30d": 0.036, "90d": 0.088, "6-12m": 0.186}.get(horizon, 0.036)
    baseline_end = round(latest * (1.0 + base_drift), 1)
    stressed_drift = base_drift * (1.0 + shock_pct / 100.0)
    stressed_end = round(latest * (1.0 + stressed_drift), 1)
    delta_pct = round(((stressed_end - baseline_end) / max(baseline_end, 1.0)) * 100.0, 2)

    return {
        "isolated": True,
        "nonProduction": True,
        "templateId": template_id or "CUSTOM_SHOCK",
        "horizon": horizon,
        "shockPct": shock_pct,
        "baselineMedian": baseline_end,
        "stressedMedian": stressed_end,
        "impactDeltaPct": delta_pct,
        "isDemo": True,
    }
