"""Attack mutator & generative perturbation engine.

Fits statistical copula and generative feature distributions on legitimate data
and perturbs sampled instances toward target adversarial direction vectors (amount,
burst velocity, fan-in ratio, out-of-pattern timing) to produce high-fidelity synthetic variants.
"""

from typing import Dict, Any, List, Optional
import datetime
import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler


class BaselineDistributionModel:
    """Statistical distribution model representing the joint space of legitimate transactions."""

    def __init__(self, n_components: int = 5):
        self.n_components = n_components
        self.gmm = GaussianMixture(n_components=n_components, covariance_type="full", random_state=42)
        self.scaler = StandardScaler()
        self.feature_cols = ["log_amount", "hour", "day_of_week", "mcc_code"]
        self.fitted = False
        self.channel_probs: Dict[str, float] = {}
        self.geo_probs: Dict[str, float] = {}
        self.reference_df: Optional[pd.DataFrame] = None

    def fit(self, legit_df: pd.DataFrame) -> "BaselineDistributionModel":
        df = legit_df.copy()
        df["log_amount"] = np.log1p(np.clip(df["amount"].values, 1.0, 1e7))
        df["hour"] = pd.to_datetime(df["timestamp"]).dt.hour
        df["day_of_week"] = pd.to_datetime(df["timestamp"]).dt.dayofweek
        df["mcc_code"] = df["mcc"].fillna(5411).astype(float)

        X = df[self.feature_cols].values
        X_scaled = self.scaler.fit_transform(X)
        self.gmm.fit(X_scaled)

        self.channel_probs = df["channel"].value_counts(normalize=True).to_dict()
        self.geo_probs = df["geo"].value_counts(normalize=True).to_dict()
        self.reference_df = df
        self.fitted = True
        return self

    def sample_legit_shaped(self, n_samples: int = 100) -> pd.DataFrame:
        """Samples synthetic rows matching the baseline legitimate distribution."""
        if not self.fitted:
            raise ValueError("Baseline model must be fitted before sampling.")

        X_scaled_samples, _ = self.gmm.sample(n_samples)
        X_samples = self.scaler.inverse_transform(X_scaled_samples)

        sampled_df = pd.DataFrame(X_samples, columns=self.feature_cols)
        sampled_df["amount"] = np.expm1(np.clip(sampled_df["log_amount"], 0, 15))
        sampled_df["hour"] = np.clip(np.round(sampled_df["hour"]), 0, 23).astype(int)
        sampled_df["day_of_week"] = np.clip(np.round(sampled_df["day_of_week"]), 0, 6).astype(int)

        channels = list(self.channel_probs.keys())
        c_probs = [self.channel_probs[c] for c in channels]
        sampled_df["channel"] = np.random.choice(channels, size=n_samples, p=c_probs)

        geos = list(self.geo_probs.keys())
        g_probs = [self.geo_probs[g] for g in geos]
        sampled_df["geo"] = np.random.choice(geos, size=n_samples, p=g_probs)

        return sampled_df


def fit_baseline_model(legit_transactions_df: pd.DataFrame) -> BaselineDistributionModel:
    """Fits and returns a baseline statistical distribution model."""
    model = BaselineDistributionModel()
    return model.fit(legit_transactions_df)


def perturb_toward_attack(
    baseline_model: BaselineDistributionModel,
    attack_direction_features: Dict[str, Any],
    n_samples: int = 50,
    base_timestamp: Optional[datetime.datetime] = None
) -> pd.DataFrame:
    """Samples legitimate-shaped records and applies controlled perturbations toward attack signatures.

    Args:
        baseline_model: Fitted baseline distribution model.
        attack_direction_features: Nudge parameters e.g.:
            {"amount_multiplier": 3.5, "target_channel": "upi", "burst_velocity_factor": 5.0, "attack_layer": "mule"}
        n_samples: Number of perturbed samples to generate.
        base_timestamp: Starting datetime for the episode.
    """
    if base_timestamp is None:
        base_timestamp = datetime.datetime(2026, 7, 15, 14, 0, 0)

    # Start from realistic baseline distribution
    df_synth = baseline_model.sample_legit_shaped(n_samples)

    # Apply directional perturbation
    amt_mult = float(attack_direction_features.get("amount_multiplier", 1.0))
    amt_shift = float(attack_direction_features.get("amount_shift", 0.0))
    target_channel = attack_direction_features.get("target_channel", None)
    attack_layer = attack_direction_features.get("attack_layer", "mule_and_money_flow")
    attack_id = attack_direction_features.get("attack_id", "SCN-PERTURB")

    # Amount nudge
    df_synth["amount"] = np.clip(df_synth["amount"] * amt_mult + amt_shift, 10.0, 500000.0)
    df_synth["amount"] = df_synth["amount"].round(2)

    # Channel override if specified
    if target_channel:
        df_synth["channel"] = target_channel

    # Timestamp sequence with velocity compression (burst timing)
    velocity_factor = float(attack_direction_features.get("burst_velocity_factor", 1.0))
    inter_arrival_sec = max(2.0, 300.0 / velocity_factor)

    timestamps = []
    curr = base_timestamp
    for _ in range(n_samples):
        curr += datetime.timedelta(seconds=float(np.random.exponential(inter_arrival_sec)))
        timestamps.append(curr)

    df_synth["timestamp"] = timestamps
    df_synth["transaction_id"] = [f"ATK_MUTATED_{i+1:04d}_{np.random.randint(100, 999)}" for i in range(n_samples)]
    df_synth["sender_id"] = [f"MUT_ACC_SRC_{np.random.randint(100, 500)}" for _ in range(n_samples)]
    df_synth["receiver_id"] = [f"MUT_ACC_DST_{np.random.randint(100, 500)}" for _ in range(n_samples)]
    df_synth["receiver_type"] = "account"
    df_synth["category"] = "p2p_transfer"
    df_synth["mcc"] = 6538
    df_synth["device_id"] = f"DEV_MUTATED_POOL_{np.random.randint(10, 99)}"
    df_synth["is_fraud"] = 1
    df_synth["attack_id"] = attack_id
    df_synth["attack_layer"] = attack_layer
    df_synth["attack_name"] = "perturbed_adversarial_episode"
    df_synth["flow_hop_index"] = 1

    clean_cols = [
        "transaction_id", "timestamp", "sender_id", "receiver_id", "receiver_type",
        "amount", "channel", "category", "mcc", "device_id", "geo",
        "is_fraud", "attack_id", "attack_layer", "attack_name", "flow_hop_index"
    ]
    return df_synth[[c for c in clean_cols if c in df_synth.columns]]
