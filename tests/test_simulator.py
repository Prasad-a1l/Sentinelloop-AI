"""Smoke tests for baseline world generator and attack injection."""

import pytest
import pandas as pd
from simulator.baseline_world import generate_personas, generate_merchants, generate_legit_transactions
from simulator.scenario_registry import generate_scenario_episode
from simulator.fidelity import marginal_fidelity, correlation_fidelity
from identify.taxonomy import TAXONOMY


def test_baseline_world_generation():
    personas = generate_personas(n=25)
    merchants = generate_merchants(n=10)
    txns = generate_legit_transactions(personas, merchants, days=3)

    assert len(personas) == 25
    assert len(merchants) == 10
    assert len(txns) > 0
    assert (txns["is_fraud"] == 0).all()
    assert "amount" in txns.columns
    assert "timestamp" in txns.columns
    assert (txns["amount"] > 0).all()


def test_attack_scenario_injection():
    personas = generate_personas(n=30)
    merchants = generate_merchants(n=10)
    txns = generate_legit_transactions(personas, merchants, days=3)

    # Test mule fan-in scenario
    fan_in_scn = [s for s in TAXONOMY if s["simulator_template"] == "mule_fan_in_v1"][0]
    ep_df = generate_scenario_episode(fan_in_scn, personas, merchants, txns)

    assert len(ep_df) > 0
    assert (ep_df["is_fraud"] == 1).all()
    assert ep_df["attack_layer"].iloc[0] == "mule_and_money_flow"


def test_fidelity_metrics():
    personas = generate_personas(n=30)
    merchants = generate_merchants(n=10)
    txns = generate_legit_transactions(personas, merchants, days=4)

    half = len(txns) // 2
    r_df = txns.iloc[:half]
    s_df = txns.iloc[half:]

    res = marginal_fidelity(r_df, s_df)
    assert "mean_ks_statistic" in res
    assert res["mean_ks_statistic"] < 0.35
