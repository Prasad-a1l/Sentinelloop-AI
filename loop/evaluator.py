"""Evaluation and Leave-One-Attack-Family-Out (LOAFO) benchmarking engine.

Implements standard holdout evaluation alongside LOAFO cross-validation,
where an entire attack family (e.g. mule_and_money_flow, social_engineering, agentic)
is held out during training to quantify zero-day defense generalization.
"""

from typing import List, Dict, Any, Tuple, Optional
import os
import numpy as np
import pandas as pd

from defend.ensemble import DefenseEnsemble
from simulator.scenario_registry import generate_scenario_episode
from identify.taxonomy import TAXONOMY


def evaluate_model(
    ensemble: DefenseEnsemble,
    test_df: pd.DataFrame,
    personas_df: Optional[pd.DataFrame] = None
) -> Dict[str, Any]:
    """Computes comprehensive evaluation metrics on a test set."""
    return ensemble.evaluate(test_df, personas_df)


def run_leave_one_family_out(
    full_df: pd.DataFrame,
    personas_df: pd.DataFrame,
    family_to_hold_out: str = "mule_and_money_flow"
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

    test_metrics = ensemble.evaluate(test_df, personas_df=personas_df)

    # Specific detection rate on the zero-day attacks alone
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
        "overall_test_recall": test_metrics["recall"]
    }

    print(f" -> Zero-Day Attack Recall on Unseen '{family_to_hold_out}': {zero_day_recall * 100:.1f}%")
    print(f" -> Overall Test PR-AUC: {test_metrics['pr_auc']:.4f}")
    return lo_results
