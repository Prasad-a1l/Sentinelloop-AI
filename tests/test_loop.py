"""Smoke tests for closed-loop blindspot analyzer and scenario evolver."""

import pytest
import pandas as pd
from loop.blindspot_analyzer import cluster_and_summarize_blindspots
from loop.scenario_evolver import mutate_scenario_params


def test_blindspot_clustering_and_mutation():
    dummy_fn = pd.DataFrame([
        {"amount": 4200.0, "timestamp": "2026-07-10 14:00:00", "channel": "upi", "attack_layer": "mule_and_money_flow", "attack_name": "fan_in", "predicted_risk_score": 0.22},
        {"amount": 4800.0, "timestamp": "2026-07-10 14:05:00", "channel": "upi", "attack_layer": "mule_and_money_flow", "attack_name": "fan_in", "predicted_risk_score": 0.28},
        {"amount": 5100.0, "timestamp": "2026-07-10 14:10:00", "channel": "upi", "attack_layer": "mule_and_money_flow", "attack_name": "fan_in", "predicted_risk_score": 0.19},
    ])

    summaries = cluster_and_summarize_blindspots(dummy_fn, n_clusters=1)
    assert len(summaries) == 1
    assert "vulnerability_signature" in summaries[0]

    # Test mutation
    mutated = mutate_scenario_params({"window_minutes": 45, "n_senders": 10}, summaries[0])
    assert "amount_min" in mutated
    assert mutated["n_senders"] >= 10
