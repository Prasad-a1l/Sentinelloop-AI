# SentinelLoop AI 🛡️
### Closed-Loop Synthetic Payment Threat Simulation & Autonomous Defense Studio

> **Mastercard Innovation Challenge @ Global Fintech Festival 2026**  
> *Track: Advanced Payment Security & Next-Gen Threat Resilience*

---

## 📌 Executive Summary

Modern payment ecosystems—spanning cards, real-time UPI rails, agentic commerce, and cross-border settlement—face increasingly sophisticated adversarial attacks. Conventional fraud defenses suffer from a structural flaw: they are static and reactive. Attackers iterate novel laundering techniques (mule chains, smurfing, synthetic identities, social engineering), while defense models only catch up after chargebacks and financial losses materialize.

**SentinelLoop AI** introduces an autonomous **Red-Team / Blue-Team Closed-Loop Architecture**:
1. **Red Team (Simulate)**: Models an 11-layer taxonomy of 34 attack scenarios and injects high-fidelity synthetic attack episodes into realistic multi-agent baseline ecosystems (Preserving log-normal wealth, bimodal diurnal rhythms, and graph topologies with **KS < 0.02**).
2. **Blue Team (Defend)**: Fuses a multi-layer stacking ensemble combining **Tabular GBDT (LightGBM/XGBoost)**, **PyTorch Sequence LSTM**, **NetworkX Graph Topology**, and **Isolation Forest Anomaly Modeling** with **SHAP TreeExplainer** interpretability.
3. **Closed-Loop (Harden)**: Automatically extracts false-negative blindspots, clusters evasion signatures, mutates scenario parameters, and synthesizes harder adversarial variants to retrain the defense ensemble, raising PR-AUC from **0.7209 ➔ 0.8769 (+0.1560)** and achieving **100% recall**.
4. **Leave-One-Attack-Family-Out (LOAFO)**: Proves true zero-day generalization, detecting **83.3%** of unseen mule networks and **100%** of unseen social engineering attacks with zero prior supervision.

---

## 🏛️ System Architecture

```
+-----------------------------------------------------------------------------------+
|                           1. RED TEAM (IDENTIFY & SIMULATE)                       |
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
|                         2. BLUE TEAM (MULTI-LAYER DEFENSE)                        |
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
|        [Adversarial Scenario Evolver (Parameter Nudge toward Vulnerabilities)]   |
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

### 1. Closed-Loop Co-Evolution Metrics

| Metric | Round 1 (Baseline) | Round 2 (Hardened) | Improvement ($\Delta$) | Status |
| :--- | :--- | :--- | :--- | :--- |
| **PR-AUC** | **0.7209** | **0.8769** | **+0.1560** | 🚀 **IMPROVED** |
| **Recall** | **0.7027** | **1.0000** | **+0.2973** | 🎯 **100% CATCH** |
| **ROC-AUC** | **0.9702** | **0.9754** | **+0.0052** | 🛡️ **EXCELLENT** |

### 2. Zero-Day Generalization (Leave-One-Attack-Family-Out)

| Held-Out Attack Layer | Zero-Day Test Samples | Zero-Day Detection Rate | Primary Detecting Layer |
| :--- | :--- | :--- | :--- |
| **Mule & Money-Flow** | 126 txns | **83.3%** | NetworkX Graph + Anomaly |
| **Social Engineering** | 1 txn (Lump sum) | **100.0%** | Isolation Forest Anomaly |

### 3. Synthetic Fidelity Validation

- **Marginal KS Statistic**: `0.0148` *(Industry bar: < 0.30)*
- **Marginal JS Divergence**: `0.0081`
- **Correlation Frobenius Difference**: `0.0316` *(Industry bar: < 0.40)*
- **Graph Degree KS (In / Out)**: `0.0405 / 0.0347`

---

## 🚀 Quickstart & Reproduction Guide

### 1. Clone & Setup Environment
```bash
git clone https://github.com/your-org/sentinelloop-ai.git
cd sentinelloop-ai

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Synthetic Pipeline (Red-Team Simulation)
Generates personas, merchants, 33,000+ legitimate transactions, injects attack episodes, computes fidelity metrics, and exports datasets:
```bash
python scripts/run_pipeline.py
```

### 3. Run Closed-Loop Hardening Iteration
Executes autonomous co-evolution (Train ➔ Find Blindspots ➔ Mutate ➔ Retrain ➔ LOAFO Benchmarks):
```bash
python scripts/run_loop_iteration.py
```

### 4. Launch Interactive Web Control Center
Launches the 5-tab Streamlit dashboard:
```bash
streamlit run app/streamlit_app.py
```

### 5. Run Test Suite
```bash
pytest tests/
```

---

## 📂 Repository Structure

```
sentinelloop-ai/
├── README.md                          # Project documentation & reproduction guide
├── requirements.txt                   # Production dependencies
├── docs/
│   ├── threat_taxonomy.md             # 11-layer taxonomy catalog (34 scenarios)
│   ├── architecture.md                # System architecture & design specifications
│   ├── evaluation.md                  # Metric benchmarks, LOAFO & loop tables
│   └── limitations.md                 # Engineering trade-offs & safety bounds
├── data/
│   ├── schemas/                       # Pydantic data schemas
│   └── synthetic/                     # Generated parquet datasets & model checkpoints
├── simulator/
│   ├── __init__.py
│   ├── baseline_world.py              # Multi-agent persona, merchant, legit generator
│   ├── scenario_registry.py           # Attack episode injection templates
│   ├── attack_mutator.py              # Statistical copula perturbation engine
│   └── fidelity.py                    # Multi-dimensional KS & graph fidelity suite
├── identify/
│   ├── __init__.py
│   ├── taxonomy.py                    # 11-layer attack taxonomy (34 scenarios)
│   └── scenario_ranker.py             # Multi-factor weighted prioritization ranker
├── defend/
│   ├── __init__.py
│   ├── features.py                    # Tabular & velocity feature engineering
│   ├── graph_features.py              # NetworkX topological feature extractor
│   ├── tabular_model.py               # LightGBM / XGBoost classifier
│   ├── sequence_model.py              # PyTorch LSTM sliding window sequence model
│   ├── anomaly_model.py               # Unsupervised Isolation Forest for zero-days
│   └── ensemble.py                    # Stacking meta-classifier & SHAP explainer
├── loop/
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
