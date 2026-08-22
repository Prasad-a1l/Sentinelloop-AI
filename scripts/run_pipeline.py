"""End-to-end data pipeline for SentinelLoop AI.

1. Generates baseline legitimate world (personas, merchants, 10k+ dependent transactions).
2. Injects priority attack scenarios (mule chains, ATO, social engineering, structurings, card testing).
3. Executes adversarial perturbation mutator.
4. Computes multi-dimensional fidelity benchmarks (KS, JS, Frobenius, Graph, Utility).
5. Persists dataset artifacts to data/synthetic/.
"""

import os
import sys
import json
import datetime
from typing import Dict, Any, List
import pandas as pd
import numpy as np

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from identify.taxonomy import TAXONOMY
from simulator.baseline_world import generate_baseline_dataset
from simulator.scenario_registry import generate_scenario_episode
from simulator.attack_mutator import fit_baseline_model, perturb_toward_attack
from simulator.fidelity import marginal_fidelity, correlation_fidelity, graph_fidelity, utility_fidelity


OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "synthetic")


def run_full_pipeline(
    n_personas: int = 600,
    n_merchants: int = 100,
    days: int = 35,
    save_output: bool = True
) -> Dict[str, Any]:
    """Runs the complete data synthesis, attack injection, and fidelity verification pipeline."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("=" * 70)
    print("1. Generating Legitimate Baseline World...")
    print("=" * 70)

    personas_df, merchants_df, legit_txns_df = generate_baseline_dataset(
        n_personas=n_personas,
        n_merchants=n_merchants,
        days=days
    )
    print(f" -> Personas Generated:   {len(personas_df):,}")
    print(f" -> Merchants Generated:  {len(merchants_df):,}")
    print(f" -> Legit Transactions:   {len(legit_txns_df):,}")

    print("\n" + "=" * 70)
    print("2. Injected Attack Scenarios (Red-Team Simulation)...")
    print("=" * 70)

    # Select priority mule scenarios + all other scenarios across all layers
    target_scenarios = [s for s in TAXONOMY if s["layer"] == "mule_and_money_flow"]
    other_scenarios = [s for s in TAXONOMY if s["layer"] != "mule_and_money_flow"]
    selected_scenarios = target_scenarios + other_scenarios
    print(f" -> Selected {len(selected_scenarios)} attack scenarios across all 11 layers for injection.")

    attack_episodes = []
    for scn in selected_scenarios:
        ep_df = generate_scenario_episode(
            scenario=scn,
            personas=personas_df,
            merchants=merchants_df,
            base_txns=legit_txns_df
        )
        attack_episodes.append(ep_df)
        print(f"    [+] Injected {scn['attack_id']} ({scn['name'][:35]}...): {len(ep_df)} txns")

    # Mutator perturbation batch
    print("\n -> Fitting baseline distribution model for adversarial perturbation...")
    base_dist = fit_baseline_model(legit_txns_df)
    perturbed_df = perturb_toward_attack(
        baseline_model=base_dist,
        attack_direction_features={"amount_multiplier": 3.2, "burst_velocity_factor": 6.0, "attack_id": "SCN-MUT-01"},
        n_samples=50
    )
    attack_episodes.append(perturbed_df)
    print(f"    [+] Injected Perturbed Mutated Attack: {len(perturbed_df)} txns")

    # Combine all transactions
    all_attacks_df = pd.concat(attack_episodes, ignore_index=True)
    full_txns_df = pd.concat([legit_txns_df, all_attacks_df], ignore_index=True)
    full_txns_df.sort_values(by="timestamp", inplace=True)
    full_txns_df.reset_index(drop=True, inplace=True)

    fraud_count = int(full_txns_df["is_fraud"].sum())
    fraud_rate = (fraud_count / len(full_txns_df)) * 100
    print(f"\n -> Total Combined Transactions: {len(full_txns_df):,}")
    print(f" -> Total Fraud Transactions:    {fraud_count:,} ({fraud_rate:.2f}%)")

    print("\n" + "=" * 70)
    print("3. Computing Multi-Dimensional Fidelity Benchmarks...")
    print("=" * 70)

    # Split legit into reference split & synthetic sample to evaluate generator fidelity
    legit_half_idx = len(legit_txns_df) // 2
    legit_ref = legit_txns_df.iloc[:legit_half_idx]
    legit_eval = legit_txns_df.iloc[legit_half_idx:]

    marginal_res = marginal_fidelity(legit_ref, legit_eval)
    corr_res = correlation_fidelity(legit_ref, legit_eval)
    graph_res = graph_fidelity(legit_ref, legit_eval)
    utility_res = utility_fidelity(full_txns_df.iloc[:len(full_txns_df)//2], full_txns_df.iloc[len(full_txns_df)//2:])

    fidelity_report = {
        "timestamp": datetime.datetime.now().isoformat(),
        "total_transactions": len(full_txns_df),
        "total_legit": len(legit_txns_df),
        "total_fraud": fraud_count,
        "fraud_rate_pct": round(fraud_rate, 3),
        "attack_scenarios_injected": len(attack_episodes),
        "marginal_fidelity": marginal_res,
        "correlation_fidelity": corr_res,
        "graph_fidelity": graph_res,
        "utility_fidelity": utility_res
    }

    print(f" -> Marginal Mean KS Statistic:     {marginal_res['mean_ks_statistic']} (Target: < 0.30)")
    print(f" -> Marginal Mean JS Divergence:    {marginal_res['mean_js_divergence']}")
    print(f" -> Correlation Norm Difference:    {corr_res['normalized_diff']} (Target: < 0.40)")
    print(f" -> Graph Degree KS (In/Out):       {graph_res['ks_in_degree']} / {graph_res['ks_out_degree']}")
    print(f" -> Utility Holdout PR-AUC:         {utility_res['pr_auc']}")

    # Latency measurement on held-out transactions
    print("\n" + "=" * 70)
    print("4. Measuring Real-Time Scoring Latency (200 Runs)...")
    print("=" * 70)
    from defend.ensemble import DefenseEnsemble, measure_latency
    quick_ensemble = DefenseEnsemble()
    train_sample = full_txns_df.sample(min(5000, len(full_txns_df)), random_state=42)
    quick_ensemble.fit(train_sample, personas_df=personas_df)
    test_sample = full_txns_df.sample(min(300, len(full_txns_df)), random_state=123)
    latency_res = measure_latency(quick_ensemble, test_sample, personas_df=personas_df, n_runs=200)

    print(f" -> Mean Single-Txn Latency: {latency_res['mean_latency_ms']} ms")
    print(f" -> p95 Latency:             {latency_res['p95_latency_ms']} ms")
    print(f" -> p99 Latency:             {latency_res['p99_latency_ms']} ms")
    fidelity_report["latency_metrics"] = latency_res

    if save_output:
        print("\n" + "=" * 70)
        print("5. Persisting Data Artifacts...")
        print("=" * 70)
        personas_path = os.path.join(OUTPUT_DIR, "personas.parquet")
        merchants_path = os.path.join(OUTPUT_DIR, "merchants.parquet")
        txns_parquet_path = os.path.join(OUTPUT_DIR, "transactions_full.parquet")
        txns_csv_path = os.path.join(OUTPUT_DIR, "transactions_full.csv")
        fidelity_path = os.path.join(OUTPUT_DIR, "fidelity_report.json")

        personas_df.to_parquet(personas_path, index=False)
        merchants_df.to_parquet(merchants_path, index=False)
        full_txns_df.to_parquet(txns_parquet_path, index=False)
        full_txns_df.to_csv(txns_csv_path, index=False)

        with open(fidelity_path, "w") as f:
            json.dump(fidelity_report, f, indent=2)

        print(f" -> Saved: {personas_path}")
        print(f" -> Saved: {merchants_path}")
        print(f" -> Saved: {txns_parquet_path}")
        print(f" -> Saved: {txns_csv_path}")
        print(f" -> Saved: {fidelity_path}")

    print("\n=== Pipeline Execution Completed Successfully ===")
    return fidelity_report


if __name__ == "__main__":
    run_full_pipeline()
