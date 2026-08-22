"""Unsupervised Anomaly Model for Zero-Day Payment Threat Detection.

Trains an Isolation Forest strictly on legitimate baseline transactions.
Produces continuous anomaly risk scores in [0, 1] to catch novel, unseen
attack variations that have no prior training labels.
"""

from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import RobustScaler


class BaselineAnomalyDetector:
    """Isolation Forest anomaly detector fitted exclusively on legitimate baseline traffic."""

    def __init__(self, contamination: float = 0.01, random_state: int = 42):
        self.contamination = contamination
        self.random_state = random_state
        self.scaler = RobustScaler()
        self.model = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=random_state,
            n_jobs=-1
        )
        self.is_fitted: bool = False

    def fit(self, X_legit: np.ndarray) -> "BaselineAnomalyDetector":
        """Fits strictly on legitimate baseline features."""
        X_scaled = self.scaler.fit_transform(X_legit)
        self.model.fit(X_scaled)
        self.is_fitted = True
        return self

    def score_anomaly(self, X: np.ndarray) -> np.ndarray:
        """Outputs anomaly score normalized between 0.0 (normal) and 1.0 (highly anomalous)."""
        if not self.is_fitted:
            raise ValueError("Anomaly detector is not fitted.")

        X_scaled = self.scaler.transform(X)
        # decision_function returns negative for anomalies, positive for inliers
        raw_scores = self.model.decision_function(X_scaled)

        # Invert and scale to [0, 1]
        # raw_scores typically range from ~ -0.3 (extreme anomaly) to +0.3 (very normal)
        normalized_scores = 1.0 / (1.0 + np.exp(raw_scores * 8.0))
        return np.clip(normalized_scores, 0.0, 1.0)
