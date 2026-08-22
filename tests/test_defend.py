"""Smoke tests for multi-layer defense ensemble."""

import pytest
import pandas as pd
from simulator.baseline_world import generate_baseline_dataset
from simulator.scenario_registry import generate_scenario_episode
from identify.taxonomy import TAXONOMY
from defend.ensemble import DefenseEnsemble


def test_defense_ensemble_fit_and_predict():
    personas, merchants, txns = generate_baseline_dataset(n_personas=25, n_merchants=8, days=3)
    fan_in_scn = [s for s in TAXONOMY if s["simulator_template"] == "mule_fan_in_v1"][0]
    ep_df = generate_scenario_episode(fan_in_scn, personas, merchants, txns)

    combined_df = pd.concat([txns, ep_df], ignore_index=True)
    combined_df.sort_values(by="timestamp", inplace=True)

    ensemble = DefenseEnsemble()
    ensemble.fit(combined_df, personas_df=personas)

    # Score sample
    sample_eval = combined_df.sample(5, random_state=42)
    risks = ensemble.predict_risk(sample_eval, personas_df=personas, include_shap=True)

    assert len(risks) == 5
    for r in risks:
        assert "risk_score" in r
        assert "risk_tier" in r
        assert r["risk_tier"] in ["low", "medium", "high", "critical"]
        assert "mitigation_action" in r
        assert "layer_scores" in r
