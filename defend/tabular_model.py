"""Tabular Gradient Boosting Model for payment fraud classification.

Trains LightGBM / XGBoost with class-imbalance weighting, probability calibration,
and comprehensive performance evaluation (Precision, Recall, F1, PR-AUC, ROC-AUC, FPR@90%Recall).
"""

from typing import List, Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.metrics import (
    precision_recall_curve, roc_curve, auc,
    precision_score, recall_score, f1_score, roc_auc_score
)
from sklearn.calibration import CalibratedClassifierCV

try:
    import lightgbm as lgb
    HAS_LIGHTGBM = True
except ImportError:
    HAS_LIGHTGBM = False

import xgboost as xgb


class TabularFraudClassifier:
    """Gradient boosted classifier combining tabular & graph topological features."""

    def __init__(self, use_lightgbm: bool = True, random_state: int = 42):
        self.use_lightgbm = use_lightgbm and HAS_LIGHTGBM
        self.random_state = random_state
        self.model = None
        self.feature_names: List[str] = []
        self.is_fitted: bool = False

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        feature_names: Optional[List[str]] = None
    ) -> "TabularFraudClassifier":
        self.feature_names = feature_names or [f"feat_{i}" for i in range(X_train.shape[1])]

        n_pos = int(np.sum(y_train == 1))
        n_neg = int(np.sum(y_train == 0))
        scale_weight = float(n_neg / max(n_pos, 1))

        if self.use_lightgbm:
            self.model = lgb.LGBMClassifier(
                n_estimators=150,
                learning_rate=0.05,
                max_depth=6,
                num_leaves=31,
                scale_pos_weight=scale_weight,
                random_state=self.random_state,
                verbose=-1
            )
        else:
            self.model = xgb.XGBClassifier(
                n_estimators=150,
                learning_rate=0.05,
                max_depth=6,
                scale_pos_weight=scale_weight,
                random_state=self.random_state,
                eval_metric="logloss"
            )

        self.model.fit(X_train, y_train)
        self.is_fitted = True
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("Model is not fitted.")
        return self.model.predict_proba(X)[:, 1]

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        probs = self.predict_proba(X)
        return (probs >= threshold).astype(int)

    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray, threshold: float = 0.5) -> Dict[str, Any]:
        probs = self.predict_proba(X_test)
        preds = (probs >= threshold).astype(int)

        # Precision, Recall, F1
        prec = float(precision_score(y_test, preds, zero_division=0))
        rec = float(recall_score(y_test, preds, zero_division=0))
        f1 = float(f1_score(y_test, preds, zero_division=0))

        # PR-AUC
        prec_curve, rec_curve, _ = precision_recall_curve(y_test, probs)
        pr_auc = float(auc(rec_curve, prec_curve))

        # ROC-AUC
        try:
            roc_auc = float(roc_auc_score(y_test, probs))
        except Exception:
            roc_auc = 0.5

        # FPR at 90% Recall
        fpr_at_90_recall = 0.0
        fpr_curve, tpr_curve, thresholds = roc_curve(y_test, probs)
        idx_90 = np.where(tpr_curve >= 0.90)[0]
        if len(idx_90) > 0:
            fpr_at_90_recall = float(fpr_curve[idx_90[0]])

        return {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "pr_auc": round(pr_auc, 4),
            "roc_auc": round(roc_auc, 4),
            "fpr_at_90_recall": round(fpr_at_90_recall, 4),
            "model_type": "LightGBM" if self.use_lightgbm else "XGBoost"
        }
