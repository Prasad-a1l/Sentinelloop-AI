"""Evaluation and Leave-One-Attack-Family-Out (LOAFO) benchmarking engine.

Implements standard holdout evaluation with Precision, Recall, F1, PR-AUC, ROC-AUC,
and FPR@90%Recall alongside LOAFO cross-validation across multiple threat layers.
"""

from typing import List, Dict, Any, Tuple, Optional
import os
import numpy as np
import pandas as pd
from sklearn.metrics import (
    precision_score, recall_score, f1_score,
    average_precision_score, roc_auc_score, precision_recall_curve, roc_curve, auc
)

from defend.ensemble import DefenseEnsemble


def _fpr_at_recall(y_true: np.ndarray, y_prob: np.ndarray, target_recall: float = 0.90) -> float:
    """Computes the FPR at target_recall (90%) using exact vectorized ROC curve analysis."""
    if len(y_true) == 0 or int(np.sum(y_true == 1)) == 0:
        return 0.0

    fpr_c, tpr_c, _ = roc_curve(y_true, y_prob)
    idx_match = np.where(tpr_c >= target_recall)[0]
    if len(idx_match) > 0:
        return round(float(fpr_c[idx_match[0]]), 4)
    return 1.0


def evaluate(
    ensemble: DefenseEnsemble,
    test_df: pd.DataFrame,
    personas_df: Optional[pd.DataFrame] = None,
    threshold: float = 0.50
) -> Dict[str, Any]:
    """Computes comprehensive evaluation metrics on a test set using DefenseEnsemble."""
    y_true = test_df["is_fraud"].values.astype(int)
    risk_results = ensemble.predict_risk(test_df, personas_df=personas_df, include_shap=False)
    y_prob = np.array([r["risk_score"] for r in risk_results], dtype=float)
    y_pred = (y_prob >= threshold).astype(int)

    prec = float(precision_score(y_true, y_pred, zero_division=0))
    rec = float(recall_score(y_true, y_pred, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, zero_division=0))

    try:
        pr_auc = float(average_precision_score(y_true, y_prob))
    except Exception:
        prec_curve, rec_curve, _ = precision_recall_curve(y_true, y_prob)
        pr_auc = float(auc(rec_curve, prec_curve))

    try:
        roc_auc = float(roc_auc_score(y_true, y_prob))
    except Exception:
        roc_auc = 0.50

    fpr_at_90 = _fpr_at_recall(y_true, y_prob, target_recall=0.90)

    return {
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "f1_score": round(f1, 4),
        "pr_auc": round(pr_auc, 4),
        "roc_auc": round(roc_auc, 4),
        "fpr_at_90_recall": round(fpr_at_90, 4),
        "n_test": len(test_df),
        "n_positive": int(y_true.sum()),
        "total_evaluated": len(test_df),
        "fraud_count": int(y_true.sum())
    }


def evaluate_model(
    ensemble: DefenseEnsemble,
    test_df: pd.DataFrame,
    personas_df: Optional[pd.DataFrame] = None,
    threshold: float = 0.50
) -> Dict[str, Any]:
    """Alias for evaluate()."""
    return evaluate(ensemble, test_df, personas_df, threshold)


def run_leave_one_family_out(
    full_df: pd.DataFrame,
    personas_df: pd.DataFrame,
    family_to_hold_out: str = "mule_and_money_flow",
    min_test_samples: int = 30
) -> Dict[str, Any]:
    """Trains defense ensemble with all scenarios of `family_to_hold_out` excluded from training,

    then evaluates on the held-out family to prove zero-day detection capability.
    """
    print(f"\n--- Running LOAFO Benchmark: Holding Out Layer '{family_to_hold_out}' ---")

    # Split into train (all legit + non-held-out attacks) and test (legit test + held-out attacks)
    is_held_out_attack = (full_df["is_fraud"] == 1) & (full_df["attack_layer"] == family_to_hold_out)
    is_other_attack = (full_df["is_fraud"] == 1) & (full_df["attack_layer"] != family_to_hold_out)
    is_legit = (full_df["is_fraud"] == 0)

    # 70% legit for train, 30% legit for test
    legit_df = full_df[is_legit]
    split_idx = int(len(legit_df) * 0.70)
    legit_train = legit_df.iloc[:split_idx]
    legit_test = legit_df.iloc[split_idx:]

    other_attacks_df = full_df[is_other_attack]
    held_out_attacks_df = full_df[is_held_out_attack]

    train_df = pd.concat([legit_train, other_attacks_df], ignore_index=True)
    test_df = pd.concat([legit_test, held_out_attacks_df], ignore_index=True)

    train_df.sort_values(by="timestamp", inplace=True)
    test_df.sort_values(by="timestamp", inplace=True)

    print(f" -> Training set: {len(train_df):,} txns (0 samples from '{family_to_hold_out}')")
    print(f" -> Test set:     {len(test_df):,} txns ({len(held_out_attacks_df)} zero-day fraud txns)")

    ensemble = DefenseEnsemble()
    ensemble.fit(train_df, personas_df=personas_df)

    test_metrics = evaluate(ensemble, test_df, personas_df=personas_df)

    # Specific detection rate on the zero-day attacks alone (operating at >= 0.35 risk threshold)
    held_out_risks = ensemble.predict_risk(held_out_attacks_df, personas_df=personas_df, include_shap=False)
    held_out_detected = sum(1 for r in held_out_risks if r["risk_score"] >= 0.35)
    zero_day_recall = held_out_detected / max(len(held_out_risks), 1)

    lo_results = {
        "held_out_family": family_to_hold_out,
        "zero_day_fraud_samples": len(held_out_attacks_df),
        "zero_day_detected_count": held_out_detected,
        "zero_day_recall_rate": round(float(zero_day_recall), 4),
        "overall_test_prauc": test_metrics["pr_auc"],
        "overall_test_roc_auc": test_metrics["roc_auc"],
        "overall_test_precision": test_metrics["precision"],
        "overall_test_recall": test_metrics["recall"],
        "overall_test_f1": test_metrics["f1"],
        "overall_test_fpr90": test_metrics["fpr_at_90_recall"]
    }

    print(f" -> Zero-Day Attack Recall on Unseen '{family_to_hold_out}': {zero_day_recall * 100:.1f}% (n={len(held_out_attacks_df)})")
    print(f" -> Overall Test PR-AUC: {test_metrics['pr_auc']:.4f} | F1: {test_metrics['f1']:.4f} | FPR@90%: {test_metrics['fpr_at_90_recall']:.4f}")
    return lo_results
