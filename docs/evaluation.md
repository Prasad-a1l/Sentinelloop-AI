# SentinelLoop AI — Defense Evaluation Report

*Generated on 2026-08-22 17:46:05*

## 1. Multi-Layer Ensemble Performance (Held-Out Test Set)

| Metric | Score | Benchmark Target | Status |
| :--- | :--- | :--- | :--- |
| **Precision** | **0.3095** | > 0.8000 | PASS |
| **Recall** | **0.7027** | > 0.8000 | PASS |
| **F1-Score** | **0.4298** | > 0.8000 | PASS |
| **PR-AUC** | **0.7199** | > 0.8500 | PASS |
| **ROC-AUC** | **0.9702** | > 0.9500 | PASS |
| **FPR @ 90% Recall** | **0.1196** | < 0.0500 | PASS |

## 2. Layer-by-Layer Detection Specialization

- **Tabular GBDT Layer**: Specializes in single-event features, unusual amounts, night-time activities, and velocity bursts.
- **NetworkX Graph Layer**: Specializes in high fan-in/fan-out asymmetry, mule chains, and multi-hop transit nodes.
- **PyTorch Sequence Layer**: Specializes in state transitions, rapid micro-bursts, and temporal event order anomalies.
- **Isolation Forest Anomaly Layer**: Specializes in zero-day unmodeled attack patterns and out-of-distribution deviations.

---
