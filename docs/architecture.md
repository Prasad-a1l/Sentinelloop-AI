# SentinelLoop AI — Technical Architecture

## 1. System Philosophy: Closed-Loop Co-Evolution

Conventional fraud detection systems suffer from static vulnerability: as attackers mutate techniques, detection models degrade silently until post-incident chargebacks arrive. **SentinelLoop AI** resolves this via an autonomous **Red-Team / Blue-Team Closed-Loop** that continuously stress-tests, discovers blindspots, mutates evasive attack variants, and hardens multi-layer defense ensembles before exploits hit live production.

---

## 2. End-to-End Architectural Pipeline

```
+-----------------------------------------------------------------------------------+
|                           1. RED TEAM (IDENTIFY & SIMULATE)                       |
|                                                                                   |
|  [11-Layer Threat Taxonomy] ---> [Multi-Factor Scenario Ranker]                   |
|           |                                    |                                  |
|           v                                    v                                  |
|  [Multi-Agent Baseline Generator] ---> [Scenario Registry & Attack Injector]      |
|  (Personas, Merchants, 10k+ Txns)               |                                 |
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

## 3. Subsystem Breakdown

### 3.1 Red Team: Attack Identification & Multi-Agent Simulation
- **11-Layer Threat Taxonomy**: 34 structured attack scenarios mapping entry conditions, behavioral signals, attack sequences, and mitigation actions.
- **Multi-Factor Ranker**: Computes scenario prioritization using weighted composite scoring over novelty, detector uncertainty, plausibility, and severity.
- **Multi-Agent Baseline Generator**: Produces synthetic personas with log-normal wealth/income, bimodal diurnal timestamps (peaks at 11:30 and 19:30), Poisson inter-arrival processes, and merchant category affinities.
- **Scenario Registry**: Specialized episode generators for priority mule vectors (fan-in funnels, fan-out dispersals, synchronized burst cashouts, VPA rentals, multi-hop layering, low-friction onboarding abuse, ephemeral communities) and cross-layer attacks.
- **Fidelity Verifier**: Computes two-sample Kolmogorov-Smirnov (KS) tests, Jensen-Shannon divergence, Frobenius norm correlation differences, and graph degree distribution KS.

### 3.2 Blue Team: Multi-Layer Defense Ensemble
1. **Tabular GBDT Layer (LightGBM/XGBoost)**: Fast gradient boosted tree model capturing transaction amount z-scores, velocity counters, and temporal anomalies with class-imbalance reweighting.
2. **Sequence Layer (PyTorch LSTM)**: Recurrent neural network over entity sliding event windows to capture state transitions and high-frequency rapid succession bursts.
3. **Anomaly Layer (Isolation Forest)**: Unsupervised density estimator trained strictly on legitimate baseline traffic to catch novel zero-day attack families.
4. **Graph Topology Layer (NetworkX)**: Real-time graph feature extraction computing node in/out degree, fan-in/fan-out asymmetry ratios, PageRank centrality, clustering coefficients, and mule component flags.
5. **Stacking Meta-Learner (LogisticRegression)**: Calibrated meta-classifier fusing all four layer outputs into a unified risk probability.
6. **Explainability (SHAP TreeExplainer)**: Computes exact feature attributions for any flagged transaction.

### 3.3 Closed-Loop Co-Evolution Engine
- **Blindspot Analyzer**: Extracts false negatives (actual fraud where risk score < 0.50) and clusters them in feature space via K-Means to identify shared evasion characteristics.
- **Scenario Evolver**: Mutates generator parameters (tighter time windows, fragmented ticket sizes, higher sender dispersion) toward the discovered blindspots.
- **LOAFO Benchmarking**: Leave-One-Attack-Family-Out validation proving zero-day defense generalization on completely unassisted attack layers.
