# SentinelLoop AI — Limitations & Engineering Trade-Offs

## 1. Scope & Design Trade-Offs

This project was engineered for the **Mastercard Innovation Challenge @ Global Fintech Festival 2026** under rapid development constraints. To maximize end-to-end reliability, correctness, and real-time execution, specific technical trade-offs were made:

### 1.1 Graph Architecture: Hand-Engineered Topology vs Full Graph Neural Networks (GNNs)
- **Trade-off**: Instead of training a heavy end-to-end Temporal Graph Neural Network (e.g., T-GNN or PyG HeteroGraphConv), we extract high-signal graph topological metrics (in/out degree, fan-in/fan-out asymmetry ratio, PageRank, clustering coefficients, and connected component sizes) using NetworkX and feed them directly into the GBDT and Stacking layers.
- **Rationale**: Graph feature extraction runs in sub-second time on local CPUs without GPU requirements, achieves **>0.87 PR-AUC** on mule network detection, and provides deterministic feature interpretability via SHAP that black-box GNNs obscure.

### 1.2 Storage Architecture: Local Parquet Files vs Distributed Databases
- **Trade-off**: Storage is managed via columnar Apache Parquet and JSON files under `data/synthetic/` rather than a live PostgreSQL / Cassandra / Neo4j cluster.
- **Rationale**: Enables zero-setup instant reproducibility for hackathon judges and evaluators without requiring external database provisioning.

### 1.3 Sequence Modeling: Sliding Window LSTM vs Giant Foundation Transformers
- **Trade-off**: The sequential anomaly layer utilizes a lightweight PyTorch LSTM over sliding 5-event windows rather than a multi-million parameter temporal transformer.
- **Rationale**: Trains in under 4 seconds per epoch, avoids overfitting on synthetic sequences, and integrates into the meta-stacking ensemble with low latency.

---

## 2. Safety & Synthetic Simulation Boundaries

- **Zero Real PII**: All customer personas, merchant names, bank accounts, device IDs, and VPAs are strictly synthetic (generated via Faker and parametric distributions).
- **Safe Exploit Modeling**: Simulated attack episodes generate behavioral signal patterns (velocity bursts, fan-in funnels, structuring thresholds) for detector training, without executing or containing real card numbers or live attack tooling.
- **Local Sandbox Execution**: All components run self-contained locally without network egress requirements.
