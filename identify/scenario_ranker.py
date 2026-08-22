"""Scenario ranking engine for SentinelLoop AI.

Prioritizes attack scenarios for red-team simulation and defense evaluation
based on novelty, detector uncertainty, plausibility, and risk severity.
"""

from typing import List, Dict, Any, Optional
import numpy as np


def rank_scenarios(
    scenarios: List[Dict[str, Any]],
    novelty_scores: Optional[Dict[str, float]] = None,
    detector_uncertainty: Optional[Dict[str, float]] = None,
    plausibility_scores: Optional[Dict[str, float]] = None,
    weights: Optional[Dict[str, float]] = None
) -> List[Dict[str, Any]]:
    """Ranks attack scenarios using a multi-factor weighted scoring model.

    Score = w_novelty * Novelty + w_uncertainty * Uncertainty + w_plausibility * Plausibility + w_severity * Severity

    Args:
        scenarios: List of scenario dicts from taxonomy.
        novelty_scores: Mapping of attack_id -> float [0, 1].
        detector_uncertainty: Mapping of attack_id -> float [0, 1] (higher = defense is unsure).
        plausibility_scores: Mapping of attack_id -> float [0, 1].
        weights: Dictionary of component weights (sums to 1.0).

    Returns:
        List of scenarios sorted descending by composite priority score, with score breakdown attached.
    """
    if weights is None:
        weights = {
            "novelty": 0.30,
            "uncertainty": 0.35,
            "plausibility": 0.20,
            "severity": 0.15
        }

    novelty_scores = novelty_scores or {}
    detector_uncertainty = detector_uncertainty or {}
    plausibility_scores = plausibility_scores or {}

    severity_map = {
        "critical": 1.0,
        "high": 0.75,
        "medium": 0.5,
        "low": 0.25
    }

    # Deterministic default priors based on layer difficulty
    layer_uncertainty_priors = {
        "mule_and_money_flow": 0.85,
        "agentic_commerce": 0.90,
        "operational_and_model": 0.80,
        "identity": 0.70,
        "auth_and_authorization": 0.75,
        "social_engineering": 0.80,
        "cross_border": 0.70,
        "merchant_and_ecommerce": 0.65,
        "payment_network_and_rail": 0.65,
        "account_access": 0.60,
        "transaction_layer": 0.55
    }

    ranked = []
    for s in scenarios:
        s_id = s.get("attack_id", "")
        layer = s.get("layer", "")
        sev = s.get("severity", "high")

        nov = novelty_scores.get(s_id, 0.70 if "v1" in s.get("simulator_template", "") else 0.50)
        unc = detector_uncertainty.get(s_id, layer_uncertainty_priors.get(layer, 0.65))
        plaus = plausibility_scores.get(s_id, 0.85)
        sev_score = severity_map.get(sev, 0.75)

        composite_score = (
            weights["novelty"] * nov +
            weights["uncertainty"] * unc +
            weights["plausibility"] * plaus +
            weights["severity"] * sev_score
        )

        ranked_item = dict(s)
        ranked_item["ranking_metadata"] = {
            "composite_score": round(float(composite_score), 4),
            "novelty_score": round(float(nov), 4),
            "uncertainty_score": round(float(unc), 4),
            "plausibility_score": round(float(plaus), 4),
            "severity_score": round(float(sev_score), 4)
        }
        ranked.append(ranked_item)

    ranked.sort(key=lambda x: x["ranking_metadata"]["composite_score"], reverse=True)
    return ranked
