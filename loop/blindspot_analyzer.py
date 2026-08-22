"""Blindspot Analyzer for False Negative Discovery and Signal Gap Profiling.

Discovers subtle, evaded attack transactions (false negatives), clusters them in
feature space using K-Means, and produces actionable signal summaries for adversarial evolution.
"""

from typing import List, Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

from defend.ensemble import DefenseEnsemble


def find_false_negatives(
    ensemble: DefenseEnsemble,
    test_df: pd.DataFrame,
    personas_df: Optional[pd.DataFrame] = None,
    threshold: float = 0.50
) -> pd.DataFrame:
    """Extracts all fraudulent transactions in the test set that bypassed the defense ensemble."""
    fraud_df = test_df[test_df["is_fraud"] == 1].copy()
    if len(fraud_df) == 0:
        return pd.DataFrame()

    risk_results = ensemble.predict_risk(fraud_df, personas_df=personas_df, include_shap=False)
    scores = np.array([r["risk_score"] for r in risk_results])
    fraud_df["predicted_risk_score"] = scores

    # False negatives: actual fraud but risk score < threshold
    fn_df = fraud_df[fraud_df["predicted_risk_score"] < threshold].copy()
    return fn_df


def cluster_and_summarize_blindspots(
    fn_df: pd.DataFrame,
    n_clusters: int = 3
) -> List[Dict[str, Any]]:
    """Clusters false negatives and produces structured vulnerability summaries."""
    if len(fn_df) == 0:
        return []

    n_samples = len(fn_df)
    k = min(n_clusters, n_samples)
    if k <= 1:
        # Single summary
        return [_generate_single_cluster_summary(0, fn_df)]

    # Feature matrix for clustering
    amounts = np.log1p(fn_df["amount"].astype(float).values)
    hours = pd.to_datetime(fn_df["timestamp"]).dt.hour.values
    channels = pd.Categorical(fn_df["channel"]).codes

    X_fn = np.column_stack([amounts, hours, channels])

    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(X_fn)
    fn_df["cluster"] = cluster_labels

    summaries = []
    for c_id in range(k):
        sub_df = fn_df[fn_df["cluster"] == c_id]
        if len(sub_df) > 0:
            summaries.append(_generate_single_cluster_summary(c_id, sub_df))

    return summaries


def _generate_single_cluster_summary(cluster_id: int, sub_df: pd.DataFrame) -> Dict[str, Any]:
    """Extracts signature profile from a blindspot cluster."""
    avg_amt = float(sub_df["amount"].mean())
    median_amt = float(sub_df["amount"].median())
    top_channel = str(sub_df["channel"].mode().iloc[0]) if len(sub_df) > 0 else "upi"
    top_layer = str(sub_df["attack_layer"].mode().iloc[0]) if "attack_layer" in sub_df.columns else "unknown"
    top_attack = str(sub_df["attack_name"].mode().iloc[0]) if "attack_name" in sub_df.columns else "unknown"
    avg_score = float(sub_df["predicted_risk_score"].mean()) if "predicted_risk_score" in sub_df.columns else 0.25

    return {
        "cluster_id": cluster_id,
        "sample_count": len(sub_df),
        "dominant_attack_layer": top_layer,
        "dominant_attack_name": top_attack,
        "dominant_channel": top_channel,
        "avg_amount": round(avg_amt, 2),
        "median_amount": round(median_amt, 2),
        "avg_evasion_risk_score": round(avg_score, 4),
        "vulnerability_signature": f"{top_layer} via {top_channel} with avg ticket Rs {avg_amt:,.0f}"
    }
