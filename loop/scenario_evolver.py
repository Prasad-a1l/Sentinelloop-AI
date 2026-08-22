"""Adversarial Scenario Evolver for Closed-Loop Hardening.

Transforms discovered defense blindspots into mutated parameter sets and synthesizes
harder, more evasive attack episodes to train the next iteration of the defense ensemble.
"""

from typing import List, Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd

from identify.taxonomy import TAXONOMY
from simulator.scenario_registry import generate_scenario_episode


def mutate_scenario_params(
    base_params: Dict[str, Any],
    blindspot: Dict[str, Any]
) -> Dict[str, Any]:
    """Nudges generator parameters toward defense vulnerabilities discovered by the blindspot analyzer."""
    new_params = dict(base_params)

    # 1. Amount evasion: if evasions had lower ticket sizes, reduce amount bounds
    avg_evasion_amt = blindspot.get("avg_amount", 10000.0)
    if avg_evasion_amt < 25000:
        new_params["amount_min"] = max(500, int(avg_evasion_amt * 0.70))
        new_params["amount_max"] = int(avg_evasion_amt * 1.20)
        new_params["total_amount"] = int(avg_evasion_amt * 10)
    else:
        new_params["amount_min"] = 3000
        new_params["amount_max"] = 22000

    # 2. Timing evasion: compress window or fragment across more senders
    new_params["window_minutes"] = max(5, int(base_params.get("window_minutes", 30) * 0.75))
    new_params["n_senders"] = int(base_params.get("n_senders", 10) * 1.5)
    new_params["n_receivers"] = int(base_params.get("n_receivers", 12) * 1.4)
    new_params["burst_window_minutes"] = max(3, int(base_params.get("burst_window_minutes", 10) * 0.6))
    new_params["n_txns"] = int(base_params.get("n_txns", 15) * 1.3)

    return new_params


def generate_evolved_adversarial_batch(
    blindspots: List[Dict[str, Any]],
    personas_df: pd.DataFrame,
    merchants_df: pd.DataFrame,
    base_txns_df: pd.DataFrame
) -> pd.DataFrame:
    """Generates an evolved, harder batch of synthetic attacks targeted at discovered weaknesses."""
    if not blindspots:
        # Fallback to default high-difficulty mule & ATO episodes
        blindspots = [
            {"dominant_attack_layer": "mule_and_money_flow", "avg_amount": 8500.0},
            {"dominant_attack_layer": "account_access", "avg_amount": 14000.0}
        ]

    episodes = []
    for b in blindspots:
        layer = b.get("dominant_attack_layer", "mule_and_money_flow")
        matching_scenarios = [s for s in TAXONOMY if s["layer"] == layer]
        if not matching_scenarios:
            matching_scenarios = [s for s in TAXONOMY if s["layer"] == "mule_and_money_flow"]

        target_scenario = matching_scenarios[0]
        evolved_params = mutate_scenario_params({}, b)

        ep_df = generate_scenario_episode(
            scenario=target_scenario,
            personas=personas_df,
            merchants=merchants_df,
            base_txns=base_txns_df,
            params=evolved_params
        )
        ep_df["attack_name"] = ep_df["attack_name"] + "_evolved_round2"
        episodes.append(ep_df)

    evolved_batch = pd.concat(episodes, ignore_index=True)
    return evolved_batch
