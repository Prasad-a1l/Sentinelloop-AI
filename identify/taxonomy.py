"""Attack taxonomy definitions for SentinelLoop AI.

Defines an 11-layer payment fraud taxonomy covering 34+ distinct attack scenarios,
with specialized emphasis on money-flow / mule networks, digital payment rails (UPI/Cards),
social engineering, synthetic identities, and agentic commerce.
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field


class AttackScenario(BaseModel):
    attack_id: str
    layer: str
    rail: str
    name: str
    entry_condition: List[str]
    behavioral_signals: List[str]
    sequence: List[str]
    simulator_template: str
    expected_detector_gap: str
    mitigations: List[str]
    description: str = ""
    severity: str = "high"


TAXONOMY: List[Dict[str, Any]] = [
    # -------------------------------------------------------------------------
    # Layer 1: Identity Layer (3 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-001",
        "layer": "identity",
        "rail": "cards_and_accounts",
        "name": "Synthetic Identity Fabrication & Aging",
        "entry_condition": ["thin_credit_file", "newly_minted_ssn_pan", "unverified_residential_address"],
        "behavioral_signals": ["gradual_credit_line_seasoning", "isolated_entity_cluster", "discrepant_device_footprint"],
        "sequence": ["identity_seeding", "benign_micro_activity", "credit_limit_ramp", "sudden_bust_out"],
        "simulator_template": "synthetic_identity_bustout_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["document_authenticity_challenge", "credit_bureau_depth_check", "manual_kyc_verification"],
        "description": "Fraudster creates identity from mix of real and fake credentials, seasons it for months, then busts out max credit line.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-002",
        "layer": "identity",
        "rail": "upi_and_banking",
        "name": "Forged KYC Document Injection",
        "entry_condition": ["digital_onboarding", "ocr_auto_pass", "image_metadata_tampered"],
        "behavioral_signals": ["repeated_document_hash_variation", "ip_geo_mismatch", "automated_form_fill_speed"],
        "sequence": ["tampered_doc_upload", "instant_account_activation", "rapid_beneficiary_addition", "test_outflow"],
        "simulator_template": "forged_kyc_onboarding_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["strict_liveness_challenge", "national_id_db_api_lookup", "delayed_high_value_limits"],
        "description": "High-resolution digital forgery submitted during unassisted digital onboarding.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-003",
        "layer": "identity",
        "rail": "biometric_auth",
        "name": "Liveness-Injection & Deepfake Bypass",
        "entry_condition": ["virtual_camera_hook", "replayed_video_stream", "low_entropy_facial_microexpression"],
        "behavioral_signals": ["device_camera_driver_anomaly", "framerate_jitter", "perfect_lighting_vectors"],
        "sequence": ["virtual_cam_init", "spoofed_selfie_auth", "privilege_escalation", "funds_exfiltration"],
        "simulator_template": "liveness_injection_v1",
        "expected_detector_gap": "anomaly",
        "mitigations": ["hardware_attestation_check", "interactive_challenge_response", "step_up_in_person_call"],
        "description": "Synthetic injection of deepfake facial video directly into mobile webview stream during KYC.",
        "severity": "critical"
    },

    # -------------------------------------------------------------------------
    # Layer 2: Account-Access Layer (3 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-004",
        "layer": "account_access",
        "rail": "mobile_banking",
        "name": "Account Takeover via Session Hijacking",
        "entry_condition": ["session_token_theft", "unrecognized_device_fingerprint", "new_asn_subnet"],
        "behavioral_signals": ["zero_keystroke_dynamics", "instant_nav_to_transfers", "browser_fingerprint_drift"],
        "sequence": ["token_reuse", "session_injection", "add_payee_bypass", "immediate_drain"],
        "simulator_template": "session_hijack_drain_v1",
        "expected_detector_gap": "sequence",
        "mitigations": ["session_binding_to_tls_cert", "step_up_biometrics", "instant_account_freeze"],
        "description": "Adversary captures web session cookie and bypasses login credentials directly into active session.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-005",
        "layer": "account_access",
        "rail": "upi_and_web",
        "name": "Distributed Credential-Stuffing Velocity",
        "entry_condition": ["leaked_credential_combo", "residential_proxy_network", "high_concurrency_login_attempts"],
        "behavioral_signals": ["high_failure_to_success_ratio", "wide_ip_dispersion", "uniform_request_interval"],
        "sequence": ["probe_batch_logins", "successful_login_auth", "credential_update", "funds_sweep"],
        "simulator_template": "credential_stuffing_burst_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["adaptive_rate_limiting", "bot_fingerprinting", "password_reset_trigger"],
        "description": "Automated botnet attempts millions of credential combinations across rotating proxy IPs.",
        "severity": "medium"
    },
    {
        "attack_id": "SCN-006",
        "layer": "account_access",
        "rail": "mobile_app",
        "name": "SIM Swap & Silent Device Migration",
        "entry_condition": ["imsi_change_within_24h", "fresh_device_bind", "password_reset_immediate"],
        "behavioral_signals": ["telco_sim_swap_signal", "device_id_change", "accelerated_fund_movement"],
        "sequence": ["sim_swap_event", "sms_otp_intercept", "device_re_registration", "max_limit_sweep"],
        "simulator_template": "sim_swap_takeover_v1",
        "expected_detector_gap": "sequence",
        "mitigations": ["telco_imsi_api_check", "24h_cooling_period_new_device", "hardware_token_mfa"],
        "description": "Criminal performs carrier SIM swap, receives OTPs, registers account on a new phone, and drains balances.",
        "severity": "critical"
    },

    # -------------------------------------------------------------------------
    # Layer 3: Authentication/Authorization Layer (3 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-007",
        "layer": "auth_and_authorization",
        "rail": "card_and_upi",
        "name": "Real-Time OTP-Relay / Vishing Gateway",
        "entry_condition": ["voice_call_active_during_txn", "unusual_auth_timestamp", "phishing_reverse_proxy"],
        "behavioral_signals": ["sub_second_otp_entry", "concurrent_session_different_geo", "call_in_progress_state"],
        "sequence": ["victim_tricked_on_call", "otp_entered_in_relay_site", "adversary_submits_to_bank", "funds_debited"],
        "simulator_template": "otp_relay_vishing_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["fido2_passkeys", "in_app_contextual_approval", "out_of_band_ivr_confirmation"],
        "description": "Adversary social engineers victim to read OTP while live proxy enters it into banking portal.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-008",
        "layer": "auth_and_authorization",
        "rail": "card_ecommerce",
        "name": "Step-Up Challenge Bypass via Fallback Downgrade",
        "entry_condition": ["deliberate_3ds_timeout", "downgrade_to_frictionless_rail", "merchant_risk_override"],
        "behavioral_signals": ["rapid_successive_3ds_failures", "channel_downgrade_pattern", "high_velocity_retry"],
        "sequence": ["3ds_challenge_triggered", "force_auth_failure", "trigger_retry_frictionless_endpoint", "settle"],
        "simulator_template": "step_up_downgrade_v1",
        "expected_detector_gap": "sequence",
        "mitigations": ["enforce_strict_3ds_policy", "deny_frictionless_post_failure", "merchant_liability_shift"],
        "description": "Attacker triggers 3D Secure failure repeatedly until transaction falls back to frictionless routing.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-009",
        "layer": "auth_and_authorization",
        "rail": "open_banking_api",
        "name": "OAuth Token Scope Poisoning",
        "entry_condition": ["third_party_app_integration", "malicious_consent_redirect", "elevated_token_scopes"],
        "behavioral_signals": ["api_call_volume_spike", "scope_usage_incongruent_with_app", "unusual_data_export"],
        "sequence": ["consent_hijack", "token_minted_with_payment_scope", "unattended_direct_debit", "exfiltration"],
        "simulator_template": "oauth_scope_poison_v1",
        "expected_detector_gap": "anomaly",
        "mitigations": ["fine_grained_api_authorization", "dynamic_scope_re_consent", "api_rate_anomalies_block"],
        "description": "Compromised third-party app uses elevated OAuth scopes to trigger unintended automated debits.",
        "severity": "high"
    },

    # -------------------------------------------------------------------------
    # Layer 4: Customer Social-Engineering Layer (3 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-010",
        "layer": "social_engineering",
        "rail": "upi_and_rtgs",
        "name": "Digital Arrest / Law Enforcement Impersonation",
        "entry_condition": ["extended_live_call_duration", "victim_high_net_worth", "unprecedented_account_drain"],
        "behavioral_signals": ["fd_breaking_event", "large_lump_sum_to_new_beneficiary", "erratic_in_app_hesitation_time"],
        "sequence": ["coercive_video_call", "liquidate_term_deposits", "urgent_rtgs_transfer", "mule_dispersion"],
        "simulator_template": "digital_arrest_coercion_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["smart_cooling_delay_on_fd_break", "sentiment_stress_detection", "human_interception_call"],
        "description": "Victim is placed under fake 'digital arrest' by fraudsters impersonating police and forced to liquidate assets.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-011",
        "layer": "social_engineering",
        "rail": "upi_and_imps",
        "name": "Ponzi Investment Scam / High-Yield Narrative",
        "entry_condition": ["telegram_group_referral", "initial_micro_profit_deposit", "subsequent_exponential_transfer"],
        "behavioral_signals": ["escalating_deposit_staircase", "frequent_new_vpa_beneficiaries", "zero_merchant_category_match"],
        "sequence": ["initial_small_investment", "fake_profit_credit_return", "massive_principal_deposit", "platform_lockout"],
        "simulator_template": "investment_scam_staircase_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["scam_vpa_reputation_scoring", "investment_mcc_validation", "high_risk_beneficiary_warning"],
        "description": "Victim is enticed with fake returns on initial small sums, then lured into transferring life savings.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-012",
        "layer": "social_engineering",
        "rail": "instant_p2p",
        "name": "Family Emergency / Deepfake Voice Scam",
        "entry_condition": ["cloned_voice_audio_call", "panic_urgency_cue", "immediate_out_of_pattern_p2p"],
        "behavioral_signals": ["out_of_hours_instant_transfer", "first_time_untrusted_vpa", "device_movement_stress_vectors"],
        "sequence": ["spoofed_call_received", "urgent_plea_for_bail_medical", "instant_p2p_transfer", "phone_call_hangup"],
        "simulator_template": "family_emergency_deepfake_v1",
        "expected_detector_gap": "anomaly",
        "mitigations": ["beneficiary_relationship_verification", "out_of_pattern_speed_bump", "voice_liveness_check"],
        "description": "AI voice clone of relative convinces victim to urgently wire hospital or bail money to unknown account.",
        "severity": "high"
    },

    # -------------------------------------------------------------------------
    # Layer 5: Transaction Layer (3 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-013",
        "layer": "transaction_layer",
        "rail": "cross_channel",
        "name": "Smurfing & Micro-Structuring below Regulatory Limits",
        "entry_condition": ["strict_reporting_threshold_rule", "multiple_parallel_channels", "fragmented_amounts"],
        "behavioral_signals": ["amounts_just_under_threshold", "synchronized_multi_account_timing", "high_aggregate_volume"],
        "sequence": ["fragment_large_pool", "dispatch_micro_txns_under_limit", "re_aggregate_destination", "cash_out"],
        "simulator_template": "smurfing_structuring_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["aggregate_rolling_window_limit", "multi_channel_summation_rules", "dynamic_threshold_entropy"],
        "description": "Transactions calculatedly kept at $9,950 or Rs 49,900 to avoid mandatory AML threshold reporting.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-014",
        "layer": "transaction_layer",
        "rail": "upi_and_cards",
        "name": "Polymorphic Transaction Shape-Shifting",
        "entry_condition": ["adaptive_fraud_engine_probing", "varying_mcc_codes", "alternating_payment_methods"],
        "behavioral_signals": ["erratic_amount_distribution", "rapid_rail_switching", "randomized_inter_arrival_delays"],
        "sequence": ["card_purchase_micro", "upi_p2m_split", "wallet_load", "atm_qr_withdrawal"],
        "simulator_template": "polymorphic_rail_hop_v1",
        "expected_detector_gap": "sequence",
        "mitigations": ["cross_rail_unified_entity_scoring", "sequence_graph_embeddings", "entropy_anomaly_detection"],
        "description": "Attacker constantly mutates payment rails, amounts, and merchant categories to avoid rule-trigger patterns.",
        "severity": "medium"
    },
    {
        "attack_id": "SCN-015",
        "layer": "transaction_layer",
        "rail": "instant_rails",
        "name": "Rapid Micro-Burst High-Frequency Drain",
        "entry_condition": ["automated_api_script", "compromised_card_or_vpa", "low_latency_execution"],
        "behavioral_signals": ["50_transactions_per_minute", "identical_or_incrementing_amounts", "zero_human_delays"],
        "sequence": ["api_script_ignition", "fire_50_micro_charges", "exhaust_account_balance", "terminate_connection"],
        "simulator_template": "micro_burst_drain_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["sub_second_velocity_throttling", "client_proof_of_work", "token_concurrency_lock"],
        "description": "Automated scripts drain balance through hundreds of rapid micro-transactions in under 3 minutes.",
        "severity": "high"
    },

    # -------------------------------------------------------------------------
    # Layer 6: Merchant/E-commerce Layer (3 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-016",
        "layer": "merchant_and_ecommerce",
        "rail": "card_and_pos",
        "name": "Fake Merchant Shell Onboarding & Bust-Out",
        "entry_condition": ["dormant_registered_llc", "instant_merchant_onboarding", "zero_physical_storefront"],
        "behavioral_signals": ["100_percent_stolen_card_acceptance", "zero_normal_footfall_dispersion", "immediate_t_plus_0_settlement"],
        "sequence": ["merchant_account_approved", "funnel_stolen_card_volume", "request_express_settlement", "abandon_merchant_entity"],
        "simulator_template": "fake_merchant_bustout_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["merchant_kyb_site_inspection", "rolling_reserve_holdbacks", "cardholder_geo_congruence"],
        "description": "Fraud ring creates shell merchant, runs stolen credit cards through POS/PG, pockets settlement and vanishes.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-017",
        "layer": "merchant_and_ecommerce",
        "rail": "payment_gateway",
        "name": "Collusive Merchant-Customer Ring Laundering",
        "entry_condition": ["closed_loop_buyer_seller_syndicate", "inflated_invoice_values", "fictitious_goods"],
        "behavioral_signals": ["dense_bipartite_graph_component", "unrealistically_high_average_ticket", "zero_chargeback_rate_initially"],
        "sequence": ["ring_members_pay_merchant", "merchant_deducts_commission", "returns_clean_cash_to_ring", "cycle_repeats"],
        "simulator_template": "collusive_merchant_ring_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["bipartite_graph_clustering", "goods_logistics_tracking_sync", "tax_ein_verification"],
        "description": "Coordinated network of fake buyers transacting with friendly merchant to launder dirty funds as revenue.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-018",
        "layer": "merchant_and_ecommerce",
        "rail": "card_not_present",
        "name": "Triangular E-Commerce Interception Fraud",
        "entry_condition": ["discounted_marketplace_listing", "legit_buyer_orders_item", "attacker_uses_stolen_card"],
        "behavioral_signals": ["mismatch_between_billing_and_shipping", "new_account_high_ticket_drop", "card_geo_divergence"],
        "sequence": ["victim_pays_fraudster_on_fake_shop", "fraudster_buys_item_from_real_merchant_with_stolen_card", "item_shipped_to_victim", "chargeback_hits_merchant"],
        "simulator_template": "triangular_ecommerce_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["shipping_vs_billing_risk_penalty", "device_fingerprint_to_cardholder_match", "proxy_email_screening"],
        "description": "Attacker lists cheap goods, takes legitimate customer payment, buys item with stolen card for drop-shipment.",
        "severity": "medium"
    },

    # -------------------------------------------------------------------------
    # Layer 7: Payment-Network / Rail Layer (3 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-019",
        "layer": "payment_network_and_rail",
        "rail": "cards_payment_rail",
        "name": "Card Testing & BIN Sequencing Brute-Force",
        "entry_condition": ["valid_bin_range", "luhn_algorithm_generator", "low_security_charity_merchant"],
        "behavioral_signals": ["high_volume_1_dollar_attempts", "sequential_pan_numbers", "exponential_cvv_expiry_retries"],
        "sequence": ["probe_card_validity_on_donation_site", "identify_active_pans", "monetize_active_cards_elsewhere", "abandon_failed_bins"],
        "simulator_template": "card_testing_bin_sequence_v1",
        "expected_detector_gap": "sequence",
        "mitigations": ["network_level_bin_velocity_locks", "recaptcha_v3_on_micro_donations", "cvv_attempt_ban"],
        "description": "Automated brute-forcing of PAN expiration dates and CVVs across charity portals.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-020",
        "layer": "payment_network_and_rail",
        "rail": "upi_rail",
        "name": "Deceptive UPI Collect-Request Hijack",
        "entry_condition": ["marketplace_olx_seller_listing", "scammer_sends_collect_request", "deceptive_vpa_handle"],
        "behavioral_signals": ["collect_request_with_refund_remark", "urgency_in_upi_memo", "recipient_is_first_time_contact"],
        "sequence": ["scammer_promises_payment", "sends_deceptive_collect_request", "victim_enters_pin_thinking_receiving_money", "funds_debited"],
        "simulator_template": "upi_collect_deception_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["clear_in_app_ui_pay_vs_receive_warning", "collect_request_cooling_delay", "pin_entry_screen_memo_prominence"],
        "description": "Attacker sends UPI collect request with memo 'Pay 0 to receive Rs 25,000 refund', tricking user to enter PIN.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-021",
        "layer": "payment_network_and_rail",
        "rail": "recurring_mandates",
        "name": "Silent Autopay / e-Mandate Hijack",
        "entry_condition": ["standing_instruction_api", "deceptive_consent_checkbox", "delayed_execution_timer"],
        "behavioral_signals": ["max_limit_mandate_registration", "dormant_period_then_periodic_debits", "obscure_merchant_vpa"],
        "sequence": ["register_stealth_autopay_mandate", "wait_for_challenge_window_to_expire", "execute_recurring_max_debit", "funnel_to_mule"],
        "simulator_template": "autopay_mandate_hijack_v1",
        "expected_detector_gap": "anomaly",
        "mitigations": ["pre_debit_sms_notification_24h_prior", "easy_one_click_mandate_revocation", "mandate_risk_re_eval"],
        "description": "Malicious merchant sneaks high-limit recurring autopay mandate into a free-trial checkout.",
        "severity": "medium"
    },

    # -------------------------------------------------------------------------
    # Layer 8: Mule and Money-Flow Layer (PRIORITY — 7 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-022",
        "layer": "mule_and_money_flow",
        "rail": "upi_and_imps",
        "name": "Fan-In Mule Funneling & Aggregation",
        "entry_condition": ["freshly_onboarded_mule_account", "multiple_disparate_senders", "low_historical_balance"],
        "behavioral_signals": ["velocity_spike", "fan_in_ratio_high", "device_shared_across_accounts", "near_zero_holding_time"],
        "sequence": ["account_open", "dormant_period", "burst_inbound", "rapid_outbound_split"],
        "simulator_template": "mule_fan_in_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["dynamic_fan_in_inbound_cap", "graph_ego_cluster_hold", "step_up_kyc_on_velocity"],
        "description": "Single central mule account receives rapid small inbound transfers from 10-50 victims, aggregating funds before sweeping.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-023",
        "layer": "mule_and_money_flow",
        "rail": "instant_transfers",
        "name": "Fan-Out Mule Dispersal & Layering",
        "entry_condition": ["high_value_inbound_credit", "unverified_downstream_beneficiaries", "automated_batch_payout"],
        "behavioral_signals": ["high_outbound_entropy", "fan_out_ratio_high", "simultaneous_parallel_payouts"],
        "sequence": ["large_credit_arrival", "instant_split_into_20_sub_accounts", "parallel_transfers", "balance_reaches_zero"],
        "simulator_template": "mule_fan_out_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["unsettled_funds_velocity_limit", "downstream_graph_trace_freeze", "payout_concurrency_throttle"],
        "description": "Stolen lump sum arrives in primary account and is fractured into dozens of smaller transfers to child mules.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-024",
        "layer": "mule_and_money_flow",
        "rail": "atm_and_pos",
        "name": "Synchronized Burst ATM/POS Cash-Out",
        "entry_condition": ["multiple_cards_cloned_or_mules", "coordinated_physical_locations", "off_peak_hours"],
        "behavioral_signals": ["simultaneous_atm_withdrawals_across_geos", "repeated_max_atm_limit_pulls", "account_exhaustion"],
        "sequence": ["funds_land_in_mule_cluster", "simultaneous_cash_pull_across_cities", "account_balance_zeroed_in_10min", "cards_discarded"],
        "simulator_template": "synchronized_burst_cashout_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["cluster_level_emergency_debit_lock", "atm_velocity_anomaly_tripwire", "geo_velocity_cross_check"],
        "description": "Criminal network coordinates simultaneous physical ATM cash withdrawals across 15 locations within 5 minutes.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-025",
        "layer": "mule_and_money_flow",
        "rail": "upi_p2p",
        "name": "VPA-Rental Networks & Syndicate Pooling",
        "entry_condition": ["student_or_gig_worker_vpa_rented", "shared_ip_proxy_management", "high_turnover_rate"],
        "behavioral_signals": ["device_ip_pool_overlap", "sudden_shift_in_sender_counterparties", "vpa_activity_burst"],
        "sequence": ["vpa_handed_over_to_syndicate", "syndicate_routes_illicit_p2p", "commission_retained", "funds_forwarded_to_crypto_ramp"],
        "simulator_template": "vpa_rental_syndicate_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["device_fingerprint_clustering", "vpa_reputation_pooling", "cross_account_hardware_id_freeze"],
        "description": "College students rent their UPI VPAs for weekly commissions to gambling/phishing syndicates.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-026",
        "layer": "mule_and_money_flow",
        "rail": "inter_bank_clearing",
        "name": "Layered Multi-Hop Cascading Transfers",
        "entry_condition": ["cross_bank_routing", "intermediary_payments_bank_accounts", "staggered_timing"],
        "behavioral_signals": ["multi_hop_chain_length_gte_4", "retention_time_under_60s_per_hop", "diminishing_hop_amounts_due_fees"],
        "sequence": ["victim_debit", "hop_1_payments_bank", "hop_2_neo_bank", "hop_3_commercial_bank", "final_crypto_exchange_deposit"],
        "simulator_template": "multi_hop_layering_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["cross_institution_graph_telemetry", "rapid_inter_bank_clawback_api", "hop_velocity_scoring"],
        "description": "Dirty funds are passed like a hot potato across 4-6 different banks within minutes to break investigative trails.",
        "severity": "critical"
    },
    {
        "attack_id": "SCN-027",
        "layer": "mule_and_money_flow",
        "rail": "payments_bank_wallets",
        "name": "Payments-Bank Low-Friction Onboarding Abuse",
        "entry_condition": ["simplified_kyc_wallet", "high_inbound_turnover", "prepaid_instrument_rail"],
        "behavioral_signals": ["immediate_wallet_creation_to_max_turnover", "no_utility_or_recharge_use", "pure_transit_account_behavior"],
        "sequence": ["create_mini_kyc_wallet", "receive_p2p_fraud_proceeds", "instant_merchant_voucher_purchase", "resell_voucher_cash"],
        "simulator_template": "payments_bank_abuse_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["mini_kyc_velocity_caps", "voucher_purchase_cooling_period", "wallet_to_merchant_risk_weight"],
        "description": "Exploitation of zero-balance, low-friction wallets as disposable transit stops for fraud proceeds.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-028",
        "layer": "mule_and_money_flow",
        "rail": "upi_and_neft",
        "name": "Short-Lived High-Velocity Community Formation",
        "entry_condition": ["sudden_dense_subgraph_creation", "transient_accounts_cluster", "temporal_synchronicity"],
        "behavioral_signals": ["graph_density_surge", "low_diameter_cluster", "high_internal_circulation_velocity"],
        "sequence": ["cluster_spawns_20_accounts", "circulate_and_wash_funds_internally", "funnel_to_root_node", "cluster_goes_dark"],
        "simulator_template": "ephemeral_community_formation_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["dynamic_graph_community_detection", "spectral_clustering_alerts", "rapid_containment_ring_fencing"],
        "description": "A tightly coupled temporary subgraph of 15-30 accounts appears, washes a batch of funds in 24 hours, and dissolves.",
        "severity": "critical"
    },

    # -------------------------------------------------------------------------
    # Layer 9: Cross-Border / Laundering Layer (2 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-029",
        "layer": "cross_border",
        "rail": "swift_and_remittance",
        "name": "High-Risk Corridor Hopping & Bridge Laundering",
        "entry_condition": ["international_remittance_rail", "jurisdiction_regulatory_arbitrage", "frequent_currency_conversion"],
        "behavioral_signals": ["rapid_forex_turnover", "sanctioned_border_corridor_proximity", "fictitious_consulting_invoice"],
        "sequence": ["local_illicit_aggregation", "convert_to_forex", "transfer_to_low_oversight_jurisdiction", "re_invest_clean"],
        "simulator_template": "corridor_hopping_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["corridor_risk_matrix", "cross_border_swift_aml_screening", "source_of_wealth_verification"],
        "description": "Rapid movement of funds across multiple international jurisdictions to exploit regulatory enforcement seams.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-030",
        "layer": "cross_border",
        "rail": "crypto_fiat_bridge",
        "name": "P2P Crypto-Fiat Arbitrage Funnel",
        "entry_condition": ["crypto_exchange_p2p_desk", "unverified_buyer_deposit", "instant_usdt_release"],
        "behavioral_signals": ["large_round_number_upi_to_p2p_traders", "high_velocity_p2p_order_matching", "frequent_memo_code_changes"],
        "sequence": ["fraud_victim_sends_upi_to_p2p_seller", "p2p_seller_releases_usdt_to_fraudster", "fraudster_mixes_crypto", "victim_files_chargeback_on_innocent_seller"],
        "simulator_template": "crypto_fiat_bridge_v1",
        "expected_detector_gap": "graph",
        "mitigations": ["crypto_desk_merchant_tagging", "escrow_settlement_delays", "vpa_freeze_propagation"],
        "description": "Fraudsters route victim bank transfers directly into crypto P2P sellers' accounts to buy unrecoverable USDT.",
        "severity": "critical"
    },

    # -------------------------------------------------------------------------
    # Layer 10: AI-Agent / Agentic-Commerce Layer (2 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-031",
        "layer": "agentic_commerce",
        "rail": "autonomous_agent_wallets",
        "name": "Autonomous Agent Unauthorized Scope Expansion",
        "entry_condition": ["delegated_ai_shopping_agent", "broad_authorization_token", "prompt_injection_attack"],
        "behavioral_signals": ["agent_api_divergence_from_user_intent", "unusual_product_category_purchases", "high_frequency_micro_delegations"],
        "sequence": ["agent_prompt_injected_via_web_page", "agent_initiates_unauthorized_high_ticket_buys", "goods_diverted_to_attacker_address", "budget_exhausted"],
        "simulator_template": "agent_scope_expansion_v1",
        "expected_detector_gap": "anomaly",
        "mitigations": ["strict_agent_budget_caps", "semantic_intent_matching_filter", "user_confirmation_on_category_shift"],
        "description": "An autonomous purchasing agent is manipulated via indirect prompt injection to drain its spending allowance.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-032",
        "layer": "agentic_commerce",
        "rail": "multi_agent_marketplaces",
        "name": "Multi-Agent Collusive Market Manipulation",
        "entry_condition": ["autonomous_bidding_bots", "shared_covert_communication_channel", "micro_transaction_clearing"],
        "behavioral_signals": ["coordinated_bid_escalation", "zero_variance_in_agent_reaction_latencies", "artificial_price_spikes"],
        "sequence": ["bot_cluster_corners_liquidity", "artificially_inflates_bid_price", "unwitting_human_buys_top", "syndicate_bots_cash_out"],
        "simulator_template": "agent_collusion_market_v1",
        "expected_detector_gap": "sequence",
        "mitigations": ["agent_fingerprinting_and_graph_coordination_check", "order_book_entropy_analysis", "circuit_breaker"],
        "description": "Syndicate of autonomous trading/shopping bots collude to front-run and manipulate prices in automated markets.",
        "severity": "medium"
    },

    # -------------------------------------------------------------------------
    # Layer 11: Operational / Model Layer (2 scenarios)
    # -------------------------------------------------------------------------
    {
        "attack_id": "SCN-033",
        "layer": "operational_and_model",
        "rail": "all_rails",
        "name": "Adversarial Feature Boundary Probing",
        "entry_condition": ["black_box_model_queries", "systematic_parameter_stepping", "low_penalty_rejects"],
        "behavioral_signals": ["monotonic_amount_increment_sequence", "sub_threshold_feature_exploration", "high_probe_repetition"],
        "sequence": ["submit_txn_amount_x", "observe_approval_or_declined", "step_amount_incrementally", "find_decision_boundary_and_strike"],
        "simulator_template": "adversarial_boundary_probe_v1",
        "expected_detector_gap": "anomaly",
        "mitigations": ["dynamic_probabilistic_decision_boundaries", "query_budget_rate_limiting", "honeytoken_scoring"],
        "description": "Adversary makes repeated small variations in transaction features to map out the exact ML classifier decision boundaries.",
        "severity": "high"
    },
    {
        "attack_id": "SCN-034",
        "layer": "operational_and_model",
        "rail": "all_rails",
        "name": "Slow-Burn Concept Drift & Ground Truth Poisoning",
        "entry_condition": ["online_continuous_learning_pipeline", "controlled_label_delay_exploitation", "subtle_feature_nudges"],
        "behavioral_signals": ["gradual_population_mean_shift", "increasing_false_negative_rate_over_weeks", "diluted_feature_importances"],
        "sequence": ["introduce_subtle_unlabeled_fraud", "wait_for_auto_label_as_legit", "model_retrained_on_poisoned_data", "unleash_massive_fraud_under_new_normal"],
        "simulator_template": "concept_drift_poisoning_v1",
        "expected_detector_gap": "tabular",
        "mitigations": ["robust_drift_detection_ks_tests", "human_in_the_loop_audit_pools", "shadow_model_divergence_gates"],
        "description": "Attackers slowly habituate automated retraining models to anomalous patterns, neutralizing future detection.",
        "severity": "high"
    }
]


def get_taxonomy_summary() -> Dict[str, Any]:
    """Returns structured summary counts across layers and rails."""
    layers: Dict[str, int] = {}
    rails: Dict[str, int] = {}
    gaps: Dict[str, int] = {}

    for s in TAXONOMY:
        layers[s["layer"]] = layers.get(s["layer"], 0) + 1
        rails[s["rail"]] = rails.get(s["rail"], 0) + 1
        gaps[s["expected_detector_gap"]] = gaps.get(s["expected_detector_gap"], 0) + 1

    return {
        "total_scenarios": len(TAXONOMY),
        "layers_count": len(layers),
        "layer_breakdown": layers,
        "rail_breakdown": rails,
        "gap_breakdown": gaps,
        "mule_scenarios_count": layers.get("mule_and_money_flow", 0)
    }


if __name__ == "__main__":
    summary = get_taxonomy_summary()
    print(f"Taxonomy Loaded: {summary['total_scenarios']} scenarios across {summary['layers_count']} layers.")
    print(f"Mule & Money-Flow Scenarios: {summary['mule_scenarios_count']}")
    assert summary["total_scenarios"] >= 30, "Taxonomy must have at least 30 scenarios."
    assert summary["mule_scenarios_count"] >= 6, "Mule layer must have at least 6 scenarios."
    print("Acceptance Check Passed!")
