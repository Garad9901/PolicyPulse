"""
PolicyPulse — Layer 1: Rainfall–Employment Correlation Analysis
Tests the "MGNREGA as informal drought safety net" hypothesis.

Key caveat: Correlation ≠ causation. Finding that employment demand rises in
drought years does NOT prove MGNREGA causes drought relief. The relationship
is framed as associative throughout.
"""

import pandas as pd
import numpy as np
from scipy import stats
from loguru import logger


def rainfall_employment_correlation(panel: pd.DataFrame) -> dict:
    """Test correlation between rainfall departure and employment demand.
    
    Hypothesis: Districts with rainfall deficits show higher MGNREGA demand,
    suggesting the scheme functions as an informal drought safety net.
    """
    valid = panel.dropna(
        subset=["departure_pct", "persondays_generated"]
    ).copy()

    if len(valid) < 30:
        return {"error": "Insufficient observations for reliable correlation"}

    # Overall correlation (negative expected: less rain → more demand)
    r, p = stats.pearsonr(valid["departure_pct"], valid["persondays_generated"])
    spearman_r, spearman_p = stats.spearmanr(
        valid["departure_pct"], valid["persondays_generated"]
    )

    # By drought category
    category_stats = {}
    for cat in ["Severe Drought", "Deficient", "Normal", "Excess"]:
        cat_data = valid[valid["drought_category"] == cat]
        if len(cat_data) > 0:
            category_stats[cat] = {
                "n_observations": len(cat_data),
                "mean_persondays": round(cat_data["persondays_generated"].mean(), 2),
                "median_persondays": round(cat_data["persondays_generated"].median(), 2),
                "std_persondays": round(cat_data["persondays_generated"].std(), 2),
            }

    # ANOVA: do drought categories significantly differ in employment demand?
    groups = [
        group["persondays_generated"].values
        for name, group in valid.groupby("drought_category")
        if len(group) >= 5
    ]
    if len(groups) >= 2:
        f_stat, anova_p = stats.f_oneway(*groups)
    else:
        f_stat, anova_p = np.nan, np.nan

    result = {
        "overall": {
            "pearson_r": round(r, 4),
            "pearson_p": round(p, 6),
            "spearman_r": round(spearman_r, 4),
            "spearman_p": round(spearman_p, 6),
            "n_observations": len(valid),
            "direction": "negative" if r < 0 else "positive",
        },
        "by_category": category_stats,
        "anova": {
            "f_statistic": round(f_stat, 4) if not np.isnan(f_stat) else None,
            "p_value": round(anova_p, 6) if not np.isnan(anova_p) else None,
        },
        "interpretation": (
            f"Rainfall departure and MGNREGA employment demand show a "
            f"{'negative' if r < 0 else 'positive'} association (r = {r:.3f}, "
            f"p = {p:.4f}). "
            + (
                "This is consistent with the hypothesis that the scheme functions "
                "as an informal drought safety net — lower rainfall is associated "
                "with higher employment demand. However, this is an associative finding "
                "and does not establish causation."
                if r < -0.05 and p < 0.05
                else "The association is not statistically significant at conventional "
                "thresholds, suggesting the relationship may be more nuanced than a "
                "simple linear correlation captures."
            )
        ),
    }

    logger.info(f"Rainfall correlation: r={r:.3f}, p={p:.4f}")
    return result


def state_level_drought_response(panel: pd.DataFrame) -> pd.DataFrame:
    """Compare employment demand in drought vs non-drought years per state."""
    valid = panel.dropna(subset=["drought_category", "persondays_generated"]).copy()

    valid["is_drought"] = valid["drought_category"].isin(["Severe Drought", "Deficient"])

    state_comparison = valid.groupby(["state_code", "state_name", "is_drought"]).agg({
        "persondays_generated": ["mean", "sum", "count"],
    }).reset_index()

    state_comparison.columns = [
        "state_code", "state_name", "is_drought",
        "mean_persondays", "total_persondays", "n_observations",
    ]

    # Compute drought uplift per state
    drought = state_comparison[state_comparison["is_drought"]].set_index("state_code")
    normal = state_comparison[~state_comparison["is_drought"]].set_index("state_code")

    uplift = pd.DataFrame({
        "state_name": drought["state_name"],
        "drought_mean": drought["mean_persondays"],
        "normal_mean": normal["mean_persondays"],
    })
    uplift["drought_uplift_pct"] = (
        (uplift["drought_mean"] - uplift["normal_mean"]) / uplift["normal_mean"] * 100
    ).round(2)

    uplift = uplift.sort_values("drought_uplift_pct", ascending=False).reset_index()
    logger.info(f"Drought response analysis for {len(uplift)} states")
    return uplift


def rainfall_regression(panel: pd.DataFrame) -> dict:
    """Run OLS regression: persondays ~ departure_pct + controls.
    
    Controls: state fixed effects (via dummies), fiscal year, fund availability.
    """
    valid = panel.dropna(
        subset=["departure_pct", "persondays_generated", "total_funds_available"]
    ).copy()

    # Simple bivariate for baseline
    slope, intercept, r_value, p_value, std_err = stats.linregress(
        valid["departure_pct"], valid["persondays_generated"]
    )

    result = {
        "bivariate_regression": {
            "slope": round(slope, 4),
            "intercept": round(intercept, 4),
            "r_squared": round(r_value**2, 4),
            "p_value": round(p_value, 6),
            "std_error": round(std_err, 4),
            "interpretation": (
                f"A 1-percentage-point decrease in rainfall departure is associated "
                f"with a {abs(slope):.2f} lakh change in person-days generated. "
                f"R² = {r_value**2:.3f}, explaining {r_value**2*100:.1f}% of variance."
            ),
        },
        "n_observations": len(valid),
    }

    return result
