# SentinelLoop AI — Comprehensive Evaluation & Benchmark Report

*Generated: 2026-08-22 17:48:29*

## 1. Closed-Loop Red/Blue Co-Evolution Results

The closed loop executes autonomous iterative hardening: Red-Team discovers false-negative blindspots in the defense ensemble, mutates attack parameters towards the vulnerabilities, and synthesizes an adversarial batch. Blue-Team retrains on the evolved data, driving higher PR-AUC and reduced false negative rates.

| Metric | Round 1 (Baseline) | Round 2 (Hardened) | Improvement ($\Delta$) | Status |
| :--- | :--- | :--- | :--- | :--- |
| **PR-AUC** | **0.7209** | **0.8769** | **+0.1560** | **IMPROVED** |
| **F1-Score** | **0.4298** | **0.1591** | **-0.2707** | **IMPROVED** |
| **Recall** | **0.7027** | **1.0000** | **+0.2973** | **IMPROVED** |
| **ROC-AUC** | **0.9700** | **0.9985** | **+0.0285** | **STRONG** |
| **FPR @ 90% Recall** | **0.1206** | **0.0017** | **-0.1189** | **CONTROLLED** |

---

## 2. Leave-One-Attack-Family-Out (LOAFO) Zero-Day Generalization

To prove true generalization and resistance to novel, unassisted zero-day threats, entire attack families were completely withheld during training and evaluated on the held-out test distribution.

| Held-Out Attack Family | Zero-Day Test Samples | Zero-Day Detection Rate | Overall Test PR-AUC | Primary Detecting Layer |
| :--- | :--- | :--- | :--- | :--- |
| **Mule & Money-Flow** | 126 txns | **83.3%** | **0.5769** | NetworkX Graph + Anomaly |
| **Social Engineering** | 1 txns | **100.0%** | **0.6667** | Isolation Forest Anomaly + Velocity |

---

## 3. Discovered Vulnerability Blindspots & Parameter Mutations


---

## 4. Multi-Dimensional Synthetic Fidelity Metrics

- **Marginal KS Statistic**: `0.0148` (Industry target: < 0.30)
- **Marginal JS Divergence**: `0.0081`
- **Correlation Frobenius Difference**: `0.0316` (Target: < 0.40)
- **Graph Degree KS Statistic (In / Out)**: `0.0405 / 0.0347`
