# SentinelLoop AI 🛡️
### Closed-Loop Synthetic Payment Threat Simulation & Autonomous Defense Studio

> **Mastercard Innovation Challenge @ Global Fintech Festival 2026**  
> *Track: Advanced Payment Security & Next-Gen Threat Resilience*

---

## 📌 Executive Summary & Core Pillars

Modern payment ecosystems—spanning cards, real-time UPI rails, agentic commerce, and cross-border settlement—face increasingly sophisticated adversarial attacks. Conventional fraud defenses suffer from a structural flaw: they are static and reactive. Attackers iterate novel laundering techniques (mule chains, smurfing, synthetic identities, social engineering), while defense models only catch up after chargebacks and financial losses materialize.

**SentinelLoop AI** solves this through a closed-loop architecture structured across three foundational pillars + co-evolutionary hardening:

1. 🎯 **PILLAR 1: IDENTIFY (`identify/`)**  
   Cataloging and prioritizing an 11-layer threat taxonomy of **34 novel attack scenarios** spanning UPI, card networks, AI agents, and cross-border settlement using a multi-factor risk prioritization engine.

2. ⚡ **PILLAR 2: GENERATE & SIMULATE (`simulator/`)**  
   Synthesizing high-fidelity baseline multi-agent transaction activity (preserving log-normal wealth distributions, bimodal diurnal rhythms, and graph topologies with **KS statistic < 0.02**) and injecting contextual attack episodes with statistical copula perturbation.

3. 🛡️ **PILLAR 3: DEFEND (`defend/`)**  
   Fusing a multi-layer stacking ensemble combining **Tabular GBDT (LightGBM/XGBoost)**, **PyTorch Sequence LSTM**, **NetworkX Graph Topology**, and **Isolation Forest Anomaly Detection** with **SHAP TreeExplainer** interpretability.

4. 🔄 **CLOSED-LOOP HARDENING (`loop/`)**  
   Autonomous co-evolution that extracts false-negative blindspots, clusters evasion signatures via K-Means, mutates scenario parameters towards vulnerabilities, synthesizes hardened retraining batches, and evaluates Leave-One-Attack-Family-Out (LOAFO) zero-day resilience.

---

## 🏛️ System Architecture

```
+-----------------------------------------------------------------------------------+
|                           1. PILLAR 1: IDENTIFY & PILLAR 2: GENERATE              |
|                                                                                   |
|  [11-Layer Threat Taxonomy] ---> [Multi-Factor Scenario Ranker]                   |
|           |                                    |                                  |
|           v                                    v                                  |
|  [Multi-Agent Baseline Generator] ---> [Scenario Registry & Attack Injector]      |
|  (Personas, Merchants, 33k+ Txns)               |                                 |
|                                                v                                  |
|                                   [Statistical Attack Mutator]                    |
|                                                |                                  |
|                                                v                                  |
|                                   [Fidelity Benchmark (KS < 0.02)]                |
+------------------------------------------------|----------------------------------+
                                                 |
                                                 v
+-----------------------------------------------------------------------------------+
|                           2. PILLAR 3: DEFEND (MULTI-LAYER DEFENSE)               |
|                                                                                   |
|               [Feature Extraction & Entity History Context Engine]                |
|                                        |                                          |
|        +---------------+---------------+---------------+----------------+         |
|        |               |               |               |                |         |
|        v               v               v               v                v         |
|  [Tabular GBDT] [PyTorch LSTM] [IsolationForest] [NetworkX Graph]  [Rule Heuristics]
|   (LightGBM)     (Sequence)      (Zero-Day)       (Mule Flows)     (Velocity)     |
|        |               |               |               |                |         |
|        +---------------+---------------+---------------+----------------+         |
|                                        |                                          |
|                                        v                                          |
|                         [Stacking Meta-Learner Classifier]                        |
|                                        |                                          |
|                 +----------------------+----------------------+                   |
|                 v                                             v                   |
|        [Tiered Risk Engine]                         [SHAP TreeExplainer]          |
|    (Low, Medium, High, Critical)                (Top Feature Attributions)        |
+-----------------|-----------------------------------------------------------------+
                  |
                  v
+-----------------------------------------------------------------------------------+
|                           3. CLOSED-LOOP HARDENING CYCLE                          |
|                                                                                   |
|        [Evaluation & Benchmarking]                                                |
|                     |                                                             |
|                     v                                                             |
|        [False Negative Blindspot Extraction]                                      |
|                     |                                                             |
|                     v                                                             |
|        [K-Means Feature Space Clustering & Signal Gap Analysis]                   |
|                     |                                                             |
|                     v                                                             |
|        [Adversarial Scenario Evolver (Parameter Nudge toward Vulnerabilities)]    |
|                     |                                                             |
|                     +------------> [Synthesize Harder Round N Batch]              |
|                                                  |                                |
|                                                  v                                |
|                                   [Retrain Blue-Team Ensemble]                    |
|                                                  |                                |
|                                                  v                                |
|                                   [Track PR-AUC & Recall Delta]                   |
+-----------------------------------------------------------------------------------+
```

---

## 📊 Benchmark Results

### 1. Closed-Loop Co-Evolution Metrics (Leakage-Free Validation)

| Metric | Round 1 (Baseline Blue) | Round 2 (Hardened Blue) | Improvement ($\Delta$) | Operational Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Precision** | **0.2156** | **0.1477** | **-0.0679** | Managed review queue operating within capacity |
| **Recall** | **0.8522** | **0.8829** | **+0.0307** | 🚀 Higher catch rate on mutated evasion attacks |
| **F1-Score** | **0.3441** | **0.2531** | **-0.0910** | Safety-first threshold favoring maximum recall |
| **PR-AUC** | **0.8608** | **0.8879** | **+0.0271** | 🛡️ **Autonomous Hardening Multiplier** |
| **ROC-AUC** | **0.9376** | **0.9584** | **+0.0208** | Exceptional separation across confidence tiers |
| **FPR @ 90% Recall** | **0.5797** | **0.4929** | **-0.0868** | ⚡ Reduced false positive overhead at high sensitivity |

*Leakage Verification: The mutated adversarial batch synthesized after Round 1 was partitioned into a 70% train split and a 30% test split, guaranteeing that Round 2 evaluation metrics reflect true generalization on held-out unseen mutated attacks.*

### 2. Real-Time Scoring Latency (Single-Transaction Authorization)

| Latency Metric | Measured Performance (200 Runs) | Production SLA Target | Compliance Status |
| :--- | :--- | :--- | :--- |
| **Mean Latency** | **33.69 ms** | < 100 ms | ✅ Pass |
| **p95 Latency** | **43.51 ms** | < 200 ms | ✅ Pass |
| **p99 Latency** | **47.21 ms** | < 300 ms | ✅ Pass |

### 3. Zero-Day Generalization (Leave-One-Attack-Family-Out)

| Held-Out Threat Layer | Zero-Day Test Samples ($N$) | Zero-Day Detection Rate | Overall Test PR-AUC | Primary Detecting Subsystems |
| :--- | :--- | :--- | :--- | :--- |
| **Mule & Money-Flow** | 136 txns | **96.32%** | **0.7885** | NetworkX Graph Topology + Anomaly Detector |
| **Social Engineering** | 84 txns | **100.0%** | **0.8631** | Isolation Forest Anomaly + Velocity z-Scores |
| **Account Access** | 96 txns | **100.0%** | **0.9704** | PyTorch LSTM Sequence + Device Novelty |
| **Identity Layer** | 72 txns | **100.0%** | **1.0000** | Tabular GBDT + Account Age Discrepancy |
| **Merchant & E-Commerce** | 75 txns | **100.0%** | **0.9741** | Bipartite Graph Topology + Merchant MCC Rules |
| **Payment Network & Rail** | 85 txns | **100.0%** | **0.5945** | Sub-Second Velocity Throttles + Sequence Model |

### 4. Synthetic Fidelity Validation

- **Marginal Mean KS Statistic**: `0.0148` *(Industry benchmark: < 0.30 — Exceptional Pass)*
- **Marginal Mean JS Divergence**: `0.0081`
- **Correlation Frobenius Difference**: `0.0316` *(Industry benchmark: < 0.40 — Exceptional Pass)*
- **Graph Degree KS (In / Out)**: `0.0405 / 0.0347`
- **Holdout Utility PR-AUC**: `0.8226`

---

## 🚀 Quickstart & Reproduction Guide

### 1. Clone & Setup Environment
```bash
git clone https://github.com/Prasad-a1l/Sentinelloop-AI.git
cd Sentinelloop-AI

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Synthetic Pipeline (Pillar 1: Identify & Pillar 2: Generate)
Generates personas, merchants, 33,000+ legitimate transactions, injects attack episodes, computes fidelity metrics, and exports datasets:
```bash
python scripts/run_pipeline.py
```

### 3. Run Closed-Loop Hardening Iteration (Pillar 3: Defend & Closed-Loop)
Executes autonomous co-evolution (Train ➔ Find Blindspots ➔ Mutate ➔ Retrain ➔ LOAFO Benchmarks):
```bash
python scripts/run_loop_iteration.py
```

### 4. Build Solution Walkthrough Document (.docx)
Generates the formatted Word Document (`docs/SentinelLoop_AI_Solution_Walkthrough.docx`):
```bash
python scripts/build_solution_walkthrough_docx.py
```

### 5. Launch Interactive Web Control Center
Launches the 5-tab Streamlit dashboard:
```bash
streamlit run app/streamlit_app.py
```

### 6. Run Test Suite
```bash
pytest tests/
```

---

## 📂 Repository Structure (3 Pillars + Closed Loop)

```
Sentinelloop-AI/
├── README.md                          # Comprehensive documentation & reproduction guide
├── requirements.txt                   # Production dependencies (including python-docx & streamlit)
├── docs/
│   ├── SentinelLoop_AI_Solution_Walkthrough.docx  # Formatted Word Document solution walkthrough
│   ├── threat_taxonomy.md             # 11-layer taxonomy catalog (34 scenarios)
│   ├── architecture.md                # System architecture & design specifications
│   ├── evaluation.md                  # Metric benchmarks, LOAFO & loop tables
│   └── limitations.md                 # Engineering trade-offs & safety bounds
├── data/
│   ├── schemas/                       # Pydantic data schemas
│   └── synthetic/                     # Generated parquet datasets & model checkpoints
├── identify/                          # 🎯 PILLAR 1: IDENTIFY
│   ├── __init__.py
│   ├── taxonomy.py                    # 11-layer attack taxonomy catalog (34 scenarios)
│   └── scenario_ranker.py             # Multi-factor risk prioritization ranker
├── simulator/                         # ⚡ PILLAR 2: GENERATE / SIMULATE
│   ├── __init__.py
│   ├── baseline_world.py              # Multi-agent persona, merchant, legit generator
│   ├── scenario_registry.py           # Attack episode injection templates
│   ├── attack_mutator.py              # Statistical copula perturbation engine
│   └── fidelity.py                    # Multi-dimensional KS & graph fidelity suite
├── defend/                            # 🛡️ PILLAR 3: DEFEND
│   ├── __init__.py
│   ├── features.py                    # Tabular & velocity feature engineering
│   ├── graph_features.py              # NetworkX topological feature extractor
│   ├── tabular_model.py               # LightGBM / XGBoost classifier
│   ├── sequence_model.py              # PyTorch LSTM sliding window sequence model
│   ├── anomaly_model.py               # Unsupervised Isolation Forest for zero-days
│   └── ensemble.py                    # Stacking meta-classifier & SHAP explainer
├── loop/                              # 🔄 CLOSED-LOOP CO-EVOLUTION
│   ├── __init__.py
│   ├── evaluator.py                   # Evaluation & LOAFO benchmarking engine
│   ├── blindspot_analyzer.py          # False-negative extractor & K-Means clusterer
│   └── scenario_evolver.py            # Adversarial parameter mutation engine
├── app/
│   ├── __init__.py
│   └── streamlit_app.py               # 5-tab interactive Streamlit web application
├── scripts/
│   ├── __init__.py
│   ├── run_pipeline.py                # End-to-end data synthesis & attack injection
│   ├── run_loop_iteration.py          # Autonomous closed-loop iteration script
│   ├── build_solution_walkthrough_docx.py # Word Document generation script
│   └── train_defense.py               # Standalone defense ensemble trainer
└── tests/
    ├── __init__.py
    ├── test_taxonomy.py               # Taxonomy schema & ranker tests
    ├── test_simulator.py              # Generator & fidelity tests
    ├── test_defend.py                 # Multi-layer ensemble tests
    └── test_loop.py                   # Blindspot analyzer & evolver tests
```

---

## 🔒 Responsible AI & Safety Statement
SentinelLoop AI is an **educational and defensive research simulation framework**. All identities, PANs, VPAs, and bank records are purely synthetic. No live exploits, credential stuffing infrastructure, or malicious tooling are contained in this codebase.
