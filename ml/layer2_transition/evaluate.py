"""
PolicyPulse — Layer 2: Model Evaluation
Validation metrics, confusion matrix, and sanity checks.
"""

import pandas as pd
import numpy as np
from loguru import logger

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    accuracy_score,
    precision_score,
    recall_score,
)


def evaluate_model(
    y_true: pd.Series,
    y_pred: np.ndarray,
    features_df: pd.DataFrame,
    model=None,
) -> dict:
    """Comprehensive model evaluation.
    
    Returns metrics, confusion matrix, and sanity checks.
    """
    # Core metrics
    accuracy = accuracy_score(y_true, y_pred)
    f1_weighted = f1_score(y_true, y_pred, average="weighted")
    f1_macro = f1_score(y_true, y_pred, average="macro")
    precision = precision_score(y_true, y_pred, average="weighted")
    recall = recall_score(y_true, y_pred, average="weighted")

    # Per-class report
    report = classification_report(y_true, y_pred, output_dict=True)

    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred, labels=["Low", "Medium", "High"])

    # Sanity checks: verify that known-difficult states have more "High" risk districts
    sanity_checks = _run_sanity_checks(features_df)

    results = {
        "accuracy": round(accuracy, 4),
        "f1_weighted": round(f1_weighted, 4),
        "f1_macro": round(f1_macro, 4),
        "precision_weighted": round(precision, 4),
        "recall_weighted": round(recall, 4),
        "classification_report": report,
        "confusion_matrix": cm.tolist(),
        "confusion_labels": ["Low", "Medium", "High"],
        "sanity_checks": sanity_checks,
    }

    logger.info(
        f"Evaluation: Accuracy={accuracy:.4f}, "
        f"F1(weighted)={f1_weighted:.4f}, F1(macro)={f1_macro:.4f}"
    )

    return results


def _run_sanity_checks(features_df: pd.DataFrame) -> list[dict]:
    """Sanity check predictions against known patterns.
    
    Known patterns from news coverage and government reports:
    - Bihar, Jharkhand, UP have historically had higher transition friction
    - Kerala, Tamil Nadu, Andhra Pradesh tend to adapt faster
    - States with high fund utilization should have lower risk
    """
    checks = []

    if "risk_category" not in features_df.columns:
        return checks

    # Check 1: Slow-adapting states should have more High risk
    slow_states = {"BR", "JH", "UP", "AS"}
    slow = features_df[features_df["state_code"].isin(slow_states)]
    if len(slow) > 0:
        high_risk_pct = (slow["risk_category"] == "High").mean() * 100
        checks.append({
            "check": "Slow-adapting states have elevated risk",
            "states": list(slow_states),
            "high_risk_pct": round(high_risk_pct, 1),
            "passed": high_risk_pct > 20,
            "detail": (
                f"{high_risk_pct:.1f}% of districts in historically slow-adapting states "
                f"are classified as High risk"
            ),
        })

    # Check 2: Fast-adapting states should have more Low risk
    fast_states = {"KL", "TN", "AP", "KA"}
    fast = features_df[features_df["state_code"].isin(fast_states)]
    if len(fast) > 0:
        low_risk_pct = (fast["risk_category"] == "Low").mean() * 100
        checks.append({
            "check": "Fast-adapting states have lower risk",
            "states": list(fast_states),
            "low_risk_pct": round(low_risk_pct, 1),
            "passed": low_risk_pct > 30,
            "detail": (
                f"{low_risk_pct:.1f}% of districts in fast-adapting states "
                f"are classified as Low risk"
            ),
        })

    # Check 3: High utilization → lower risk
    if "fund_utilization_pct_mean" in features_df.columns:
        high_util = features_df[features_df["fund_utilization_pct_mean"] > 80]
        if len(high_util) > 0:
            low_risk_in_high_util = (high_util["risk_category"] == "Low").mean() * 100
            checks.append({
                "check": "High-utilization districts have lower risk",
                "n_districts": len(high_util),
                "low_risk_pct": round(low_risk_in_high_util, 1),
                "passed": low_risk_in_high_util > 30,
                "detail": (
                    f"Among {len(high_util)} districts with >80% utilization, "
                    f"{low_risk_in_high_util:.1f}% are Low risk"
                ),
            })

    passed = sum(1 for c in checks if c.get("passed", False))
    total = len(checks)
    logger.info(f"Sanity checks: {passed}/{total} passed")

    return checks
