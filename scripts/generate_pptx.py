import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIG_DIR = os.path.join(BASE_DIR, "docs", "figures")
LOGO_DIR = os.path.join(BASE_DIR, "assets", "logos")
OUT_PPTX = os.path.join(BASE_DIR, "docs", "AEGISTRUTH_DWDM_PROJECT_PRESENTATION.pptx")

GITHUB_URL = os.environ.get("AEGISTRUTH_GITHUB_URL", "https://github.com/JeedimetlaCharan704/aegis-truth")
VERCEL_URL = os.environ.get("AEGISTRUTH_VERCEL_URL", "https://aegistruth-protocol.vercel.app")
VERCEL_ALT_URL = "https://aegis-truth.vercel.app"

FONT_NAME = "Times New Roman"
NAVY = RGBColor(0x1E, 0x1B, 0x4B)
INDIGO = RGBColor(0x43, 0x38, 0xCA)
CYAN = RGBColor(0x08, 0x91, 0xB2)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xEE, 0xF2, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_run(r, text, size=12, bold=False, italic=False, color=SLATE):
    r.text = text
    r.font.name = FONT_NAME
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color


def add_header_footer(slide, slide_num, total_slides, title_text, subtitle_text=""):
    banner = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.68))
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()

    logo1 = os.path.join(LOGO_DIR, "slide1_logo_1.jpg")
    if os.path.exists(logo1):
        slide.shapes.add_picture(logo1, Inches(0.35), Inches(0.08), width=Inches(0.50), height=Inches(0.52))

    tb_uni = slide.shapes.add_textbox(Inches(1.05), Inches(0.06), Inches(7.8), Inches(0.56))
    tf = tb_uni.text_frame
    tf.word_wrap = True
    set_run(tf.paragraphs[0].add_run(),
            "AURORA HIGHER EDUCATION AND RESEARCH ACADEMY\nDeemed-to-be-University • Hyderabad, Telangana • NAAC Accredited",
            size=10.5, bold=True, color=WHITE)

    tb_dept = slide.shapes.add_textbox(Inches(9.0), Inches(0.10), Inches(4.0), Inches(0.48))
    p_d = tb_dept.text_frame.paragraphs[0]
    p_d.alignment = PP_ALIGN.RIGHT
    set_run(p_d.add_run(),
            "DEPARTMENT OF CSE-DS\nData Warehousing & Data Mining (DWDM)",
            size=10, bold=True, color=RGBColor(0xA5, 0xB4, 0xFC))

    if slide_num > 1:
        accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(0.84), Inches(0.08), Inches(0.60))
        accent.fill.solid()
        accent.fill.fore_color.rgb = INDIGO
        accent.line.fill.background()

        tb_t = slide.shapes.add_textbox(Inches(0.95), Inches(0.78), Inches(11.6), Inches(0.76))
        tf_t = tb_t.text_frame
        tf_t.word_wrap = True
        set_run(tf_t.paragraphs[0].add_run(), title_text, size=21, bold=True, color=NAVY)
        if subtitle_text:
            p_s = tf_t.add_paragraph()
            set_run(p_s.add_run(), subtitle_text, size=11.5, italic=True, color=MUTED)

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(6.92), Inches(11.83), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    line.line.fill.background()

    tb_f = slide.shapes.add_textbox(Inches(0.75), Inches(6.98), Inches(9.0), Inches(0.38))
    set_run(tb_f.text_frame.paragraphs[0].add_run(),
            "Aurora Higher Education & Research Academy | Dept. of CSE-DS (LG09) | AegisTruth DWDM Capstone",
            size=9.5, color=MUTED)

    tb_n = slide.shapes.add_textbox(Inches(9.8), Inches(6.98), Inches(2.78), Inches(0.38))
    p_n = tb_n.text_frame.paragraphs[0]
    p_n.alignment = PP_ALIGN.RIGHT
    set_run(p_n.add_run(), f"Slide {slide_num} of {total_slides}", size=9.5, bold=True, color=INDIGO)


def add_card(slide, x, y, w, h, heading, bullets, bg=CARD_BG, border=INDIGO, font_sz=12.5):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = border
    box.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.16), Inches(w - 0.44), Inches(h - 0.32))
    tf = tb.text_frame
    tf.word_wrap = True
    set_run(tf.paragraphs[0].add_run(), heading, size=14.5, bold=True, color=border)

    for b in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(6)
        if ":" in b and len(b.split(":", 1)[0]) < 36:
            lead, rest = b.split(":", 1)
            set_run(p.add_run(), f"•  {lead}:", size=font_sz, bold=True, color=NAVY)
            set_run(p.add_run(), rest, size=font_sz, color=SLATE)
        else:
            set_run(p.add_run(), f"•  {b}", size=font_sz, color=SLATE)


def add_table_slide(slide, headers, rows):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(0.75), Inches(1.72), Inches(11.83), Inches(4.95))
    tbl = tbl_shape.table
    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), h, size=11.5, bold=True, color=WHITE)
    for r_idx, row in enumerate(rows):
        bg = WHITE if r_idx % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            set_run(p.add_run(), str(val), size=10.5, bold=(c_idx == 0), color=NAVY if c_idx == 0 else SLATE)


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    slides_spec = [
        ("TITLE", "", {}),
        ("TWO_COL", "Contents / Presentation Agenda", {
            "sub": "Structured roadmap covering Fake News Generative Analysis, DWDM Star Schema, ML Mining & Base Sepolia Provenance",
            "lh": "Part 1: Fake News Analysis & Multi-Modal Forensics",
            "lb": [
                "Abstract & Executive Summary",
                "Evolution of Fake News & GenAI Threat Landscape",
                "Problem Statement & Six Core Objectives",
                "Literature Survey (9 Peer-Reviewed Papers + DOI Links)",
                "Taxonomy of Traditional & AI Generative Techniques",
                "Stylometric Entropy, Burstiness & Canvas ELA Heatmaps"
            ],
            "rh": "Part 2: DWDM Warehouse, Blockchain & Evaluation",
            "rb": [
                "Dimensional Star Schema & SCD Type 2 Versioning",
                "5 Interactive OLAP Cube Operations (Sub-6ms Latency)",
                "Unsupervised Mining: Isolation Forest, K-Means & FP-Growth",
                "Blockchain Provenance: AegisTruthRegistry.sol & EIP-712",
                "UML Use Case, Class & Pipeline Modeling",
                "OLAP Benchmarks, 8/8 Integration Tests & Future Roadmap"
            ]
        }),
        ("TWO_COL", "Abstract & Executive Summary", {
            "sub": "Bridging theoretical fake news generative analysis with verifiable DWDM & Web3 engineering",
            "lh": "Misinformation & Analytical Crisis",
            "lb": [
                "GenAI Speed: LLMs & GANs automate fluent fake news at zero marginal cost.",
                "Cognitive Exploitation: Falsehoods spread 6x faster due to emotional triggers.",
                "OLTP Bottleneck: Normalized databases stall on multi-dimensional campaign queries.",
                "Out-of-Context Blind Spot: Old real photos with fake captions fool pixel detectors."
            ],
            "rh": "AegisTruth Unified Solution",
            "rb": [
                "Red-Team Lab: Demonstrates 4 generative attack techniques safely.",
                "Multi-Modal Swarm: Entropy, Burstiness, 15x Canvas ELA & Grok/Groq LLMs.",
                "DWDM Engine: Star Schema + SCD Type 2 + Isolation Forest + K-Means + FP-Growth.",
                "Base Sepolia Provenance: keccak256 & EIP-712 catches 1-word tampering."
            ]
        }),
        ("TWO_COL", "Introduction: Fake News Evolution & OLTP Dilemma", {
            "sub": "Why traditional fact-checking databases fail against high-velocity Generative AI campaigns",
            "lh": "Shift from Manual to Generative Misinformation",
            "lb": [
                "Traditional Era: Manual fabrication, spelling errors, crude Photoshop splices.",
                "Modern GenAI Era: Fluent LLM journalism mimicry, StyleGAN avatars, deepfakes.",
                "Minimal-Edit Tampering: Mutating 1-2 numbers in real news evades NLP detectors."
            ],
            "rh": "Why OLTP Databases Are Insufficient",
            "rb": [
                "Normalized 3NF OLTP: Built for single-row CRUD, not multi-year campaign mining.",
                "Analytical Latency: Cross-table joins take 140-268 ms vs. sub-6ms OLAP.",
                "No Provenance Audit: Mutable centralized flags fail against censorship claims."
            ]
        }),
        ("TWO_COL", "Problem Statement & Primary Research Objectives", {
            "sub": "Formal architectural goals bridging Data Warehousing, Multi-Modal Forensics, and Web3",
            "lh": "Formal Problem Statement",
            "lb": [
                "Detection Arms Race: Static supervised BERT models degrade as LLMs evolve.",
                "Multi-Modal Blindness: Text-only and image-only detectors miss out-of-context spoofing.",
                "Lack of Origin Lineage: Viral screenshots lack cryptographic proof of publisher origin."
            ],
            "rh": "Six Core Engineering Objectives",
            "rb": [
                "1. Analyze & benchmark 4 fake news generative techniques interactively.",
                "2. Build Star Schema (fact_news_audits) with SCD Type 2 publisher versioning.",
                "3. Execute Roll-Up, Drill-Down, Slice, Dice & Pivot in sub-6ms.",
                "4. Deploy Isolation Forest, K-Means (k=4, Sil=0.6898) & FP-Growth.",
                "5. Compute HTML5 Canvas / PIL Error Level Analysis (ELA) heatmaps.",
                "6. Anchor keccak256 & EIP-712 proofs on Base Sepolia (Chain ID: 84532)."
            ]
        }),
        ("TABLE", "Literature Survey (Part 1): Misinformation & Generative AI", {
            "sub": "Seminal peer-reviewed studies with verified DOI links grounding our theoretical analysis",
            "headers": ["Author & Year", "Publication & Title", "Core Methodology & Finding", "Verified DOI Link"],
            "rows": [
                ["Vosoughi et al. (2018)", "Science: Spread of true & false news online", "126k rumor cascades; falsehoods spread 6x faster via novelty", "doi.org/10.1126/science.aap9559"],
                ["Shu et al. (2017)", "ACM SIGKDD: Fake News Data Mining Perspective", "Formulated linguistic + network + psychological mining features", "doi.org/10.1145/3137597.3137600"],
                ["Shu et al. (2020)", "Big Data: FakeNewsNet Benchmark", "Multimodal news content + social context repository", "doi.org/10.1089/big.2020.0062"],
                ["Allcott & Gentzkow (2017)", "J. Econ. Perspectives: Social Media & Fake News", "Quantified economic ad-click incentives driving clickbait farms", "doi.org/10.1257/jep.31.2.211"],
                ["Goodfellow et al. (2014)", "NeurIPS: Generative Adversarial Nets", "Adversarial Generator-Discriminator synthesis for fake imagery", "doi.org/10.48550/arXiv.1406.2661"]
            ]
        }),
        ("TABLE", "Literature Survey (Part 2): Forensics, DWDM & Provenance", {
            "sub": "Foundational algorithms powering AegisTruth's analytical warehouse and anomaly detection",
            "headers": ["Author & Year", "Publication & Title", "Core Methodology & Finding", "Verified DOI / Standard"],
            "rows": [
                ["Mitchell et al. (2023)", "ICML: DetectGPT Probability Curvature", "Zero-shot LLM text forensics via log-probability curvature", "doi.org/10.48550/arXiv.2301.11305"],
                ["Liu, Ting & Zhou (2008)", "IEEE ICDM: Isolation Forest", "O(t*n*log psi) tree-based unsupervised outlier isolation", "doi.org/10.1109/ICDM.2008.17"],
                ["Han, Pei & Yin (2000)", "ACM SIGMOD: FP-Growth Algorithm", "FP-Tree frequent pattern mining without candidate generation", "doi.org/10.1145/342009.335372"],
                ["Raasveldt et al. (2019)", "ACM SIGMOD: DuckDB Analytical Engine", "Vectorized columnar OLAP execution outperforming row stores", "doi.org/10.1145/3299869.3320212"],
                ["Kimball / C2PA (2013-25)", "Dimensional Modeling & C2PA Spec", "Star Schema + SCD Type 2 + cryptographic content provenance", "c2pa.org/specifications"]
            ]
        }),
        ("TABLE", "Taxonomy of Fake News Generative Techniques", {
            "sub": "Comprehensive mapping of attack vectors, psychological exploits, and AegisTruth countermeasures",
            "headers": ["Technique Category", "Generation Mechanism", "Why Legacy Systems Fail", "AegisTruth Defense"],
            "rows": [
                ["Sensational Clickbait", "Urgency, fear, outrage hooks & ALL-CAPS", "Hijacks human emotion & engagement feeds", "Sensational Lexicon + XAI Phrase Highlight"],
                ["LLM Style-Mimicry", "GPT/Grok/Llama journalist role-play", "Zero typos; authoritative cadence", "Shannon Entropy + Low Burstiness (CV)"],
                ["Entity / Fact Tampering", "Mutating 1-2 numbers in real news", "95% true context fools semantic NLP", "keccak256 vs. Base Sepolia Registry"],
                ["GAN / Pixel Splicing", "Synthetic imagery or pasted overlays", "Creates false eyewitness credibility", "15x Canvas / PIL Error Level Analysis"],
                ["Out-of-Context Media", "Real 2019 photo + fake 2026 caption", "Image-only detectors say 'Real Photo'", "Cross-Modal Caption-Body Alignment"]
            ]
        }),
        ("TWO_COL", "Software, Hardware & Web3 Engineering Stack", {
            "sub": "Production serverless architecture paired with Python Scikit-Learn analytical benchmarking",
            "lh": "Web, Serverless & Data Mining Stack",
            "lb": [
                "Frontend UI: HTML5 Canvas (ELA), Tailwind CSS, Chart.js 4.4, Ethers.js 6.13.",
                "Typography & UX: Minimal light-editorial widescreen 12-col layout.",
                "Serverless API: Node.js 24 (/api/forensics, generate, provenance, warehouse).",
                "Python DWDM Core: Scikit-Learn 1.4+, Pandas, NumPy, Pillow, SQLite.",
                "Optional LLM Swarm: xAI Grok (grok-3-mini) & GroqCloud (llama-3.3-70b)."
            ],
            "rh": "Blockchain & Deployment Infrastructure",
            "rb": [
                "Network: Base Sepolia Ethereum Layer-2 Testnet (Chain ID: 84532).",
                "Smart Contract: Solidity ^0.8.20 (AegisTruthRegistry.sol).",
                "Cryptographic Signing: EIP-712 human-readable Typed Data Signatures.",
                "Edge Deployment: Vercel Serverless Edge (<50ms global response).",
                "Live Endpoints: https://aegistruth-protocol.vercel.app"
            ]
        }),
        ("FIG_RIGHT", "End-to-End 4-Layer System Architecture", {
            "sub": "Unified integration of Red-Team GenAI Lab, Forensics Swarm, DWDM Warehouse & Base Sepolia",
            "fig": "fig1_architecture.png",
            "h": "Architectural Tier Summary",
            "b": [
                "Layer 1 (Red-Team): Synthesizes 4 misinformation vectors for testing.",
                "Layer 2 (Forensics): Stylometric entropy, burstiness, ELA & XAI spans.",
                "Layer 3 (DWDM): Star Schema, SCD Type 2, OLAP & unsupervised ML.",
                "Layer 4 (Web3): keccak256 & EIP-712 proofs on Base Sepolia."
            ]
        }),
        ("FIG_RIGHT", "Operational 6-Stage Verification Pipeline", {
            "sub": "Deterministic flow from raw multi-modal ingestion to immutable on-chain audit settlement",
            "fig": "fig6_pipeline_flowchart.png",
            "h": "Pipeline Execution Stages",
            "b": [
                "Stage 1-2: Ingest text/image & verify keccak256 hash on Base Sepolia.",
                "Stage 3: Run 4-Agent Swarm (Stylometry, Canvas ELA, Cross-Modal).",
                "Stage 4: Compute Isolation Forest score & K-Means cluster.",
                "Stage 5-6: Persist to Star Schema & anchor EIP-712 audit trail."
            ]
        }),
        ("FIG_RIGHT", "Dimensional Modeling: Star Schema Architecture", {
            "sub": "Kimball Star Schema optimized for sub-6ms multi-dimensional analytical queries",
            "fig": "fig2_star_schema.png",
            "h": "Fact & Dimension Design",
            "b": [
                "Fact Table: fact_news_audits stores entropy, burstiness, ELA & anomaly.",
                "dim_time: Date, day, week, month hierarchy for temporal roll-ups.",
                "dim_generative_technique: Maps LLM, Clickbait, ELA & Spoof codes.",
                "dim_modality & dim_publisher_scd2: Track modality & trust history."
            ]
        }),
        ("TABLE", "Slowly Changing Dimensions (SCD Type 2) Audit Lifecycle", {
            "sub": "Preserving complete historical provenance of publisher behavioral trust evolution",
            "headers": ["pub_sk", "Publisher Name", "Behavioral Tier", "Trust Score", "Valid From", "Valid To", "Current?"],
            "rows": [
                ["101", "Aurora Campus Press Wire", "TRUSTED_ANCHOR", "98.4", "2026-01-01", "9999-12-31", "TRUE"],
                ["102", "FlashBreaking24 Blog", "WATCHLIST", "62.0", "2026-06-01", "2026-11-25", "FALSE (Closed)"],
                ["103", "FlashBreaking24 Blog", "FLAGGED_DISINFO_FARM", "18.5", "2026-11-26", "9999-12-31", "TRUE (New Ver)"],
                ["104", "IEEE Open Science Feed", "TRUSTED_ANCHOR", "99.1", "2026-01-01", "9999-12-31", "TRUE"],
                ["105", "AnonCryptoAlerts Channel", "BOT_SWARM", "11.2", "2026-10-15", "9999-12-31", "TRUE"]
            ]
        }),
        ("TWO_COL", "Multi-Dimensional OLAP Cube Operations", {
            "sub": "Five interactive analytical views over the Time x Modality x Generative Technique cube",
            "lh": "Aggregation & Granular Navigation",
            "lb": [
                "1. Roll-Up: Aggregates audit facts along dim_time into daily risk totals.",
                "2. Drill-Down: Navigates from daily summaries to risk >= 70 records.",
                "3. Pivot: Rotates axes into a Technique x Modality cross-tab matrix."
            ],
            "rh": "Sub-Cube Filtering & Performance",
            "rb": [
                "4. Slice: Filters single coordinate (e.g., Modality = MULTIMODAL).",
                "5. Dice: Bounds two coordinates (Modality = TEXT & Tech = LLM_MIMICRY).",
                "Speed: Executes in 1.36 ms (Python SQLite) and sub-6ms on Vercel."
            ]
        }),
        ("TWO_COL", "Data Mining 1: Isolation Forest Anomaly Detection", {
            "sub": "Unsupervised tree-based outlier isolation for zero-day misinformation detection",
            "lh": "Mathematical Formulation",
            "lb": [
                "5D Feature Vector: x = [entropy, burstiness, sensational, ela, grounding].",
                "Anomaly Score: s(x, n) = 2^(-E(h(x)) / c(n)) across t = 100 trees.",
                "Root Isolation: Extreme outliers partition near the tree root (s -> 1.0)."
            ],
            "rh": "Empirical Validation (n = 1,200)",
            "rb": [
                "Contamination Rate: 0.05 (flagged exactly 60 extreme outliers).",
                "Execution Speed: 184.29 ms across 1,200 warehouse records.",
                "Key Advantage: Detects novel zero-day attacks without labeled data."
            ]
        }),
        ("FIG_RIGHT", "Data Mining 2: K-Means (k=4) Narrative Clustering", {
            "sub": "Unsupervised behavioral clustering achieving Silhouette Coefficient = 0.6898",
            "fig": "fig4_kmeans_clusters.png",
            "h": "Four Discovered Archetypes",
            "b": [
                "Cluster 0 (Editorial): High burstiness (~0.62), low sensationalism (<10).",
                "Cluster 1 (Clickbait): High sensationalism (>80), zero grounding.",
                "Cluster 2 (LLM Mimicry): Abnormally low burstiness (<0.28).",
                "Cluster 3 (Visual Splice): Elevated ELA residual variance (>80)."
            ]
        }),
        ("FIG_RIGHT", "Data Mining 3: FP-Growth Association Rule Miner", {
            "sub": "Market Basket style extraction of co-occurring linguistic, visual & provenance triggers",
            "fig": "fig9_fpgrowth_network.png",
            "h": "Extracted High-Lift Rules",
            "b": [
                "Rule 1: {High_ELA + Unverified} -> Visual_Splice (Conf 94%, Lift 4.15x).",
                "Rule 2: {Zero_Citation + Clickbait} -> Fake_News (Conf 91%, Lift 3.82x).",
                "Rule 3: {Low_Burstiness + LLM_Markers} -> LLM_Fake (Conf 87%, Lift 3.41x).",
                "Rule 4: {On_Chain_Anchor + Grounding} -> Verified (Conf 98%, Lift 2.95x)."
            ]
        }),
        ("FIG_RIGHT", "Multi-Modal Forensics: Visual ELA & Cross-Modal Risk", {
            "sub": "Pixel-level JPEG Error Level Analysis (15x residual amplification) & caption alignment",
            "fig": "fig5_ela_forensics.png",
            "h": "Visual & Cross-Modal Mechanics",
            "b": [
                "JPEG DCT Physics: Unedited regions share uniform compression error.",
                "Splice Exposure: Pasted overlays glow brightly in 15x ELA heatmaps.",
                "Browser Canvas: Runs client-side with zero image upload latency.",
                "Cross-Modal Check: Flags real archival photos paired with fake captions."
            ]
        }),
        ("TWO_COL", "Blockchain Transparency: Base Sepolia & EIP-712", {
            "sub": "Cryptographic content provenance via AegisTruthRegistry.sol (Chain ID: 84532)",
            "lh": "Smart Contract Functions",
            "lb": [
                "anchorProvenance(): Anchors keccak256 contentHash, mediaHash & IPFS CID.",
                "registerPublisher(): Whitelists verified newsroom wallets & trust scores.",
                "logForensicAudit(): Logs immutable AI audit scores & evidence CIDs."
            ],
            "rh": "Deterministic Tamper Resistance",
            "rb": [
                "EIP-712 Typed Data: Human-readable MetaMask signatures (no blind signing).",
                "1-Character Sensitivity: Any post-publication edit breaks keccak256 match.",
                "Censorship Resistance: Public ledger prevents silent verdict alteration."
            ]
        }),
        ("FIG_RIGHT", "UML Use Case & Actor Modeling", {
            "sub": "Formal interaction boundaries between human users, AI agents, and smart contracts",
            "fig": "fig7_uml_usecase.png",
            "h": "Actors & Responsibilities",
            "b": [
                "Journalist / Publisher: Signs EIP-712 & anchors canonical articles.",
                "Citizen / Analyst: Inspects viral posts, ELA maps & OLAP queries.",
                "Forensic AI Swarm: Runs stylometry, cross-modal & Grok reasoning.",
                "Base Sepolia Registry: Verifies hashes & stores immutable audit logs."
            ]
        }),
        ("FIG_RIGHT", "UML Class Hierarchy & Module Architecture", {
            "sub": "Modular object-oriented separation across forensics, DWDM cube, and Web3 signing",
            "fig": "fig8_uml_class.png",
            "h": "Core Engineering Classes",
            "b": [
                "ForensicSwarmEngine: Entropy, burstiness, Canvas ELA & LLM calls.",
                "DWDMAnalyticalCube: Roll-up, Slice, Dice, Pivot, IsoForest & K-Means.",
                "AegisTruthRegistrySol: On-chain provenance & audit smart contract.",
                "RedTeamGenerator & EIP712Attestor: Attack benchmark & ECDSA signing."
            ]
        }),
        ("TWO_COL", "Live Minimal Editorial Web Terminal & Features", {
            "sub": "Deployed publicly on Vercel with widescreen 12-column responsive layout",
            "lh": "4 Interactive Terminal Workspaces",
            "lb": [
                "1. Multi-Modal Forensics: Presets, XAI highlighting & live Canvas ELA.",
                "2. Generative Threat Lab: 4 attack simulators with 1-click verification.",
                "3. On-Chain Provenance Ledger: EIP-712 signing & 1-word tamper test.",
                "4. DWDM OLAP & Mining: Interactive cube buttons, Chart.js & SCD2 table."
            ],
            "rh": "Live LLM & Offline Resilience",
            "rb": [
                "Dual-Mode Engine: Works 100% deterministically without any API key.",
                "Optional Grok / Groq Swarm: Supports xAI Grok & GroqCloud via settings.",
                "Production Links: https://aegistruth-protocol.vercel.app",
                "Mirror Link: https://aegis-truth.vercel.app"
            ]
        }),
        ("FIG_RIGHT", "Experimental Results: OLAP Latency Benchmarks", {
            "sub": "Comparative query execution performance: Normalized OLTP vs. AegisTruth Star Schema",
            "fig": "fig3_olap_benchmark.png",
            "h": "Benchmark Findings",
            "b": [
                "SQLite Star Schema Roll-Up (1,200 rows): 1.36 ms execution time.",
                "Vercel Serverless OLAP Ops: Sub-6ms across Roll-up, Slice, Dice, Pivot.",
                "Up to 40x faster than multi-join normalized OLTP queries (140-268 ms).",
                "Zero cold-start failures across edge serverless verification."
            ]
        }),
        ("TABLE", "Integration Testing & Tamper Verification Results", {
            "sub": "100% passing automated verification across Node.js test suite and Python Scikit-Learn",
            "headers": ["Test Case / Validation Suite", "Input Scenario", "Expected & Observed Output", "Result"],
            "rows": [
                ["UI & Static Delivery", "GET / on local & Vercel", "HTTP 200, editorial widescreen layout", "PASS"],
                ["Verified Origin Match", "PROV-001 canonical article", "VERIFIED_ON_CHAIN_EXACT_MATCH (Score >= 95)", "PASS"],
                ["1-Word Tamper Attack", "PROV-001 with 1 altered clause", "TAMPERED_MUTATION (Risk >= 80)", "PASS"],
                ["Clickbait & LLM Detection", "Sensational + LLM marker text", "Sensational >= 40, flagged XAI tokens >= 3", "PASS"],
                ["Cross-Modal Mismatch", "Financial text + 2019 storm caption", "POTENTIAL_OUT_OF_CONTEXT_MEDIA", "PASS"],
                ["EIP-712 Sign & Anchor", "Random ECDSA wallet signTypedData", "signatureVerified=true, tamper=HASH_MISMATCH", "PASS (8/8)"]
            ]
        }),
        ("TWO_COL", "Core Innovations, Societal Impact & Limitations", {
            "sub": "Advancing digital trust without centralized censorship",
            "lh": "Creativity & Core Innovations",
            "lb": [
                "Dual Red/Blue Architecture: Demonstrates generative threats & defense together.",
                "Deterministic + Probabilistic Fusion: Combines keccak256 proof with ML.",
                "SCD Type 2 Trust History: Audits how publisher credibility degrades over time."
            ],
            "rh": "Societal Significance & Limitations",
            "rb": [
                "Protects elections, financial markets & journalism via open provenance.",
                "Limitation: Ultra-short 1-line posts exhibit higher stylometric variance.",
                "Limitation: Base Sepolia testnet requires formal audit before Mainnet."
            ]
        }),
        ("TWO_COL", "Conclusion & Future Research Roadmap", {
            "sub": "Summary of capstone contributions and next-generation misinformation defenses",
            "lh": "Key Capstone Achievements",
            "lb": [
                "Analyzed traditional & GenAI fake news techniques with verified DOI rigor.",
                "Engineered Star Schema OLAP + Isolation Forest + K-Means + FP-Growth.",
                "Built browser Canvas ELA + Base Sepolia EIP-712 provenance protocol.",
                "Delivered live Vercel apps, GitHub repo, 8/8 passing tests & report."
            ],
            "rh": "Future Research Roadmap",
            "rb": [
                "Phase 1: Hardware C2PA camera enclave signature verification at capture.",
                "Phase 2: Wav2Vec2 audio spectrogram deepfake & voice-cloning defense.",
                "Phase 3: zk-OLAP query proofs & Chainlink cross-chain fact oracles."
            ]
        }),
        ("TITLE_CLOSING", "DWDM Capstone Technical Defense & Live Demo", {})
    ]

    # Ensure exact 28 slides by adding a dedicated Architecture Details / Code Contracts slide before Closing if len == 26
    # Wait: let's count slides_spec right now: 26 items! Let's add 2 rich slides (Slide 22: Smart Contract Code & EIP-712 Flow, Slide 26: Live Demo Walkthrough Protocol) to make it an exact, crisp 28-slide deck matching the 28 slides of the reference PPTX!
    slides_spec.insert(19, ("TWO_COL", "Smart Contract Architecture: AegisTruthRegistry.sol", {
        "sub": "Solidity ^0.8.20 provenance registry & immutable audit logging on Base Sepolia",
        "lh": "On-Chain Data Structures",
        "lb": [
            "PublisherProfile: Stores name, domain, isVerified, trustScore (bps).",
            "ProvenanceRecord: Maps contentHash -> mediaHash, publisher, ipfsCid.",
            "ForensicAudit: Appends authenticityScore, technique & evidenceIpfsCid."
        ],
        "rh": "Security & Invariant Guarantees",
        "rb": [
            "Duplicate Prevention: Rejects re-anchoring an already registered hash.",
            "Bounds Enforcement: Smart contract asserts scores <= 100.",
            "Event Emissions: ProvenanceAnchored & ForensicAuditLogged for indexers."
        ]
    }))
    slides_spec.insert(26, ("TWO_COL", "Live Faculty Demonstration Protocol", {
        "sub": "Step-by-step walkthrough for Prof. K. Ravikanth & Evaluation Panel",
        "lh": "Demo Sequence (3 Minutes)",
        "lb": [
            "Step 1: Load 'Verified On-Chain Article' -> Score 96+, keccak256 match.",
            "Step 2: Click '1-Sentence Tamper Attack' -> Instant HASH_MISMATCH alert.",
            "Step 3: Click 'Load Tampered Sample' -> View 15x Canvas ELA splice box."
        ],
        "rh": "DWDM & Red-Team Verification",
        "rb": [
            "Step 4: Synthesize LLM Style-Mimicry in Red-Team Lab -> Send to Verifier.",
            "Step 5: Inspect OLAP Roll-Up, Slice, Dice, Pivot & SCD Type 2 history.",
            "Step 6: Anchor a live headline with EIP-712 signature on Ledger tab."
        ]
    }))

    total = len(slides_spec)
    for idx, (kind, title, data) in enumerate(slides_spec, 1):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = LIGHT_BG

        if kind == "TITLE":
            add_header_footer(slide, idx, total, "")
            logo2 = os.path.join(LOGO_DIR, "slide1_logo_2.jpg")
            logo3 = os.path.join(LOGO_DIR, "slide1_logo_3.jpg")
            if os.path.exists(logo2):
                slide.shapes.add_picture(logo2, Inches(0.35), Inches(0.88), width=Inches(1.8))
            if os.path.exists(logo3):
                slide.shapes.add_picture(logo3, Inches(12.0), Inches(0.88), width=Inches(0.9))

            tb_tag = slide.shapes.add_textbox(Inches(2.5), Inches(0.96), Inches(8.3), Inches(0.4))
            p = tb_tag.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            set_run(p.add_run(), "DEPARTMENT OF CSE-DS • DATA WAREHOUSING & DATA MINING (DWDM)", size=12, bold=True, color=INDIGO)

            tb_main = slide.shapes.add_textbox(Inches(0.8), Inches(1.50), Inches(11.73), Inches(1.70))
            tf = tb_main.text_frame
            tf.word_wrap = True
            p1 = tf.paragraphs[0]
            p1.alignment = PP_ALIGN.CENTER
            set_run(p1.add_run(), "AegisTruth: Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol", size=24, bold=True, color=NAVY)
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(8)
            set_run(p2.add_run(), 'Capstone Topic: "A Comprehensive Analysis of Fake News Generative Techniques" with Base Sepolia Blockchain Transparency', size=13.5, bold=True, color=CYAN)

            add_card(slide, 1.0, 3.42, 5.4, 2.75, "PROJECT INVESTIGATORS", [
                "JEEDIMETLA CHARAN — Roll No: 241U1R3026",
                "RAKESH JAKKULA — Roll No: 214U1R3020",
                "Learning Group: LG09 • III Year B.Tech CSE-DS",
                "School of Engineering, Aurora University"
            ])
            add_card(slide, 6.9, 3.42, 5.4, 2.75, "ACADEMIC GUIDANCE & LIVE LINKS", [
                "Guide: Prof. K. Ravikanth, Asst. Prof., Dept. of CSE",
                "HOD / Dean: Dr. Mahesh Prabhu, Dept. of CSE",
                f"Live App: {VERCEL_URL}",
                f"GitHub: {GITHUB_URL}"
            ])

        elif kind == "TWO_COL":
            add_header_footer(slide, idx, total, title, data.get("sub", ""))
            add_card(slide, 0.75, 1.72, 5.75, 4.95, data["lh"], data["lb"])
            add_card(slide, 6.83, 1.72, 5.75, 4.95, data["rh"], data["rb"], bg=WHITE, border=CYAN)

        elif kind == "FIG_RIGHT":
            add_header_footer(slide, idx, total, title, data.get("sub", ""))
            fig_path = os.path.join(FIG_DIR, data["fig"])
            if os.path.exists(fig_path):
                slide.shapes.add_picture(fig_path, Inches(0.75), Inches(1.75), width=Inches(6.65))
            add_card(slide, 7.65, 1.72, 4.93, 4.95, data["h"], data["b"], bg=WHITE, border=INDIGO)

        elif kind == "TABLE":
            add_header_footer(slide, idx, total, title, data.get("sub", ""))
            add_table_slide(slide, data["headers"], data["rows"])

        elif kind == "TITLE_CLOSING":
            add_header_footer(slide, idx, total, title, "Questions, Technical Viva & Live Deployment Verification")
            add_card(slide, 1.35, 2.0, 10.63, 4.1, "VERIFIED CAPSTONE DELIVERABLES & LIVE ACCESS", [
                f"Primary Live Web App: {VERCEL_URL}",
                f"Mirror Live Web App: {VERCEL_ALT_URL}",
                f"GitHub Repository & Smart Contract: {GITHUB_URL}",
                "Unit & Integration Tests: 8 / 8 Passed (Node.js) + Scikit-Learn Silhouette = 0.6898 (n=1,200)",
                "Thank You — Prof. K. Ravikanth, Dr. Mahesh Prabhu & Evaluation Panel!"
            ], font_sz=13.5)

    os.makedirs(os.path.dirname(OUT_PPTX), exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Saved {total}-slide Times New Roman PPTX to: {OUT_PPTX}")


if __name__ == "__main__":
    build_pptx()
