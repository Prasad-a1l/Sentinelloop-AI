# SentinelLoop AI — Threat Taxonomy Documentation

## 1. Overview & Taxonomy Structure

The **SentinelLoop AI Threat Taxonomy** models modern payment fraud vectors across **11 comprehensive architectural layers**, covering cards, real-time payment rails (UPI, IMPS, RTGS), digital wallets, agentic commerce, and machine-learning infrastructure.

Total defined attack scenarios: **34**  
Priority Mule / Money-Flow scenarios: **7**

---

## 2. Attack Taxonomy Matrix

| Attack ID | Layer | Rail | Scenario Name | Primary Behavioral Signals | Expected Detector Gap | Severity |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SCN-001** | Identity | Cards & Accounts | Synthetic Identity Fabrication & Aging | Seasoning, isolated graph cluster, device footprint drift | Tabular | High |
| **SCN-002** | Identity | UPI & Banking | Forged KYC Document Injection | Image hash manipulation, IP geo mismatch, fast form fill | Tabular | High |
| **SCN-003** | Identity | Biometric Auth | Liveness-Injection & Deepfake Bypass | Virtual camera hook, frame jitter, lighting vector anomaly | Anomaly | Critical |
| **SCN-004** | Account Access | Mobile Banking | Account Takeover via Session Hijacking | Keystroke zero-dynamics, instant transfer nav, ASN drift | Sequence | Critical |
| **SCN-005** | Account Access | UPI & Web | Distributed Credential-Stuffing Velocity | High failure-to-success ratio, wide IP proxy dispersion | Tabular | Medium |
| **SCN-006** | Account Access | Mobile App | SIM Swap & Silent Device Migration | IMSI change signal, fresh device bind, instant transfer | Sequence | Critical |
| **SCN-007** | Auth / Step-Up | Card & UPI | Real-Time OTP-Relay / Vishing Gateway | Active call signal, sub-second OTP entry, concurrent IPs | Tabular | Critical |
| **SCN-008** | Auth / Step-Up | Card E-Commerce | Step-Up Challenge Bypass via Fallback Downgrade | 3DS intentional timeout, frictionless endpoint retry | Sequence | High |
| **SCN-009** | Auth / Step-Up | Open Banking API | OAuth Token Scope Poisoning | High API volume, unauthorized payment scope invocation | Anomaly | High |
| **SCN-010** | Social Eng. | UPI & RTGS | Digital Arrest / Police Impersonation | FD liquidations, urgent max-value transfer, hesitation | Tabular | Critical |
| **SCN-011** | Social Eng. | UPI & IMPS | Ponzi Investment Scam / High-Yield Narrative | Escalating deposit staircase, unknown VPA destinations | Graph | High |
| **SCN-012** | Social Eng. | Instant P2P | Family Emergency / Deepfake Voice Scam | Cloned voice panic, out-of-hours transfer to new contact | Anomaly | High |
| **SCN-013** | Transaction | Cross-Channel | Smurfing & Micro-Structuring | Amounts under reporting limit ($9,950 / Rs 49,900) | Tabular | High |
| **SCN-014** | Transaction | UPI & Cards | Polymorphic Transaction Shape-Shifting | Rapid rail hopping, varying MCC codes, randomized delays | Sequence | Medium |
| **SCN-015** | Transaction | Instant Rails | Rapid Micro-Burst High-Frequency Drain | 50 txns/minute, zero human delay, incrementing amounts | Tabular | High |
| **SCN-016** | Merchant | Card & POS | Fake Merchant Shell Onboarding & Bust-Out | 100% stolen card mix, T+0 settlement rush, zero footfall | Graph | Critical |
| **SCN-017** | Merchant | Payment Gateway | Collusive Merchant-Customer Ring Laundering | Dense bipartite graph component, inflated invoice value | Graph | High |
| **SCN-018** | Merchant | Card Not Present | Triangular E-Commerce Interception Fraud | Shipping vs billing address mismatch, new high-ticket buyer | Tabular | Medium |
| **SCN-019** | Rail / Network | Cards Rail | Card Testing & BIN Sequencing Brute-Force | High volume $1 donations, sequential PANs, CVV retries | Sequence | High |
| **SCN-020** | Rail / Network | UPI Rail | Deceptive UPI Collect-Request Hijack | Collect request with 'Refund' memo, deceptive VPA | Tabular | High |
| **SCN-021** | Rail / Network | Recurring Mandate| Silent Autopay / e-Mandate Hijack | Max mandate registration, dormant then periodic drain | Anomaly | Medium |
| **SCN-022** | Mule / Flow | UPI & IMPS | **Fan-In Mule Funneling & Aggregation** | High fan-in ratio, rapid outbound sweep, shared device | Graph | Critical |
| **SCN-023** | Mule / Flow | Instant Transfers| **Fan-Out Mule Dispersal & Layering** | High fan-out ratio, parallel batch splits, balance zeroing | Graph | Critical |
| **SCN-024** | Mule / Flow | ATM & POS | **Synchronized Burst ATM/POS Cash-Out** | Simultaneous multi-city ATM pulls, limit exhaustion | Graph | Critical |
| **SCN-025** | Mule / Flow | UPI P2P | **VPA-Rental Networks & Syndicate Pooling** | Shared proxy IP cluster, high counterparty turnover | Graph | Critical |
| **SCN-026** | Mule / Flow | Inter-Bank | **Layered Multi-Hop Cascading Transfers** | Chain length >= 4, holding time < 60s per hop | Graph | Critical |
| **SCN-027** | Mule / Flow | Wallets | **Payments-Bank Low-Friction Onboarding Abuse**| Disposable mini-KYC wallet, instant gift voucher buy | Tabular | High |
| **SCN-028** | Mule / Flow | UPI & NEFT | **Short-Lived High-Velocity Community Formation** | Transient dense subgraph, internal washing, rapid vanish | Graph | Critical |
| **SCN-029** | Cross-Border | SWIFT & Remit | High-Risk Corridor Hopping & Bridge Laundering| Rapid forex turnover, sanctioned corridor proximity | Tabular | High |
| **SCN-030** | Cross-Border | Crypto-Fiat | P2P Crypto-Fiat Arbitrage Funnel | Instant USDT release, unverified buyer UPI deposit | Graph | Critical |
| **SCN-031** | Agentic | AI Wallets | Autonomous Agent Unauthorized Scope Expansion | Indirect prompt injection, out-of-bounds purchases | Anomaly | High |
| **SCN-032** | Agentic | Multi-Agent Mkts | Multi-Agent Collusive Market Manipulation | Coordinated bot bidding, zero latency variance | Sequence | Medium |
| **SCN-033** | Operational | All Rails | Adversarial Feature Boundary Probing | Monotonic amount stepping, sub-threshold probe stream | Anomaly | High |
| **SCN-034** | Operational | All Rails | Slow-Burn Concept Drift & Ground Truth Poisoning| Gradual distribution drift, silent false negative rise | Tabular | High |

---

## 3. Layer Detail & Mitigation Mapping

### 1. Identity Layer
- **Signals**: Image metadata tampering, OCR discrepancies, synthetic credit file seasoning.
- **Defense Focus**: Document forensics, national ID verification APIs, biometric liveness challenges.

### 2. Account-Access Layer
- **Signals**: Device fingerprint mismatch, ASN change, keystroke dynamics divergence, SIM swap events.
- **Defense Focus**: Continuous authentication, IMSI telco checks, 24h cooldown periods on critical actions.

### 3. Authentication & Authorization Layer
- **Signals**: Concurrency from disparate geolocations, sub-second OTP entry, 3DS downgrade retries.
- **Defense Focus**: FIDO2 passkeys, in-app approval prompts, mandatory step-up policy enforcement.

### 4. Customer Social-Engineering Layer
- **Signals**: Broken fixed deposits, rapid lump-sum transfers, active voice call state during transfer.
- **Defense Focus**: Out-of-pattern speed bumps, interactive warning prompts, high-risk VPA reputation checks.

### 5. Transaction Layer
- **Signals**: Just-under-threshold amount clustering, rapid multi-rail hopping, programmatic burst frequency.
- **Defense Focus**: Multi-channel rolling window limits, entropy-based structuring alerts, sub-second rate limits.

### 6. Merchant / E-Commerce Layer
- **Signals**: High stolen card ratios, rapid settlement demands, closed-loop customer-merchant rings.
- **Defense Focus**: Merchant KYB inspections, rolling escrow reserves, bipartite graph clustering.

### 7. Payment-Network / Rail Layer
- **Signals**: Sequential PAN enumeration, deceptive collect requests, hidden recurring e-mandates.
- **Defense Focus**: Network-level BIN rate-limiting, explicit UI distinction between Pay and Receive, pre-debit notifications.

### 8. Mule and Money-Flow Layer (Priority)
- **Signals**: Fan-in/fan-out ratios, multi-hop chains with <60s holding time, synchronized cashouts, transient dense subgraphs.
- **Defense Focus**: Graph topology scoring (degree, PageRank, ego-network density), cross-institution clawbacks, cluster freezing.

### 9. Cross-Border / Laundering Layer
- **Signals**: Rapid forex conversions, high-risk jurisdictional hopping, P2P crypto desk cash-ins.
- **Defense Focus**: International corridor risk scoring, crypto exchange VPA blacklisting, AML transaction monitoring.

### 10. AI-Agent / Agentic-Commerce Layer
- **Signals**: Agent purchasing divergence from user intent, prompt-injection signatures, botnet order coordination.
- **Defense Focus**: Hard budget constraints, semantic policy enforcement filters, human-in-the-loop escalation.

### 11. Operational / Model Layer
- **Signals**: Systematic monotonic feature probing, gradual population drift, model confidence degradation.
- **Defense Focus**: Dynamic decision boundary jitter, Kolmogorov-Smirnov drift tripwires, shadow model validation.
