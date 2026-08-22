"""Scenario Registry for synthetic attack episode generation in SentinelLoop AI.

Maps every taxonomy simulator_template to an episode generator producing labeled fraud
transactions that accurately simulate the signature behavioral patterns, sequences,
and graph topology of payment attacks.
"""

from typing import Dict, Any, Callable, List, Optional
import datetime
import numpy as np
import pandas as pd

from simulator.baseline_world import INDIAN_CITIES, MERCHANT_CATEGORIES, PAYMENT_CHANNELS


# ---------------------------------------------------------------------------
# Mule & Money-Flow Priority Generators
# ---------------------------------------------------------------------------

def mule_fan_in_v1(
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Simulates fan-in mule funneling: multiple distinct victim accounts transfer

    funds rapidly to a central mule account, followed by an immediate outbound sweep.
    """
    params = params or {}
    n_senders = params.get("n_senders", 12)
    window_minutes = params.get("window_minutes", 45)
    amount_min = params.get("amount_min", 4000)
    amount_max = params.get("amount_max", 18000)

    # Pick a mule account and victim accounts
    all_custs = personas["customer_id"].values
    mule_id = np.random.choice(all_custs)
    available_senders = [c for c in all_custs if c != mule_id]
    senders = np.random.choice(available_senders, size=min(n_senders, len(available_senders)), replace=False)

    # Pick a random base timestamp within the middle of the dataset
    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=3)
    max_time = base_txns["timestamp"].max() - datetime.timedelta(days=2)
    start_ts = min_time + datetime.timedelta(seconds=np.random.uniform(0, (max_time - min_time).total_seconds()))

    records = []
    total_inbound = 0.0

    # Inbound transfers from distinct victims to mule
    for i, s_id in enumerate(senders):
        offset_sec = np.random.uniform(0, window_minutes * 60)
        ts = start_ts + datetime.timedelta(seconds=offset_sec)
        amt = round(float(np.random.uniform(amount_min, amount_max)), 2)
        total_inbound += amt

        records.append({
            "transaction_id": f"ATK_FANIN_IN_{i+1:04d}_{np.random.randint(1000, 9999)}",
            "timestamp": ts,
            "sender_id": s_id,
            "receiver_id": mule_id,
            "receiver_type": "account",
            "amount": amt,
            "channel": "upi",
            "category": "p2p_transfer",
            "mcc": 6538,
            "device_id": f"DEV_VICTIM_{i:03d}",
            "geo": np.random.choice(["Mumbai", "Delhi-NCR", "Bengaluru", "Pune"]),
            "is_fraud": 1,
            "attack_id": scenario_meta.get("attack_id", "SCN-022") if scenario_meta else "SCN-022",
            "attack_layer": "mule_and_money_flow",
            "attack_name": "fan_in_mule_funneling",
            "flow_hop_index": 1
        })

    # Outbound sweep by mule within 10 minutes of last inbound
    latest_inbound = max(r["timestamp"] for r in records)
    outbound_ts = latest_inbound + datetime.timedelta(minutes=np.random.uniform(2, 8))
    outbound_dest = f"ACC_MULE_EXIT_{np.random.randint(1000, 9999)}"

    records.append({
        "transaction_id": f"ATK_FANIN_OUT_{np.random.randint(1000, 9999)}",
        "timestamp": outbound_ts,
        "sender_id": mule_id,
        "receiver_id": outbound_dest,
        "receiver_type": "account",
        "amount": round(total_inbound * 0.98, 2),  # 2% fee / leakage
        "channel": "imps",
        "category": "p2p_transfer",
        "mcc": 6538,
        "device_id": f"DEV_MULE_CENTRAL_{np.random.randint(100, 999)}",
        "geo": "Kolkata",
        "is_fraud": 1,
        "attack_id": scenario_meta.get("attack_id", "SCN-022") if scenario_meta else "SCN-022",
        "attack_layer": "mule_and_money_flow",
        "attack_name": "fan_in_mule_sweep",
        "flow_hop_index": 2
    })

    return pd.DataFrame(records)


def mule_fan_out_v1(
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Simulates fan-out mule dispersal: one source account receives large illicit credit

    and immediately fractures it into 10-25 parallel outbound transfers.
    """
    params = params or {}
    n_receivers = params.get("n_receivers", 15)
    total_amount = params.get("total_amount", 450000.0)
    window_minutes = params.get("window_minutes", 20)

    all_custs = personas["customer_id"].values
    source_mule = np.random.choice(all_custs)
    available_receivers = [c for c in all_custs if c != source_mule]
    receivers = np.random.choice(available_receivers, size=min(n_receivers, len(available_receivers)), replace=False)

    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=2)
    max_time = base_txns["timestamp"].max() - datetime.timedelta(days=2)
    start_ts = min_time + datetime.timedelta(seconds=np.random.uniform(0, (max_time - min_time).total_seconds()))

    records = []
    # Inbound major credit
    records.append({
        "transaction_id": f"ATK_FANOUT_IN_{np.random.randint(1000, 9999)}",
        "timestamp": start_ts,
        "sender_id": f"SRC_EXTERNAL_BREACH_{np.random.randint(100, 999)}",
        "receiver_id": source_mule,
        "receiver_type": "account",
        "amount": round(total_amount, 2),
        "channel": "rtgs",
        "category": "p2p_transfer",
        "mcc": 6538,
        "device_id": "DEV_UNTRUSTED_INJECT",
        "geo": "Mumbai",
        "is_fraud": 1,
        "attack_id": scenario_meta.get("attack_id", "SCN-023") if scenario_meta else "SCN-023",
        "attack_layer": "mule_and_money_flow",
        "attack_name": "fan_out_source_credit",
        "flow_hop_index": 1
    })

    # Rapid split payouts
    split_amts = np.random.dirichlet(np.ones(len(receivers))) * (total_amount * 0.96)
    for i, (r_id, amt) in enumerate(zip(receivers, split_amts)):
        offset_sec = np.random.uniform(60, window_minutes * 60)
        records.append({
            "transaction_id": f"ATK_FANOUT_SPLIT_{i+1:03d}_{np.random.randint(1000, 9999)}",
            "timestamp": start_ts + datetime.timedelta(seconds=offset_sec),
            "sender_id": source_mule,
            "receiver_id": r_id,
            "receiver_type": "account",
            "amount": round(float(amt), 2),
            "channel": "upi",
            "category": "p2p_transfer",
            "mcc": 6538,
            "device_id": f"DEV_MULE_MASTER_{source_mule}",
            "geo": "Delhi-NCR",
            "is_fraud": 1,
            "attack_id": scenario_meta.get("attack_id", "SCN-023") if scenario_meta else "SCN-023",
            "attack_layer": "mule_and_money_flow",
            "attack_name": "fan_out_mule_dispersal",
            "flow_hop_index": 2
        })

    return pd.DataFrame(records)


def synchronized_burst_cashout_v1(
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Simulates synchronized ATM/POS cash-out burst across multiple geographic locations."""
    params = params or {}
    n_atms = params.get("n_atms", 8)
    burst_window_minutes = params.get("burst_window_minutes", 12)
    max_atm_limit = params.get("max_atm_limit", 20000)

    all_custs = personas["customer_id"].values
    target_cust = np.random.choice(all_custs)
    cities = np.random.choice(INDIAN_CITIES, size=min(n_atms, len(INDIAN_CITIES)), replace=False)

    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=4)
    start_ts = min_time + datetime.timedelta(hours=float(np.random.uniform(1, 400)))

    records = []
    for i, city in enumerate(cities):
        ts = start_ts + datetime.timedelta(seconds=np.random.uniform(0, burst_window_minutes * 60))
        amt = float(max_atm_limit - np.random.choice([0, 500, 1000]))
        records.append({
            "transaction_id": f"ATK_ATM_BURST_{i+1:02d}_{np.random.randint(1000, 9999)}",
            "timestamp": ts,
            "sender_id": target_cust,
            "receiver_id": f"ATM_TERMINAL_{city[:3].upper()}_{np.random.randint(100, 999)}",
            "receiver_type": "merchant",
            "amount": round(amt, 2),
            "channel": "card_pos",
            "category": "utilities",
            "mcc": 6011,  # ATM cash disbursement
            "device_id": f"POS_CLONED_TERMINAL_{city[:3]}",
            "geo": city,
            "is_fraud": 1,
            "attack_id": scenario_meta.get("attack_id", "SCN-024") if scenario_meta else "SCN-024",
            "attack_layer": "mule_and_money_flow",
            "attack_name": "synchronized_atm_cashout",
            "flow_hop_index": 1
        })

    return pd.DataFrame(records)


def vpa_rental_syndicate_v1(
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Simulates rented VPA syndicate where legitimate student/gig accounts are used

    by a syndicate with shared proxy devices for high turnover transactions.
    """
    params = params or {}
    n_txns = params.get("n_txns", 18)
    shared_device = "DEV_SYNDICATE_PROXY_889"
    all_custs = personas["customer_id"].values
    rented_vpa_cust = np.random.choice(all_custs)

    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=3)
    start_ts = min_time + datetime.timedelta(hours=float(np.random.uniform(5, 300)))

    records = []
    curr_time = start_ts
    for i in range(n_txns):
        curr_time += datetime.timedelta(minutes=float(np.random.uniform(2, 25)))
        counterparty = f"GAMBLING_USER_{np.random.randint(1000, 9999)}"
        is_inbound = (i % 2 == 0)

        sender = counterparty if is_inbound else rented_vpa_cust
        receiver = rented_vpa_cust if is_inbound else f"CRYPTO_DESK_{np.random.randint(10, 99)}"
        amt = round(float(np.random.uniform(1500, 45000)), 2)

        records.append({
            "transaction_id": f"ATK_VPA_RENTAL_{i+1:03d}_{np.random.randint(1000, 9999)}",
            "timestamp": curr_time,
            "sender_id": sender,
            "receiver_id": receiver,
            "receiver_type": "account",
            "amount": amt,
            "channel": "upi",
            "category": "p2p_transfer",
            "mcc": 6538,
            "device_id": shared_device,
            "geo": "Bengaluru",
            "is_fraud": 1,
            "attack_id": scenario_meta.get("attack_id", "SCN-025") if scenario_meta else "SCN-025",
            "attack_layer": "mule_and_money_flow",
            "attack_name": "vpa_rental_syndicate",
            "flow_hop_index": i % 3 + 1
        })

    return pd.DataFrame(records)


def multi_hop_layering_v1(
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Simulates rapid 4-6 hop cascading transfers across multiple intermediary bank accounts."""
    params = params or {}
    chain_length = params.get("chain_length", 5)
    initial_amount = params.get("initial_amount", 280000.0)

    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=2)
    start_ts = min_time + datetime.timedelta(hours=float(np.random.uniform(10, 250)))

    chain_nodes = [f"ACC_HOP_{i}_{np.random.randint(1000, 9999)}" for i in range(chain_length + 1)]
    records = []
    curr_ts = start_ts
    curr_amt = initial_amount

    for hop in range(chain_length):
        holding_sec = np.random.uniform(15, 75)  # Under 90 seconds
        curr_ts += datetime.timedelta(seconds=holding_sec)
        curr_amt = curr_amt * np.random.uniform(0.97, 0.99)  # Small fee deduction

        records.append({
            "transaction_id": f"ATK_MULTIHOP_HOP{hop+1}_{np.random.randint(1000, 9999)}",
            "timestamp": curr_ts,
            "sender_id": chain_nodes[hop],
            "receiver_id": chain_nodes[hop + 1],
            "receiver_type": "account",
            "amount": round(float(curr_amt), 2),
            "channel": "imps" if hop % 2 == 0 else "upi",
            "category": "p2p_transfer",
            "mcc": 6538,
            "device_id": f"DEV_HOP_AUTOMATION_{hop}",
            "geo": np.random.choice(INDIAN_CITIES),
            "is_fraud": 1,
            "attack_id": scenario_meta.get("attack_id", "SCN-026") if scenario_meta else "SCN-026",
            "attack_layer": "mule_and_money_flow",
            "attack_name": "multi_hop_cascading_transfer",
            "flow_hop_index": hop + 1
        })

    return pd.DataFrame(records)


def payments_bank_abuse_v1(
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Simulates low-friction wallet onboarding abused for rapid transit to merchant gift vouchers."""
    params = params or {}
    wallet_id = f"WALLET_MINI_KYC_{np.random.randint(10000, 99999)}"
    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=1)
    start_ts = min_time + datetime.timedelta(hours=float(np.random.uniform(5, 350)))

    records = []
    # Fraud inbound
    inbound_amt = round(float(np.random.uniform(9000, 10000)), 2)
    records.append({
        "transaction_id": f"ATK_WALLET_IN_{np.random.randint(1000, 9999)}",
        "timestamp": start_ts,
        "sender_id": f"VICTIM_P2P_{np.random.randint(100, 999)}",
        "receiver_id": wallet_id,
        "receiver_type": "account",
        "amount": inbound_amt,
        "channel": "upi",
        "category": "p2p_transfer",
        "mcc": 6538,
        "device_id": "DEV_EMULATOR_01",
        "geo": "Jaipur",
        "is_fraud": 1,
        "attack_id": scenario_meta.get("attack_id", "SCN-027") if scenario_meta else "SCN-027",
        "attack_layer": "mule_and_money_flow",
        "attack_name": "payments_bank_inbound",
        "flow_hop_index": 1
    })

    # Instant voucher purchase
    records.append({
        "transaction_id": f"ATK_WALLET_OUT_{np.random.randint(1000, 9999)}",
        "timestamp": start_ts + datetime.timedelta(seconds=np.random.uniform(40, 180)),
        "sender_id": wallet_id,
        "receiver_id": "MERCH_GIFT_VOUCHER_EXCHANGE",
        "receiver_type": "merchant",
        "amount": inbound_amt,
        "channel": "wallet",
        "category": "electronics",
        "mcc": 5732,
        "device_id": "DEV_EMULATOR_01",
        "geo": "Jaipur",
        "is_fraud": 1,
        "attack_id": scenario_meta.get("attack_id", "SCN-027") if scenario_meta else "SCN-027",
        "attack_layer": "mule_and_money_flow",
        "attack_name": "payments_bank_voucher_cashout",
        "flow_hop_index": 2
    })

    return pd.DataFrame(records)


def ephemeral_community_formation_v1(
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Simulates a short-lived dense community of accounts forming, circulating funds, and vanishing."""
    params = params or {}
    n_nodes = params.get("n_nodes", 8)
    n_txns = params.get("n_txns", 24)

    community_nodes = [f"ACC_EPHEMERAL_COMM_{i}_{np.random.randint(100, 999)}" for i in range(n_nodes)]
    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=5)
    start_ts = min_time + datetime.timedelta(hours=float(np.random.uniform(10, 200)))

    records = []
    curr_time = start_ts
    for i in range(n_txns):
        curr_time += datetime.timedelta(minutes=float(np.random.uniform(1, 15)))
        s = np.random.choice(community_nodes)
        r = np.random.choice([n for n in community_nodes if n != s])
        amt = round(float(np.random.uniform(15000, 85000)), 2)

        records.append({
            "transaction_id": f"ATK_COMMUNITY_{i+1:03d}_{np.random.randint(1000, 9999)}",
            "timestamp": curr_time,
            "sender_id": s,
            "receiver_id": r,
            "receiver_type": "account",
            "amount": amt,
            "channel": "upi",
            "category": "p2p_transfer",
            "mcc": 6538,
            "device_id": f"DEV_COMM_PROXY_{i % 3}",
            "geo": "Delhi-NCR",
            "is_fraud": 1,
            "attack_id": scenario_meta.get("attack_id", "SCN-028") if scenario_meta else "SCN-028",
            "attack_layer": "mule_and_money_flow",
            "attack_name": "ephemeral_community_circulation",
            "flow_hop_index": i % 4 + 1
        })

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Other Layer Generators (ATO, Social Eng, Cards, Agentic, Structuring, etc.)
# ---------------------------------------------------------------------------

def generic_scenario_generator(
    template_name: str,
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None,
    scenario_meta: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Robust parameterized generator handling scenarios across identity, ATO,

    social engineering, card testing, agentic commerce, and structuring.
    """
    params = params or {}
    scenario_meta = scenario_meta or {}
    layer = scenario_meta.get("layer", "transaction_layer")
    attack_id = scenario_meta.get("attack_id", "SCN-000")
    attack_name = scenario_meta.get("name", template_name)

    all_custs = personas["customer_id"].values
    min_time = base_txns["timestamp"].min() + datetime.timedelta(days=2)
    max_time = base_txns["timestamp"].max() - datetime.timedelta(days=2)
    start_ts = min_time + datetime.timedelta(seconds=np.random.uniform(0, (max_time - min_time).total_seconds()))

    records = []

    if "session_hijack" in template_name or "credential_stuffing" in template_name or "sim_swap" in template_name:
        # Account Takeover / Access (Multiple victims with multi-step drains)
        n_victims = params.get("n_victims", 8)
        drains_per_victim = params.get("drains_per_victim", 4)
        chosen_victims = np.random.choice(all_custs, size=min(n_victims, len(all_custs)), replace=False)

        for v_idx, victim in enumerate(chosen_victims):
            v_start = start_ts + datetime.timedelta(hours=float(v_idx * 12 + np.random.uniform(1, 6)))
            outbound_dest = f"MULE_ATO_DEST_{np.random.randint(100, 999)}"
            for i in range(drains_per_victim):
                ts = v_start + datetime.timedelta(minutes=i * 3 + np.random.uniform(0.5, 2.0))
                amt = round(float(np.random.uniform(15000, 85000)), 2)
                records.append({
                    "transaction_id": f"ATK_ATO_V{v_idx+1}_{i+1}_{np.random.randint(1000, 9999)}",
                    "timestamp": ts,
                    "sender_id": victim,
                    "receiver_id": outbound_dest,
                    "receiver_type": "account",
                    "amount": amt,
                    "channel": "netbanking" if "session" in template_name else "upi",
                    "category": "p2p_transfer",
                    "mcc": 6538,
                    "device_id": f"DEV_UNRECOGNIZED_HIJACK_{v_idx}",
                    "geo": "Moscow" if "proxy" in str(params) else "Kolkata",
                    "is_fraud": 1,
                    "attack_id": attack_id,
                    "attack_layer": layer,
                    "attack_name": attack_name,
                    "flow_hop_index": i + 1
                })

    elif "digital_arrest" in template_name or "investment_scam" in template_name or "family_emergency" in template_name:
        # Social Engineering (Generate multiple victim narratives with escalating transfer sequences)
        n_victims = params.get("n_victims", 12)
        chosen_victims = np.random.choice(all_custs, size=min(n_victims, len(all_custs)), replace=False)

        for v_idx, victim in enumerate(chosen_victims):
            v_start = start_ts + datetime.timedelta(hours=float(v_idx * 10 + np.random.uniform(1, 5)))
            scammer_vpa = f"FAKE_POLICE_OR_INVEST_{np.random.randint(100, 999)}"
            
            # Each victim undergoes a multi-step sequence (initial test -> large extortion/investment)
            n_steps = 3 if "investment" in template_name else 2
            for step in range(n_steps):
                ts = v_start + datetime.timedelta(minutes=step * 25 + np.random.uniform(2, 10))
                if "digital_arrest" in template_name:
                    amt = round(float(np.random.uniform(75000, 350000)), 2)
                elif "investment_scam" in template_name:
                    amt = round(float(5000.0 * (step + 1) + np.random.uniform(5000, 45000)), 2)
                else:
                    amt = round(float(np.random.uniform(20000, 95000)), 2)

                records.append({
                    "transaction_id": f"ATK_SOCENG_V{v_idx+1}_S{step+1}_{np.random.randint(1000, 9999)}",
                    "timestamp": ts,
                    "sender_id": victim,
                    "receiver_id": scammer_vpa,
                    "receiver_type": "account",
                    "amount": amt,
                    "channel": "rtgs" if amt > 200000 else "upi",
                    "category": "p2p_transfer",
                    "mcc": 6538,
                    "device_id": f"DEV_VICTIM_COERCED_{victim}",
                    "geo": "Delhi-NCR",
                    "is_fraud": 1,
                    "attack_id": attack_id,
                    "attack_layer": layer,
                    "attack_name": attack_name,
                    "flow_hop_index": step + 1
                })

    elif "smurfing" in template_name or "micro_structuring" in template_name:
        # Structuring below reporting threshold ($9,950 / Rs 49,900)
        target_acc = f"STRUCT_AGGREGATOR_{np.random.randint(100, 999)}"
        n_splits = params.get("n_splits", 25)
        for i in range(n_splits):
            ts = start_ts + datetime.timedelta(minutes=i * 8 + np.random.uniform(1, 4))
            amt = round(float(49500.0 - np.random.uniform(50, 400)), 2)  # just under 50k
            s = np.random.choice(all_custs)
            records.append({
                "transaction_id": f"ATK_SMURF_{i+1}_{np.random.randint(1000, 9999)}",
                "timestamp": ts,
                "sender_id": s,
                "receiver_id": target_acc,
                "receiver_type": "account",
                "amount": amt,
                "channel": "upi",
                "category": "p2p_transfer",
                "mcc": 6538,
                "device_id": f"DEV_SMURF_{i % 4}",
                "geo": "Mumbai",
                "is_fraud": 1,
                "attack_id": attack_id,
                "attack_layer": layer,
                "attack_name": attack_name,
                "flow_hop_index": 1
            })

    elif "card_testing" in template_name:
        # Card Testing / BIN Sequencing
        n_tests = params.get("n_tests", 35)
        charity_m = np.random.choice(merchants["merchant_id"].values)
        for i in range(n_tests):
            ts = start_ts + datetime.timedelta(seconds=i * 1.5 + np.random.uniform(0.1, 0.5))
            amt = round(float(np.random.choice([1.00, 2.00, 5.00])), 2)
            card_bot = f"CARD_TEST_BOT_{np.random.randint(10, 99)}"
            records.append({
                "transaction_id": f"ATK_BIN_TEST_{i+1:03d}_{np.random.randint(1000, 9999)}",
                "timestamp": ts,
                "sender_id": card_bot,
                "receiver_id": charity_m,
                "receiver_type": "merchant",
                "amount": amt,
                "channel": "card_ecommerce",
                "category": "utilities",
                "mcc": 8398,
                "device_id": "DEV_BOTNET_SERVER_99",
                "geo": "Hyderabad",
                "is_fraud": 1,
                "attack_id": attack_id,
                "attack_layer": layer,
                "attack_name": attack_name,
                "flow_hop_index": 1
            })

    elif "fake_merchant" in template_name or "collusive_merchant" in template_name:
        # Merchant Collusion / Bustout
        shell_merchant = f"MERCH_SHELL_{np.random.randint(1000, 9999)}"
        n_charges = params.get("n_charges", 25)
        for i in range(n_charges):
            ts = start_ts + datetime.timedelta(minutes=i * 10 + np.random.uniform(2, 6))
            amt = round(float(np.random.uniform(18000, 55000)), 2)
            stolen_card = f"STOLEN_CARD_USER_{np.random.randint(100, 999)}"
            records.append({
                "transaction_id": f"ATK_MERCH_FRAUD_{i+1}_{np.random.randint(1000, 9999)}",
                "timestamp": ts,
                "sender_id": stolen_card,
                "receiver_id": shell_merchant,
                "receiver_type": "merchant",
                "amount": amt,
                "channel": "card_pos",
                "category": "electronics",
                "mcc": 5732,
                "device_id": f"POS_SHELL_{shell_merchant}",
                "geo": "Ahmedabad",
                "is_fraud": 1,
                "attack_id": attack_id,
                "attack_layer": layer,
                "attack_name": attack_name,
                "flow_hop_index": 1
            })

    elif "synthetic_identity" in template_name or "forged_kyc" in template_name or "liveness" in template_name:
        # Identity Layer (Synthetic identities ramping up credit / onboarding abuse)
        n_identities = params.get("n_identities", 8)
        for syn_idx in range(n_identities):
            syn_id = f"SYN_ID_CUST_{np.random.randint(1000, 9999)}"
            syn_start = start_ts + datetime.timedelta(hours=float(syn_idx * 15 + np.random.uniform(1, 8)))
            for hop in range(3):
                ts = syn_start + datetime.timedelta(minutes=hop * 30 + np.random.uniform(2, 10))
                amt = round(float(np.random.uniform(30000, 90000)), 2)
                records.append({
                    "transaction_id": f"ATK_IDENTITY_{syn_idx+1}_{hop+1}_{np.random.randint(1000, 9999)}",
                    "timestamp": ts,
                    "sender_id": syn_id,
                    "receiver_id": f"MULE_EXIT_{np.random.randint(100, 999)}",
                    "receiver_type": "account",
                    "amount": amt,
                    "channel": "card_ecommerce" if hop == 0 else "upi",
                    "category": "p2p_transfer",
                    "mcc": 6538,
                    "device_id": f"DEV_VIRTUAL_MACHINE_{syn_idx}",
                    "geo": "Pune",
                    "is_fraud": 1,
                    "attack_id": attack_id,
                    "attack_layer": layer,
                    "attack_name": attack_name,
                    "flow_hop_index": hop + 1
                })

    elif "agent_scope" in template_name or "agent_collusion" in template_name:
        # Agentic Commerce
        agent_wallet = f"AI_AGENT_WALLET_{np.random.randint(100, 999)}"
        n_buys = params.get("n_buys", 20)
        for i in range(n_buys):
            ts = start_ts + datetime.timedelta(seconds=i * 45 + np.random.uniform(5, 20))
            amt = round(float(np.random.uniform(12000, 35000)), 2)
            records.append({
                "transaction_id": f"ATK_AGENT_DRAIN_{i+1}_{np.random.randint(1000, 9999)}",
                "timestamp": ts,
                "sender_id": agent_wallet,
                "receiver_id": f"UNAUTHORIZED_STORE_{np.random.randint(10, 99)}",
                "receiver_type": "merchant",
                "amount": amt,
                "channel": "wallet",
                "category": "electronics",
                "mcc": 5732,
                "device_id": "DEV_AUTONOMOUS_DAEMON_V2",
                "geo": "Bengaluru",
                "is_fraud": 1,
                "attack_id": attack_id,
                "attack_layer": layer,
                "attack_name": attack_name,
                "flow_hop_index": 1
            })

    else:
        # Default parameterized attack episode (multiple entities)
        n_items = params.get("n_txns", 25)
        for i in range(n_items):
            s = np.random.choice(all_custs)
            dest = f"ATK_DEST_ENTITY_{np.random.randint(100, 999)}"
            ts = start_ts + datetime.timedelta(minutes=i * 6 + np.random.uniform(0.5, 2.0))
            amt = round(float(np.random.uniform(8000, 65000)), 2)
            records.append({
                "transaction_id": f"ATK_GENERIC_{attack_id}_{i+1}_{np.random.randint(1000, 9999)}",
                "timestamp": ts,
                "sender_id": s,
                "receiver_id": dest,
                "receiver_type": "account",
                "amount": amt,
                "channel": "upi",
                "category": "p2p_transfer",
                "mcc": 6538,
                "device_id": f"DEV_ATK_{np.random.randint(100, 999)}",
                "geo": np.random.choice(INDIAN_CITIES),
                "is_fraud": 1,
                "attack_id": attack_id,
                "attack_layer": layer,
                "attack_name": attack_name,
                "flow_hop_index": i + 1
            })

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Template Registry Map
# ---------------------------------------------------------------------------

SCENARIO_GENERATOR_MAP: Dict[str, Callable[..., pd.DataFrame]] = {
    "mule_fan_in_v1": mule_fan_in_v1,
    "mule_fan_out_v1": mule_fan_out_v1,
    "synchronized_burst_cashout_v1": synchronized_burst_cashout_v1,
    "vpa_rental_syndicate_v1": vpa_rental_syndicate_v1,
    "multi_hop_layering_v1": multi_hop_layering_v1,
    "payments_bank_abuse_v1": payments_bank_abuse_v1,
    "ephemeral_community_formation_v1": ephemeral_community_formation_v1,
}


def generate_scenario_episode(
    scenario: Dict[str, Any],
    personas: pd.DataFrame,
    merchants: pd.DataFrame,
    base_txns: pd.DataFrame,
    params: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Dispatches generation for a given scenario definition to its mapped generator."""
    template = scenario.get("simulator_template", "generic")
    if template in SCENARIO_GENERATOR_MAP:
        return SCENARIO_GENERATOR_MAP[template](
            personas=personas,
            merchants=merchants,
            base_txns=base_txns,
            params=params,
            scenario_meta=scenario
        )
    else:
        return generic_scenario_generator(
            template_name=template,
            personas=personas,
            merchants=merchants,
            base_txns=base_txns,
            params=params,
            scenario_meta=scenario
        )
