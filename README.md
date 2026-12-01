# 🛡️ AegisTruth
### *Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol*

**Academic Subject:** Data Warehousing & Data Mining (DWDM) Capstone  
**Topic Alignment:** *A Comprehensive Analysis of Fake News Generative Techniques & Blockchain-Backed Verification*  
**Institution:** Aurora Higher Education and Research Academy (Deemed-to-be-University), Hyderabad — Dept. of CSE-DS (LG09)  
**Investigators:** Jeedimetla Charan (`241U1R3026`) & Rakesh Jakkula (`214U1R3020`)  
**Faculty Guide:** Prof. K. Ravikanth, Assistant Professor, Dept. of CSE  

---

## 🌟 Executive Summary
Generative AI (LLMs, GANs, Diffusion Models, and Deepfakes) has made synthesizing convincing fake news trivial, while traditional OLTP fact-checkers suffer from black-box verdicts and delayed response times.

**AegisTruth** unifies **Red-Team Generative Threat Simulation**, **Multi-Modal Agentic Forensics**, **Dimensional Data Warehousing (Star Schema + OLAP + Isolation Forest + K-Means + FP-Growth)**, and **Base Sepolia Cryptographic Media Provenance (`AegisTruthRegistry.sol`)** into one interactive full-stack protocol.

---

## 🏗️ 4-Layer Architecture
1. **Red-Team Generative Lab (`/api/generate`):** Demonstrates LLM Style-Mimicry, Sensational Clickbait Framing, Entity Tampering, and Out-of-Context Recaptioning (powered by optional xAI Grok / GroqCloud API with built-in deterministic fallback).
2. **Multi-Modal Forensics Swarm (`/api/forensics` + Canvas ELA):**
   - **Linguistic Forensics:** Shannon Entropy, Type-Token Ratio, Sentence Burstiness (CV), LLM structural fingerprint markers, and Explainable AI (XAI) phrase highlighting.
   - **Visual Forensics:** Real-time browser HTML5 Canvas **Error Level Analysis (ELA)** compression residual heatmaps (`15x` amplification) to expose spliced/edited pixels.
   - **Cross-Modal Consistency:** Detects out-of-context photos paired with unrelated text claims.
3. **Blockchain Media Provenance (`contracts/AegisTruthRegistry.sol`, `/api/provenance`):**
   - `keccak256` canonical content fingerprinting + **EIP-712 Typed Data** publisher signatures on **Base Sepolia (`Chain ID: 84532`)**.
   - Any 1-word or 1-pixel mutation immediately triggers a deterministic `HASH_MISMATCH_TAMPER_DETECTED` alert.
4. **DWDM OLAP & Data Mining Engine (`/api/warehouse`, `dwdm_engine/warehouse_mining.py`):**
   - **Star Schema:** `fact_news_audits` + `dim_time`, `dim_generative_technique`, `dim_modality`, and **SCD Type 2** `dim_publisher_scd2`.
   - **OLAP Operations:** Roll-up, Drill-down, Slice, Dice, Pivot.
   - **Data Mining:** Isolation Forest anomaly scoring (`contamination=0.05`), K-Means ($k=4$, Silhouette Score = `0.6898`), and FP-Growth association rules (Lift up to `4.15x`).

---

## 🚀 Running Locally & Testing
```bash
npm install
npm test
npm start
# Open http://localhost:3000

# Optional: Run Python DWDM & Scikit-Learn Pipeline
python dwdm_engine/warehouse_mining.py
```

---

## 📄 Academic Deliverables
- [AEGISTRUTH_DWDM_PROJECT_REPORT.docx](docs/AEGISTRUTH_DWDM_PROJECT_REPORT.docx)
- [AEGISTRUTH_DWDM_PROJECT_PRESENTATION.pptx](docs/AEGISTRUTH_DWDM_PROJECT_PRESENTATION.pptx)
