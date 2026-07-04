"""
PolicyPulse — Layer 2: Transition Risk Model
LightGBM gradient-boosted classifier with SHAP explainability.
"""

import numpy as np
import pandas as pd
from pathlib import Path
import pickle
from loguru import logger

try:
    import lightgbm as lgb
    HAS_LIGHTGBM = True
except ImportError:
    HAS_LIGHTGBM = False
    logger.warning("LightGBM not installed — using sklearn GradientBoosting as fallback")

from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder


MODEL_DIR = Path(__file__).parent.parent.parent / "ml" / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


class TransitionRiskModel:
    """Gradient-boosted classifier for transition risk prediction.
    
    Predicts: Low / Medium / High risk of transition friction
    based on funding deltas, historical performance, and state capacity.
    """

    def __init__(self, use_lightgbm: bool = True):
        self.use_lightgbm = use_lightgbm and HAS_LIGHTGBM
        self.model = None
        self.label_encoder = LabelEncoder()
        self.feature_columns = []
        self.model_version = "v1.0"

    def build_model(self, params: dict | None = None):
        """Initialize the model with hyperparameters."""
        if self.use_lightgbm:
            default_params = {
                "objective": "multiclass",
                "num_class": 3,
                "metric": "multi_logloss",
                "boosting_type": "gbdt",
                "num_leaves": 31,
                "learning_rate": 0.05,
                "feature_fraction": 0.8,
                "bagging_fraction": 0.8,
                "bagging_freq": 5,
                "verbose": -1,
                "n_estimators": 200,
                "random_state": 42,
            }
            if params:
                default_params.update(params)
            self.model = lgb.LGBMClassifier(**default_params)
        else:
            default_params = {
                "n_estimators": 200,
                "max_depth": 5,
                "learning_rate": 0.05,
                "random_state": 42,
            }
            if params:
                default_params.update(params)
            self.model = GradientBoostingClassifier(**default_params)

        logger.info(
            f"Model initialized: {'LightGBM' if self.use_lightgbm else 'sklearn GBM'}"
        )

    def fit(self, X: pd.DataFrame, y: pd.Series):
        """Train the model."""
        self.feature_columns = list(X.columns)
        y_encoded = self.label_encoder.fit_transform(y)

        if self.model is None:
            self.build_model()

        self.model.fit(X, y_encoded)
        logger.info(f"Model trained on {len(X)} samples with {len(self.feature_columns)} features")

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict risk categories."""
        preds = self.model.predict(X[self.feature_columns])
        return self.label_encoder.inverse_transform(preds)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict risk category probabilities."""
        return self.model.predict_proba(X[self.feature_columns])

    def feature_importance(self) -> pd.DataFrame:
        """Get feature importance rankings."""
        if self.use_lightgbm:
            importances = self.model.feature_importances_
        else:
            importances = self.model.feature_importances_

        importance_df = pd.DataFrame({
            "feature": self.feature_columns,
            "importance": importances,
        }).sort_values("importance", ascending=False)

        importance_df["importance_pct"] = (
            importance_df["importance"] / importance_df["importance"].sum() * 100
        ).round(2)

        return importance_df

    def get_shap_values(self, X: pd.DataFrame) -> dict | None:
        """Compute SHAP values for model explainability."""
        try:
            import shap

            if self.use_lightgbm:
                explainer = shap.TreeExplainer(self.model)
            else:
                explainer = shap.TreeExplainer(self.model)

            shap_values = explainer.shap_values(X[self.feature_columns])

            return {
                "shap_values": shap_values,
                "expected_value": explainer.expected_value,
                "feature_names": self.feature_columns,
            }
        except ImportError:
            logger.warning("SHAP not installed — skipping explainability")
            return None

    def save(self, path: Path | None = None):
        """Save model to disk."""
        if path is None:
            path = MODEL_DIR / "transition_risk_model.pkl"
        
        model_data = {
            "model": self.model,
            "label_encoder": self.label_encoder,
            "feature_columns": self.feature_columns,
            "model_version": self.model_version,
            "use_lightgbm": self.use_lightgbm,
        }

        with open(path, "wb") as f:
            pickle.dump(model_data, f)

        logger.info(f"Model saved to {path}")

    @classmethod
    def load(cls, path: Path | None = None) -> "TransitionRiskModel":
        """Load model from disk."""
        if path is None:
            path = MODEL_DIR / "transition_risk_model.pkl"

        with open(path, "rb") as f:
            model_data = pickle.load(f)

        instance = cls(use_lightgbm=model_data["use_lightgbm"])
        instance.model = model_data["model"]
        instance.label_encoder = model_data["label_encoder"]
        instance.feature_columns = model_data["feature_columns"]
        instance.model_version = model_data["model_version"]

        logger.info(f"Model loaded from {path} (version: {instance.model_version})")
        return instance
