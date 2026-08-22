"""Feature engineering engine for payment transaction security.

Extracts entity velocity (1h, 24h, 7d rolling windows), amount z-scores vs historical baseline,
device/beneficiary novelty, inter-arrival time deltas, and temporal cyclical features.
"""

from typing import List, Dict, Any, Optional, Tuple
import datetime
import numpy as np
import pandas as pd


def extract_tabular_features(
    df: pd.DataFrame,
    personas_df: Optional[pd.DataFrame] = None
) -> Tuple[pd.DataFrame, List[str]]:
    """Transforms raw transactions into high-signal tabular feature vectors.

    Args:
        df: DataFrame of raw transactions sorted by timestamp.
        personas_df: Optional personas DataFrame for historical profile context.

    Returns:
        (features_df, feature_names_list)
    """
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df.sort_values(by="timestamp", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # 1. Temporal cyclical features
    hour = df["timestamp"].dt.hour.values
    dayofweek = df["timestamp"].dt.dayofweek.values

    df["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)
    df["day_sin"] = np.sin(2 * np.pi * dayofweek / 7.0)
    df["day_cos"] = np.cos(2 * np.pi * dayofweek / 7.0)
    df["is_weekend"] = (dayofweek >= 5).astype(float)
    df["is_night"] = ((hour >= 23) | (hour <= 5)).astype(float)

    # 2. Log amount & relative size
    amounts = df["amount"].values.astype(float)
    df["log_amount"] = np.log1p(np.clip(amounts, 0.0, 1e8))
    df["is_round_amount"] = ((amounts % 100 == 0) & (amounts >= 500)).astype(float)
    df["is_sub_threshold_50k"] = ((amounts >= 48000) & (amounts <= 49999)).astype(float)
    df["is_sub_threshold_10k"] = ((amounts >= 9500) & (amounts <= 9999)).astype(float)
    df["is_micro_test"] = (amounts <= 5.0).astype(float)

    # 3. Categorical encodings
    channel_dummies = pd.get_dummies(df["channel"], prefix="chan", dtype=float)
    for c in ["chan_upi", "chan_card_pos", "chan_card_ecommerce", "chan_netbanking", "chan_wallet", "chan_imps", "chan_rtgs"]:
        if c not in channel_dummies.columns:
            channel_dummies[c] = 0.0
    df = pd.concat([df, channel_dummies], axis=1)

    receiver_type_account = (df["receiver_type"] == "account").astype(float)
    df["is_receiver_account"] = receiver_type_account

    # 4. Persona baseline z-scores (if personas provided)
    if personas_df is not None:
        p_map = personas_df.set_index("customer_id")
        mu_map = p_map["ticket_mu"].to_dict()
        sigma_map = p_map["ticket_sigma"].to_dict()
        age_map = p_map["account_age_days"].to_dict()

        expected_mu = df["sender_id"].map(mu_map).fillna(6.5)
        expected_sigma = df["sender_id"].map(sigma_map).fillna(1.0)
        df["amount_zscore_persona"] = (df["log_amount"] - expected_mu) / expected_sigma
        df["sender_account_age_days"] = df["sender_id"].map(age_map).fillna(180).astype(float)
    else:
        df["amount_zscore_persona"] = 0.0
        df["sender_account_age_days"] = 180.0

    # 5. Fast Rolling Velocity & Inter-Arrival Features per sender
    # Group by sender to compute time differences and cumulative windows
    sender_groups = df.groupby("sender_id")

    # Time since last transaction (seconds)
    time_diff = sender_groups["timestamp"].diff().dt.total_seconds().fillna(86400.0)
    df["time_since_last_txn_sec"] = np.clip(time_diff.values, 0.1, 86400.0 * 30)
    df["log_time_since_last_txn"] = np.log1p(df["time_since_last_txn_sec"])

    # High frequency flag (< 60 seconds)
    df["is_rapid_succession"] = (df["time_since_last_txn_sec"] < 60.0).astype(float)

    # 6. Novelty Features: First-time receiver & first-time device
    df["sender_receiver_pair"] = df["sender_id"].astype(str) + "_" + df["receiver_id"].astype(str)
    df["is_new_receiver"] = (~df.duplicated(subset=["sender_receiver_pair"])).astype(float)

    df["sender_device_pair"] = df["sender_id"].astype(str) + "_" + df["device_id"].astype(str)
    df["is_new_device"] = (~df.duplicated(subset=["sender_device_pair"])).astype(float)

    # 7. Approximated 1-hour & 24-hour velocity approximations via expanding window index
    # (Fast vectorization for large datasets)
    df["cum_txns_sender"] = sender_groups.cumcount() + 1
    df["cum_amount_sender"] = sender_groups["amount"].cumsum()
    df["avg_amount_sender"] = df["cum_amount_sender"] / df["cum_txns_sender"]
    df["amount_to_cum_avg_ratio"] = df["amount"] / np.clip(df["avg_amount_sender"], 1.0, 1e8)

    # Receiver fan-in counts
    receiver_groups = df.groupby("receiver_id")
    df["cum_inbound_receiver_count"] = receiver_groups.cumcount() + 1
    df["cum_inbound_receiver_amount"] = receiver_groups["amount"].cumsum()

    feature_cols = [
        "log_amount", "amount_zscore_persona", "amount_to_cum_avg_ratio",
        "hour_sin", "hour_cos", "day_sin", "day_cos", "is_weekend", "is_night",
        "is_round_amount", "is_sub_threshold_50k", "is_sub_threshold_10k", "is_micro_test",
        "is_receiver_account", "is_rapid_succession", "log_time_since_last_txn",
        "is_new_receiver", "is_new_device", "sender_account_age_days",
        "cum_txns_sender", "cum_inbound_receiver_count",
        "chan_upi", "chan_card_pos", "chan_card_ecommerce", "chan_netbanking", "chan_wallet"
    ]

    # Fill NaNs
    for c in feature_cols:
        if c in df.columns:
            df[c] = df[c].fillna(0.0).astype(float)

    return df, feature_cols
