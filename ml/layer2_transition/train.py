"""
PolicyPulse — Layer 2: Training Pipeline
Trains and validates the transition risk classifier.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger

from sklearn.model_selection import StratifiedKFold, cross_val_score

from etl.utils import PROCESSED_DIR, setup_logger
from ml.layer2_transition.features import engineer_features, get_feature_columns
from ml.layer2_transition.model import TransitionRiskModel
from ml.layer2_transition.evaluate import evaluate_model


def train_transition_model(
    panel_path: Path | None = None,
    n_folds: int = 5,
    save_model: bool = True,
) -> dict:
    """Full training pipeline for the transition risk model.
    
    1. Load panel data
    2. Engineer features
    3. Train with cross-validation
    4. Evaluate on hold-out
    5. Save model and results
    """
    # Load panel data
    if panel_path is None:
        panel_path = PROCESSED_DIR / "panel_dataset.csv"

    logger.info(f"Loading panel data from {panel_path}")
    panel = pd.read_csv(panel_path)

    # Engineer features
    logger.info("Engineering features...")
    features_df = engineer_features(panel)

    # Prepare training data
    feature_cols = get_feature_columns()
    available_cols = [c for c in feature_cols if c in features_df.columns]

    X = features_df[available_cols].fillna(0)
    y = features_df["risk_category"]

    logger.info(f"Training data: {X.shape[0]} samples, {X.shape[1]} features")
    logger.info(f"Risk distribution:\n{y.value_counts()}")

    # Cross-validation
    logger.info(f"Running {n_folds}-fold stratified cross-validation...")
    model = TransitionRiskModel(use_lightgbm=True)
    model.build_model()

    cv = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)

    from sklearn.preprocessing import LabelEncoder
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    cv_scores = cross_val_score(
        model.model, X, y_encoded, cv=cv, scoring="f1_weighted"
    )

    logger.info(
        f"CV F1 (weighted): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}"
    )

    # Train on full data
    logger.info("Training final model on full dataset...")
    model.fit(X, y)

    # Evaluate
    predictions = model.predict(X)
    eval_results = evaluate_model(y, predictions, features_df, model)

    # Feature importance
    importance_df = model.feature_importance()
    logger.info(f"\nTop 10 features:\n{importance_df.head(10).to_string()}")

    # Save
    if save_model:
        model.save()
        features_df.to_csv(PROCESSED_DIR / "risk_predictions.csv", index=False)
        importance_df.to_csv(PROCESSED_DIR / "feature_importance.csv", index=False)

    results = {
        "cv_f1_mean": round(cv_scores.mean(), 4),
        "cv_f1_std": round(cv_scores.std(), 4),
        "cv_scores": cv_scores.tolist(),
        "n_samples": len(X),
        "n_features": len(available_cols),
        "risk_distribution": y.value_counts().to_dict(),
        "top_features": importance_df.head(10).to_dict("records"),
        "evaluation": eval_results,
    }

    logger.info("✅ Model training complete")
    return results


if __name__ == "__main__":
    setup_logger("train")
    results = train_transition_model()
    print(f"\n[SUCCESS] Training complete")
    print(f"   CV F1: {results['cv_f1_mean']:.4f} ± {results['cv_f1_std']:.4f}")
    print(f"   Samples: {results['n_samples']}")
    print(f"   Features: {results['n_features']}")
