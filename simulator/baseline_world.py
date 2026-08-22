"""Baseline world generator for legitimate payment ecosystems.

Implements realistic persona generation, merchant ecosystems, and dependent transaction
generation following log-normal income/amount profiles, diurnal bimodal temporal patterns,
and realistic channel distributions.
"""

from typing import List, Dict, Any, Optional, Tuple
import datetime
import numpy as np
import pandas as pd
from faker import Faker

fake = Faker()
Faker.seed(42)
np.random.seed(42)


# Income brackets with (mean_log_income, sigma_log_income, avg_ticket_mean, avg_ticket_sigma)
INCOME_BRACKETS = {
    "low": {"weight": 0.35, "income_range": (15000, 35000), "ticket_mu": 5.2, "ticket_sigma": 0.8},       # ~$180 / Rs 800
    "middle": {"weight": 0.45, "income_range": (35000, 100000), "ticket_mu": 6.8, "ticket_sigma": 0.9},    # ~$900 / Rs 3,500
    "high": {"weight": 0.15, "income_range": (100000, 300000), "ticket_mu": 8.0, "ticket_sigma": 1.0},    # ~$3,000 / Rs 15,000
    "ultra_high": {"weight": 0.05, "income_range": (300000, 1000000), "ticket_mu": 9.5, "ticket_sigma": 1.1} # ~$13,000 / Rs 70,000
}

MERCHANT_CATEGORIES = [
    "grocery", "food_delivery", "utilities", "e_commerce", "electronics",
    "travel_hospitality", "fuel", "entertainment", "healthcare", "p2p_transfer"
]

INDIAN_CITIES = [
    "Mumbai", "Bengaluru", "Delhi-NCR", "Hyderabad", "Chennai",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow", "Chandigarh", "Kochi"
]

PAYMENT_CHANNELS = ["upi", "card_pos", "card_ecommerce", "netbanking", "wallet"]
CHANNEL_PROBS = [0.55, 0.15, 0.15, 0.10, 0.05]


def generate_personas(n: int = 500) -> pd.DataFrame:
    """Generates synthetic legitimate customer personas with socioeconomic & behavioral profiles."""
    brackets = list(INCOME_BRACKETS.keys())
    bracket_weights = [INCOME_BRACKETS[b]["weight"] for b in brackets]

    records = []
    for i in range(n):
        cust_id = f"CUST_{i+1:05d}"
        bracket = np.random.choice(brackets, p=bracket_weights)
        inc_min, inc_max = INCOME_BRACKETS[bracket]["income_range"]
        monthly_income = float(np.random.uniform(inc_min, inc_max))
        home_city = np.random.choice(INDIAN_CITIES)
        account_age_days = int(np.random.gamma(shape=3.0, scale=120) + 15)  # 15 to 1500 days

        # Primary and secondary devices
        primary_device = f"DEV_{np.random.randint(10000, 99999)}"
        num_devices = np.random.choice([1, 2, 3], p=[0.75, 0.20, 0.05])
        devices = [primary_device] + [f"DEV_{np.random.randint(10000, 99999)}" for _ in range(num_devices - 1)]

        # Category affinity
        num_cats = np.random.randint(3, 7)
        pref_cats = list(np.random.choice(MERCHANT_CATEGORIES, size=num_cats, replace=False))

        # Personal average daily transaction frequency (lambda for Poisson process)
        daily_lambda = float(np.clip(np.random.gamma(shape=2.0, scale=0.8), 0.3, 5.0))

        records.append({
            "customer_id": cust_id,
            "name": fake.name(),
            "income_bracket": bracket,
            "monthly_income": round(monthly_income, 2),
            "home_geo": home_city,
            "account_age_days": account_age_days,
            "primary_device_id": primary_device,
            "known_devices": devices,
            "preferred_categories": pref_cats,
            "daily_txn_lambda": round(daily_lambda, 2),
            "ticket_mu": INCOME_BRACKETS[bracket]["ticket_mu"],
            "ticket_sigma": INCOME_BRACKETS[bracket]["ticket_sigma"],
            "risk_score_baseline": round(float(np.random.beta(1.5, 20.0)), 4)
        })

    return pd.DataFrame(records)


def generate_merchants(n: int = 80) -> pd.DataFrame:
    """Generates synthetic merchants with risk tiers and category profiles."""
    records = []
    for i in range(n):
        m_id = f"MERCH_{i+1:04d}"
        cat = np.random.choice(MERCHANT_CATEGORIES)
        geo = np.random.choice(INDIAN_CITIES)
        risk_tier = np.random.choice(["low", "medium", "high"], p=[0.80, 0.16, 0.04])
        onboarding_days_ago = int(np.random.uniform(30, 1800))
        mcc = 5000 + (hash(cat) % 800)

        records.append({
            "merchant_id": m_id,
            "merchant_name": f"{fake.company()} {cat.capitalize()}",
            "category": cat,
            "mcc": mcc,
            "geo": geo,
            "risk_tier": risk_tier,
            "onboarding_days_ago": onboarding_days_ago,
            "settlement_cycle": "T+1" if risk_tier != "high" else "T+3"
        })

    return pd.DataFrame(records)


def _sample_bimodal_diurnal_hour() -> int:
    """Samples hours of the day using bimodal distribution (peaks at 11am and 8pm)."""
    # 65% around morning/evening peaks, 25% afternoon, 10% late night
    mode = np.random.choice(["morning_peak", "evening_peak", "afternoon", "night"], p=[0.40, 0.40, 0.15, 0.05])
    if mode == "morning_peak":
        hour = int(np.random.normal(loc=11.5, scale=1.5))
    elif mode == "evening_peak":
        hour = int(np.random.normal(loc=19.5, scale=1.8))
    elif mode == "afternoon":
        hour = int(np.random.normal(loc=15.0, scale=1.2))
    else:
        hour = int(np.random.choice([0, 1, 2, 3, 4, 5, 6, 23]))
    return int(np.clip(hour, 0, 23))


def generate_legit_transactions(
    personas_df: pd.DataFrame,
    merchants_df: pd.DataFrame,
    days: int = 30,
    start_date: Optional[datetime.datetime] = None
) -> pd.DataFrame:
    """Generates synthetic legitimate transactions preserving real-world dependencies.

    Dependencies preserved:
    1. Persona income bracket -> Log-normal transaction amount.
    2. Persona active hours -> Bimodal diurnal distribution (morning + evening).
    3. Inter-arrival time -> Poisson arrival process per persona.
    4. Merchant affinity -> Personas mostly transact with preferred merchant categories.
    5. Geolocation consistency -> 95% home city, 5% travel / roaming.
    """
    if start_date is None:
        start_date = datetime.datetime(2026, 7, 1, 0, 0, 0)

    merchants_by_cat = {}
    for cat in MERCHANT_CATEGORIES:
        m_subset = merchants_df[merchants_df["category"] == cat]["merchant_id"].values
        if len(m_subset) == 0:
            m_subset = merchants_df["merchant_id"].values
        merchants_by_cat[cat] = m_subset

    all_cust_ids = personas_df["customer_id"].values
    txns = []
    txn_counter = 1

    for _, persona in personas_df.iterrows():
        cust_id = persona["customer_id"]
        daily_lam = persona["daily_txn_lambda"]
        mu = persona["ticket_mu"]
        sigma = persona["ticket_sigma"]
        pref_cats = persona["preferred_categories"]
        home_geo = persona["home_geo"]
        devices = persona["known_devices"]

        # Number of transactions over the simulation window
        total_txns = np.random.poisson(lam=daily_lam * days)
        if total_txns <= 0:
            total_txns = 1

        # Generate timestamps
        day_offsets = np.random.uniform(0, days, size=total_txns)
        day_offsets.sort()

        for d_offset in day_offsets:
            hour = _sample_bimodal_diurnal_hour()
            minute = int(np.random.randint(0, 60))
            second = int(np.random.randint(0, 60))

            txn_time = start_date + datetime.timedelta(days=float(d_offset), hours=hour, minutes=minute, seconds=second)

            # Amount: log-normal with bounds
            raw_amt = np.random.lognormal(mean=mu, sigma=sigma)
            amount = float(np.clip(raw_amt, 10.0, 250000.0))

            # Channel & Category
            channel = np.random.choice(PAYMENT_CHANNELS, p=CHANNEL_PROBS)

            # Category choice (85% preferred, 15% random)
            if np.random.rand() < 0.85 and len(pref_cats) > 0:
                cat = np.random.choice(pref_cats)
            else:
                cat = np.random.choice(MERCHANT_CATEGORIES)

            # Target Receiver: P2P or Merchant
            if cat == "p2p_transfer" or channel == "upi" and np.random.rand() < 0.30:
                # Transact with another persona
                receiver_id = np.random.choice(all_cust_ids)
                while receiver_id == cust_id:
                    receiver_id = np.random.choice(all_cust_ids)
                receiver_type = "account"
                target_mcc = 6538  # P2P transfer MCC
            else:
                available_merchants = merchants_by_cat.get(cat, merchants_df["merchant_id"].values)
                receiver_id = np.random.choice(available_merchants)
                receiver_type = "merchant"
                target_mcc = 5411

            # Device selection (92% primary, 8% alternate known)
            device_id = devices[0] if (np.random.rand() < 0.92 or len(devices) == 1) else devices[1]

            # Geo consistency (94% home city, 6% other city)
            geo = home_geo if np.random.rand() < 0.94 else np.random.choice(INDIAN_CITIES)

            txns.append({
                "transaction_id": f"TXN_{txn_counter:08d}",
                "timestamp": txn_time,
                "sender_id": cust_id,
                "receiver_id": receiver_id,
                "receiver_type": receiver_type,
                "amount": round(amount, 2),
                "channel": channel,
                "category": cat,
                "mcc": target_mcc,
                "device_id": device_id,
                "geo": geo,
                "is_fraud": 0,
                "attack_id": "LEGIT",
                "attack_layer": "none",
                "attack_name": "legitimate_baseline",
                "flow_hop_index": 0
            })
            txn_counter += 1

    df_txns = pd.DataFrame(txns)
    df_txns.sort_values(by="timestamp", inplace=True)
    df_txns.reset_index(drop=True, inplace=True)
    return df_txns


def generate_baseline_dataset(n_personas: int = 500, n_merchants: int = 80, days: int = 30) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Convenience generator for a full consistent baseline world."""
    personas = generate_personas(n_personas)
    merchants = generate_merchants(n_merchants)
    txns = generate_legit_transactions(personas, merchants, days=days)
    return personas, merchants, txns
