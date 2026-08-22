"""Multi-Layer Defense Stacking Ensemble and SHAP Explainability Engine.

Fuses Tabular (LightGBM/XGBoost), Sequence (PyTorch LSTM), Anomaly (Isolation Forest),
and Graph Structural signals into a meta-learner risk score, assigned to actionable
risk tiers (Low, Medium, High, Critical) with automated mitigation routing and
SHAP TreeExplainer feature attributions.
"""

from typing import List, Dict, Any, Tuple, Optional
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve, roc_curve, auc, f1_score, precision_score, recall_score
import shap

from defend.features import extract_tabular_features
from defend.graph_features import extract_graph_features
from defend.tabular_model import TabularFraudClassifier
from defend.sequence_model import SequenceFraudModel
from defend.anomaly_model import BaselineAnomalyDetector


RISK_TIER_THRESHOLDS = {
    "critical": 0.80,
    "high": 0.55,
    "medium": 0.25,
    "low": 0.00
}

MITIGATION_ACTIONS = {
    "critical": {
        "action": "IMMEDIATE_ACCOUNT_HOLD",
        "description": "Block transaction, place 24h freeze on outgoing transfers, and trigger urgent fraud operations alert.",
        "badge_color": "red"
    },
    "high": {
        "action": "STEP_UP_CHALLENGE",
        "description": "Trigger mandatory in-app biometric verification & FIDO2 passkey re-authentication before release.",
        "badge_color": "orange"
    },
    "medium": {
        "action": "ASYNC_GRAPH_REVIEW",
        "description": "Allow transaction with telemetry flag, tag counterparty VPA in watchlist, queue for investigator review.",
        "badge_color": "yellow"
    },
    "low": {
        "action": "ALLOW_FRICTIONLESS",
        "description": "Transaction approved instantly under regular monitoring baseline.",
        "badge_color": "green"
    }
}


class DefenseEnsemble:
    """End-to-end multi-layer defense pipeline fusing tabular, sequence, anomaly, and graph models."""

    def __init__(self):
        self.tabular_model = TabularFraudClassifier(use_lightgbm=True)
        self.sequence_model = SequenceFraudModel(seq_len=5, epochs=4)
        self.anomaly_detector = BaselineAnomalyDetector(contamination=0.01)
        self.meta_learner = LogisticRegression(class_weight="balanced", random_state=42)

        self.feature_names: List[str] = []
        self.tabular_feature_names: List[str] = []
        self.graph_feature_names: List[str] = []
        self.explainer: Optional[shap.TreeExplainer] = None
        self.is_fitted: bool = False

    def prepare_features(
        self,
        df: pd.DataFrame,
        personas_df: Optional[pd.DataFrame] = None
    ) -> Tuple[pd.DataFrame, np.ndarray, List[str]]:
        """Runs full feature pipeline (tabular + graph) and returns numeric matrix."""
        df_tab, tab_cols = extract_tabular_features(df, personas_df=personas_df)
        df_full, graph_cols = extract_graph_features(df_tab)

        all_cols = tab_cols + graph_cols
        X = df_full[all_cols].values.astype(np.float32)
        X = np.nan_to_num(X, nan=0.0, posinf=1e6, neginf=-1e6)

        return df_full, X, all_cols

    def fit(
        self,
        train_df: pd.DataFrame,
        personas_df: Optional[pd.DataFrame] = None
    ) -> "DefenseEnsemble":
        """Fits all defense layers and meta-stacking ensemble on training data."""
        df_full, X, feature_names = self.prepare_features(train_df, personas_df)
        self.feature_names = feature_names
        y = df_full["is_fraud"].values.astype(int)

        # 1. Fit tabular model
        print(" -> Fitting Tabular GBDT model...")
        self.tabular_model.fit(X, y, feature_names=feature_names)

        # 2. Fit sequence model
        print(" -> Fitting PyTorch Sequence LSTM model...")
        self.sequence_model.fit(X, y)

        # 3. Fit anomaly detector (on legit subset only)
        print(" -> Fitting Baseline Isolation Forest anomaly detector...")
        legit_mask = (y == 0)
        X_legit = X[legit_mask]
        self.anomaly_detector.fit(X_legit)

        # 4. Generate layer prediction scores
        tab_scores = self.tabular_model.predict_proba(X)
        seq_scores = self.sequence_model.predict_proba(X)
        anom_scores = self.anomaly_detector.score_anomaly(X)

        # Graph score heuristic (mule indicators)
        graph_scores = df_full["is_mule_funnel_node"].values * 0.5 + df_full["is_mule_dispersal_node"].values * 0.5

        # 5. Fit Stacking Meta-Learner
        meta_features = np.column_stack([tab_scores, seq_scores, anom_scores, graph_scores])
        self.meta_learner.fit(meta_features, y)

        # 6. Initialize SHAP explainer on tabular model
        try:
            self.explainer = shap.TreeExplainer(self.tabular_model.model)
        except Exception:
            self.explainer = None

        self.is_fitted = True
        return self

    def predict_risk(
        self,
        df: pd.DataFrame,
        personas_df: Optional[pd.DataFrame] = None,
        include_shap: bool = False
    ) -> List[Dict[str, Any]]:
        """Scores transactions through all defense layers and produces full risk profiles."""
        if not self.is_fitted:
            raise ValueError("Ensemble must be fitted before predict_risk.")

        df_full, X, _ = self.prepare_features(df, personas_df)

        tab_scores = self.tabular_model.predict_proba(X)
        seq_scores = self.sequence_model.predict_proba(X)
        anom_scores = self.anomaly_detector.score_anomaly(X)
        graph_scores = df_full["is_mule_funnel_node"].values * 0.5 + df_full["is_mule_dispersal_node"].values * 0.5

        meta_features = np.column_stack([tab_scores, seq_scores, anom_scores, graph_scores])
        ensemble_scores = self.meta_learner.predict_proba(meta_features)[:, 1]

        results = []
        n_rows = len(df)
        should_shap = include_shap

        for i in range(n_rows):
            score = float(ensemble_scores[i])

            # Determine risk tier
            if score >= RISK_TIER_THRESHOLDS["critical"]:
                tier = "critical"
            elif score >= RISK_TIER_THRESHOLDS["high"]:
                tier = "high"
            elif score >= RISK_TIER_THRESHOLDS["medium"]:
                tier = "medium"
            else:
                tier = "low"

            mitigation = MITIGATION_ACTIONS[tier]

            top_features = self._get_feature_attributions(X[i:i+1]) if should_shap else []

            results.append({
                "transaction_id": str(df_full.iloc[i].get("transaction_id", f"TX_{i}")),
                "risk_score": round(score, 4),
                "risk_tier": tier,
                "layer_scores": {
                    "tabular_score": round(float(tab_scores[i]), 4),
                    "sequence_score": round(float(seq_scores[i]), 4),
                    "anomaly_score": round(float(anom_scores[i]), 4),
                    "graph_score": round(float(graph_scores[i]), 4)
                },
                "mitigation_action": mitigation["action"],
                "mitigation_desc": mitigation["description"],
                "badge_color": mitigation["badge_color"],
                "top_features": top_features
            })

        return results

    def _get_feature_attributions(self, x_row: np.ndarray, top_k: int = 5) -> List[Dict[str, Any]]:
        """Returns top feature contributions using SHAP or feature magnitude weighting."""
        if self.explainer is not None:
            try:
                shap_values = self.explainer.shap_values(x_row)
                if isinstance(shap_values, list) and len(shap_values) > 1:
                    vals = np.abs(shap_values[1][0])
                elif isinstance(shap_values, list):
                    vals = np.abs(shap_values[0][0])
                else:
                    vals = np.abs(shap_values[0])

                top_indices = np.argsort(vals)[::-1][:top_k]
                attributions = []
                for idx in top_indices:
                    attributions.append({
                        "feature": self.feature_names[idx],
                        "importance": round(float(vals[idx]), 4),
                        "value": round(float(x_row[0, idx]), 4)
                    })
                return attributions
            except Exception:
                pass

        # Fallback attribution
        std_vals = np.abs(x_row[0])
        top_indices = np.argsort(std_vals)[::-1][:top_k]
        return [
            {"feature": self.feature_names[idx], "importance": round(float(std_vals[idx]), 4), "value": round(float(x_row[0, idx]), 4)}
            for idx in top_indices
        ]

    def evaluate(
        self,
        test_df: pd.DataFrame,
        personas_df: Optional[pd.DataFrame] = None
    ) -> Dict[str, Any]:
        """Evaluates ensemble on held-out test data and returns comprehensive metrics."""
        y_test = test_df["is_fraud"].values.astype(int)
        risk_results = self.predict_risk(test_df, personas_df, include_shap=False)
        scores = np.array([r["risk_score"] for r in risk_results])
        preds = (scores >= 0.50).astype(int)

        prec = float(precision_score(y_test, preds, zero_division=0))
        rec = float(recall_score(y_test, preds, zero_division=0))
        f1 = float(f1_score(y_test, preds, zero_division=0))

        prec_curve, rec_curve, _ = precision_recall_curve(y_test, scores)
        pr_auc = float(auc(rec_curve, prec_curve))

        fpr_curve, tpr_curve, _ = roc_curve(y_test, scores)
        roc_auc = float(auc(fpr_curve, tpr_curve))

        idx_90 = np.where(tpr_curve >= 0.90)[0]
        fpr_at_90 = float(fpr_curve[idx_90[0]]) if len(idx_90) > 0 else 0.0

        return {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "pr_auc": round(pr_auc, 4),
            "roc_auc": round(roc_auc, 4),
            "fpr_at_90_recall": round(fpr_at_90, 4),
            "total_evaluated": len(test_df),
            "fraud_count": int(np.sum(y_test))
        }

    def save(self, file_path: str) -> None:
        """Saves fitted model checkpoint to disk."""
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        joblib.dump(self, file_path)

    @classmethod
    def load(cls, file_path: str) -> "DefenseEnsemble":
        """Loads fitted model checkpoint from disk."""
        return joblib.load(file_path)


def measure_latency(
    ensemble: DefenseEnsemble,
    sample_df: pd.DataFrame,
    personas_df: Optional[pd.DataFrame] = None,
    n_runs: int = 200
) -> Dict[str, float]:
    """Measures single-transaction prediction latency across n_runs.

    Returns:
        dict with mean_latency_ms, p95_latency_ms, p99_latency_ms
    """
    import time
    times = []
    n_samples = len(sample_df)
    if n_samples == 0:
        return {"mean_latency_ms": 0.0, "p95_latency_ms": 0.0, "p99_latency_ms": 0.0}

    # Warmup
    _ = ensemble.predict_risk(sample_df.iloc[[0]], personas_df=personas_df, include_shap=False)

    for i in range(n_runs):
        row = sample_df.iloc[[i % n_samples]]
        start = time.perf_counter()
        _ = ensemble.predict_risk(row, personas_df=personas_df, include_shap=False)
        duration_ms = (time.perf_counter() - start) * 1000.0
        times.append(duration_ms)

    return {
        "mean_latency_ms": round(float(np.mean(times)), 2),
        "p95_latency_ms": round(float(np.percentile(times, 95)), 2),
        "p99_latency_ms": round(float(np.percentile(times, 99)), 2),
        "n_runs": n_runs
    }
