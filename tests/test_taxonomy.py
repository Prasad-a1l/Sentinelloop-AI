"""Smoke tests for Attack Taxonomy and Scenario Ranker."""

import pytest
from identify.taxonomy import TAXONOMY, get_taxonomy_summary
from identify.scenario_ranker import rank_scenarios


def test_taxonomy_size_and_layers():
    assert len(TAXONOMY) >= 30, "Taxonomy must contain at least 30 attack scenarios."
    summary = get_taxonomy_summary()
    assert summary["layers_count"] == 11, "Taxonomy must span exactly 11 threat layers."
    assert summary["mule_scenarios_count"] >= 6, "Mule & money-flow layer must contain at least 6 scenarios."


def test_taxonomy_schema():
    required_keys = [
        "attack_id", "layer", "rail", "name", "entry_condition",
        "behavioral_signals", "sequence", "simulator_template",
        "expected_detector_gap", "mitigations"
    ]
    for scn in TAXONOMY:
        for k in required_keys:
            assert k in scn, f"Scenario {scn.get('attack_id')} missing required key '{k}'."
            assert scn[k], f"Scenario {scn.get('attack_id')} has empty field '{k}'."


def test_scenario_ranker():
    ranked = rank_scenarios(TAXONOMY)
    assert len(ranked) == len(TAXONOMY)
    assert "ranking_metadata" in ranked[0]
    assert "composite_score" in ranked[0]["ranking_metadata"]
    # Check sorted descending
    scores = [r["ranking_metadata"]["composite_score"] for r in ranked]
    assert scores == sorted(scores, reverse=True)
