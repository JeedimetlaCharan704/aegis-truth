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
VERCEL_URL = os.environ.get("AEGISTRUTH_VERCEL_URL", "https://aegis-truth.vercel.app")

NAVY = RGBColor(0x1E, 0x1B, 0x4B)
INDIGO = RGBColor(0x43, 0x38, 0xCA)
CYAN = RGBColor(0x08, 0x91, 0xB2)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xEE, 0xF2, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def add_header_footer(slide, slide_num, total_slides, title_text, subtitle_text=""):
    # Top Indigo Banner (0.00, 0.00, 13.33 x 0.68) matching Aurora template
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
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "AURORA HIGHER EDUCATION AND RESEARCH ACADEMY\nDeemed-to-be-University • Hyderabad, Telangana • NAAC Accredited"
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = WHITE

    tb_dept = slide.shapes.add_textbox(Inches(9.0), Inches(0.10), Inches(4.0), Inches(0.48))
    tf_d = tb_dept.text_frame
    p_d = tf_d.paragraphs[0]
    p_d.alignment = PP_ALIGN.RIGHT
    r_d = p_d.add_run()
    r_d.text = "DEPARTMENT OF CSE-DS\nData Warehousing & Data Mining (DWDM)"
    r_d.font.size = Pt(10)
    r_d.font.bold = True
    r_d.font.color.rgb = RGBColor(0xA5, 0xB4, 0xFC)

    # Title Accent Bar + Title
    if slide_num > 1:
        accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(0.84), Inches(0.08), Inches(0.60))
        accent.fill.solid()
        accent.fill.fore_color.rgb = INDIGO
        accent.line.fill.background()

        tb_t = slide.shapes.add_textbox(Inches(0.95), Inches(0.80), Inches(11.6), Inches(0.72))
        tf_t = tb_t.text_frame
        tf_t.word_wrap = True
        p_t = tf_t.paragraphs[0]
        r_t = p_t.add_run()
        r_t.text = title_text
        r_t.font.size = Pt(21)
        r_t.font.bold = True
        r_t.font.color.rgb = NAVY
        if subtitle_text:
            p_s = tf_t.add_paragraph()
            r_s = p_s.add_run()
            r_s.text = subtitle_text
            r_s.font.size = Pt(11.5)
            r_s.font.color.rgb = MUTED

    # Footer line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(6.92), Inches(11.83), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    line.line.fill.background()

    tb_f = slide.shapes.add_textbox(Inches(0.75), Inches(6.98), Inches(8.8), Inches(0.38))
    p_f = tb_f.text_frame.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "Aurora Higher Education & Research Academy | Dept. of CSE-DS (LG09) | AegisTruth DWDM Capstone"
    r_f.font.size = Pt(9.5)
    r_f.font.color.rgb = MUTED

    tb_n = slide.shapes.add_textbox(Inches(9.8), Inches(6.98), Inches(2.78), Inches(0.38))
    p_n = tb_n.text_frame.paragraphs[0]
    p_n.alignment = PP_ALIGN.RIGHT
    r_n = p_n.add_run()
    r_n.text = f"Slide {slide_num} of {total_slides}"
    r_n.font.size = Pt(9.5)
    r_n.font.bold = True
    r_n.font.color.rgb = INDIGO


def add_card(slide, x, y, w, h, heading, bullets, bg=CARD_BG, border=INDIGO):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = border
    box.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.16), Inches(w - 0.44), Inches(h - 0.32))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = heading
    r0.font.size = Pt(14.5)
    r0.font.bold = True
    r0.font.color.rgb = border

    for b in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(6)
        r = p.add_run()
        r.text = f"•  {b}"
        r.font.size = Pt(12)
        r.font.color.rgb = SLATE


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    slides_spec = [
        ("TITLE_SLIDE", "", {}),
        ("TWO_COL", "Contents / Presentation Agenda", {
            "sub": "Comprehensive Fake News Generative Analysis + DWDM Star Schema + Blockchain Provenance",
            "left_h": "Part 1: Fake News Analysis & Forensics",
            "left_b": [
                "Abstract & Problem Motivation (GenAI Disinformation)",
                "Taxonomy of Traditional & Generative Techniques",
                "LLM Style-Mimicry, Clickbait, GANs & Out-of-Context Media",
                "Red-Team Threat Lab vs. Multi-Modal Forensics Swarm",
                "Error Level Analysis (ELA) Visual Tampering Heatmaps",
                "Cross-Modal Consistency & Explainable AI (XAI)"
            ],
            "right_h": "Part 2: DWDM Warehouse, Blockchain & Evaluation",
            "right_b": [
                "Star Schema Design (fact_news_audits + SCD Type 2)",
                "OLAP Cube Operations: Roll-Up, Drill-Down, Slice, Dice, Pivot",
                "Data Mining: Isolation Forest, K-Means (k=4), FP-Growth",
                "Base Sepolia Blockchain Provenance (AegisTruthRegistry.sol)",
                "Experimental Benchmarks & Unit/Integration Test Results",
                "Ethical AI, Limitations & Future Research Roadmap"
            ]
        }),
        ("TWO_COL", "Abstract & Executive Summary", {
            "sub": "Bridging theoretical fake news analysis with verifiable DWDM & Web3 engineering",
            "left_h": "Core Challenge",
            "left_b": [
                "LLMs, GANs & Deepfakes generate fluent fake news at zero marginal cost.",
                "Traditional OLTP fact-checkers are slow, centralized, and opaque.",
                "Out-of-context photos evade pixel-only deepfake classifiers.",
                "Subtle 1-sentence mutations bypass semantic similarity filters."
            ],
            "right_h": "AegisTruth Solution",
            "right_b": [
                "Red-Team Lab simulating 4 core fake news generative techniques.",
                "Multi-Modal Forensics: Stylometry + Canvas ELA + Grok/Groq Swarm.",
                "DWDM Engine: Star Schema + SCD Type 2 + Isolation Forest + K-Means + FP-Growth.",
                "Base Sepolia Smart Contract: keccak256 + EIP-712 immutable provenance."
            ]
        }),
        ("TWO_COL", "Problem Statement & Research Objectives", {
            "sub": "Why reactive AI classifiers alone cannot defeat modern Generative AI misinformation",
            "left_h": "Three Gaps in Existing Systems",
            "left_b": [
                "1. Arms Race Failure: Newer LLMs defeat static BERT detectors.",
                "2. No Origin Provenance: Viral screenshots lack cryptographic lineage.",
                "3. Analytical Latency: Row-oriented DBs bottleneck cross-campaign mining."
            ],
            "right_h": "Four Engineering Objectives",
            "right_b": [
                "1. Analyze & benchmark 4 generative misinformation techniques.",
                "2. Build sub-6ms Star Schema OLAP warehouse with SCD Type 2.",
                "3. Deploy Isolation Forest, K-Means (k=4), and FP-Growth mining.",
                "4. Anchor immutable proofs on Base Sepolia via EIP-712 signatures."
            ]
        }),
        ("TWO_COL", "Taxonomy of Fake News Generative Techniques", {
            "sub": "Covering both traditional psychological manipulation and modern AI synthesis",
            "left_h": "Textual & Psychological Generation",
            "left_b": [
                "Sensational Clickbait: Fear/urgency triggers & ALL-CAPS hooks.",
                "LLM Style-Mimicry: Fluent syntax, uniform sentence lengths (low burstiness).",
                "Entity Mutation: Subtle numerical/date edits inside genuine articles."
            ],
            "right_h": "Visual & Multimodal Generation",
            "right_b": [
                "GAN & Diffusion Synthesis: Photorealistic fabricated crisis scenes.",
                "JPEG Pixel Splicing: Localized overlays exposed via Error Level Analysis.",
                "Out-of-Context Recaptioning: Genuine archival media + false captions."
            ]
        }),
        ("FIG_RIGHT", "End-to-End 4-Layer System Architecture", {
            "sub": "Unifying Red-Team GenAI, Multi-Modal Forensics, DWDM Analytics, and Base Sepolia",
            "fig": "fig1_architecture.png",
            "h": "Architectural Highlights",
            "b": [
                "Layer 1: Red-Team Lab synthesizes benchmark attacks safely.",
                "Layer 2: Forensics Swarm computes entropy, burstiness, ELA & XAI.",
                "Layer 3: DWDM Star Schema executes OLAP + unsupervised ML mining.",
                "Layer 4: AegisTruthRegistry.sol anchors keccak256 & EIP-712 proofs."
            ]
        }),
        ("FIG_RIGHT", "DWDM Dimensional Modeling: Star Schema & SCD Type 2", {
            "sub": "Optimized analytical schema for sub-6ms OLAP execution and historical auditability",
            "fig": "fig2_star_schema.png",
            "h": "Dimensional Design",
            "b": [
                "Central Fact Table: fact_news_audits (entropy, burstiness, ELA, anomaly).",
                "Dimension Tables: dim_time, dim_technique, dim_modality, dim_publisher_scd2.",
                "SCD Type 2 preserves full historical publisher trust mutations.",
                "Example: FlashBreaking24 downgraded from Watchlist to Flagged Farm."
            ]
        }),
        ("TWO_COL", "Multi-Dimensional OLAP Cube Operations", {
            "sub": "Five interactive analytical views over the Time × Modality × Technique data cube",
            "left_h": "Aggregation & Navigation",
            "left_b": [
                "Roll-Up: Aggregates individual audits into daily campaign risk trends.",
                "Drill-Down: Navigates from daily spikes to risk >= 70 audit records.",
                "Pivot: Generates cross-tabular Technique × Modality count matrix."
            ],
            "right_h": "Filtering & Sub-Cube Extraction",
            "right_b": [
                "Slice: Isolates single modality streams (e.g., MULTIMODAL only).",
                "Dice: Bounds multiple dimensions (Modality=TEXT & Technique=LLM).",
                "Sub-6ms execution latency verified across live Vercel API."
            ]
        }),
        ("FIG_RIGHT", "Unsupervised Data Mining: Isolation Forest & K-Means (k=4)", {
            "sub": "Scikit-Learn behavioral clustering (Silhouette = 0.6898) and outlier isolation",
            "fig": "fig4_kmeans_clusters.png",
            "h": "Data Mining Insights",
            "b": [
                "Isolation Forest (contamination=0.05) flags zero-day manipulation vectors.",
                "K-Means++ separates 4 archetypes cleanly (Silhouette > 0.67).",
                "LLM fabrication clusters distinctly at low burstiness (<0.30).",
                "Clickbait clusters at high sensationalism (>80) & low grounding."
            ]
        }),
        ("TWO_COL", "Data Mining: FP-Growth Association Rule Miner", {
            "sub": "Discovering co-occurring linguistic, visual, and provenance fraud signatures",
            "left_h": "Top Extracted Rules",
            "left_b": [
                "{Zero_Citation + Sensational_Headline} → High_Risk_Fake (Conf: 91%, Lift: 3.82x)",
                "{Low_Burstiness + LLM_Markers} → LLM_Style_Mimicry (Conf: 87%, Lift: 3.41x)",
                "{High_ELA_Variance + Unverified} → Visual_Splice (Conf: 94%, Lift: 4.15x)"
            ],
            "right_h": "Strategic Value for Defense",
            "right_b": [
                "Transforms black-box scores into human-auditable DWDM rules.",
                "Explains why multi-signal fusion outperforms single heuristics.",
                "Directly drives Explainable AI (XAI) phrase highlighting in UI."
            ]
        }),
        ("FIG_RIGHT", "Multi-Modal Forensics: Visual ELA & Cross-Modal Risk", {
            "sub": "Real-time browser HTML5 Canvas Error Level Analysis & Python Pillow verification",
            "fig": "fig5_ela_forensics.png",
            "h": "Visual & Cross-Modal Pipeline",
            "b": [
                "Re-compresses candidate images at 85–90% JPEG quality.",
                "Amplifies DCT block quantization residuals by 15x–18x.",
                "Exposes localized forged splices with glowing bright edge artifacts.",
                "Cross-modal check flags authentic photos paired with false captions."
            ]
        }),
        ("TWO_COL", "Blockchain Transparency: Base Sepolia & EIP-712", {
            "sub": "Cryptographic media provenance via AegisTruthRegistry.sol (Chain ID: 84532)",
            "left_h": "Smart Contract Capabilities",
            "left_b": [
                "anchorProvenance(): Stores keccak256 contentHash, mediaHash & IPFS CID.",
                "registerPublisher(): Whitelists verified newsroom addresses & trust scores.",
                "logForensicAudit(): Appends immutable AI audit evidence CIDs on-chain."
            ],
            "right_h": "Tamper Resistance Guarantee",
            "right_b": [
                "EIP-712 Typed Data eliminates blind wallet signing for journalists.",
                "Changing even 1 character breaks the keccak256 hash immediately.",
                "Public ledger prevents silent retraction or centralized censorship."
            ]
        }),
        ("FIG_RIGHT", "Experimental Results & OLAP Benchmarks", {
            "sub": "Empirical validation across Node.js integration tests and Python Scikit-Learn pipeline",
            "fig": "fig3_olap_benchmark.png",
            "h": "Verified Performance",
            "b": [
                "8 / 8 automated Node.js integration tests passing (100%).",
                "Star Schema OLAP operations execute up to 40x faster than OLTP.",
                "Real EIP-712 signature verification tested with random ECDSA wallets.",
                "Live full-stack deployment running on Vercel Serverless + GitHub."
            ]
        }),
        ("TWO_COL", "Ethical AI, Limitations & Future Roadmap", {
            "sub": "Responsible Generative AI governance and next-generation verification",
            "left_h": "Ethical Significance & Limitations",
            "left_b": [
                "Preserves freedom of press with transparent, auditable proof—not censorship.",
                "Limitation: Very short 1-line claims carry higher stylometric uncertainty.",
                "Limitation: Unregistered breaking news needs external RAG cross-checks."
            ],
            "right_h": "Future Research Roadmap",
            "right_b": [
                "Hardware C2PA camera enclave signature verification at capture time.",
                "Audio spectrogram deepfake detection (voice-cloning defense).",
                "Cross-chain provenance bridging & decentralized Chainlink fact oracles."
            ]
        }),
        ("TITLE_CLOSING", "Thank You — Technical Defense & Live Demo", {})
    ]

    total = len(slides_spec)
    for idx, (kind, title, data) in enumerate(slides_spec, 1):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = LIGHT_BG

        if kind == "TITLE_SLIDE":
            add_header_footer(slide, idx, total, "")
            logo2 = os.path.join(LOGO_DIR, "slide1_logo_2.jpg")
            logo3 = os.path.join(LOGO_DIR, "slide1_logo_3.jpg")
            if os.path.exists(logo2):
                slide.shapes.add_picture(logo2, Inches(0.35), Inches(0.88), width=Inches(1.8))
            if os.path.exists(logo3):
                slide.shapes.add_picture(logo3, Inches(12.0), Inches(0.88), width=Inches(0.9))

            tb_tag = slide.shapes.add_textbox(Inches(2.5), Inches(0.98), Inches(8.3), Inches(0.4))
            p = tb_tag.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = "DEPARTMENT OF CSE-DS • DATA WAREHOUSING & DATA MINING (DWDM)"
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = INDIGO

            tb_main = slide.shapes.add_textbox(Inches(0.8), Inches(1.55), Inches(11.73), Inches(1.65))
            tf = tb_main.text_frame
            tf.word_wrap = True
            p1 = tf.paragraphs[0]
            p1.alignment = PP_ALIGN.CENTER
            r1 = p1.add_run()
            r1.text = "AegisTruth: Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol"
            r1.font.size = Pt(25)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(8)
            r2 = p2.add_run()
            r2.text = 'Project Topic: "A Comprehensive Analysis of Fake News Generative Techniques" with Base Sepolia Blockchain Transparency'
            r2.font.size = Pt(13.5)
            r2.font.bold = True
            r2.font.color.rgb = CYAN

            add_card(slide, 1.1, 3.45, 5.3, 2.55, "PROJECT INVESTIGATORS", [
                "JEEDIMETLA CHARAN — Roll No: 241U1R3026",
                "RAKESH JAKKULA — Roll No: 214U1R3020",
                "Learning Group: LG09 • III Year B.Tech CSE-DS",
                "School of Engineering, Aurora University"
            ])
            add_card(slide, 6.9, 3.45, 5.3, 2.55, "ACADEMIC GUIDANCE & LIVE LINKS", [
                "Guide: Prof. K. Ravikanth, Asst. Prof., Dept. of CSE",
                "HOD / Dean: Dr. Mahesh Prabhu, Dept. of CSE",
                f"Live App: {VERCEL_URL}",
                f"GitHub: {GITHUB_URL}"
            ])

        elif kind == "TWO_COL":
            add_header_footer(slide, idx, total, title, data.get("sub", ""))
            add_card(slide, 0.75, 1.72, 5.75, 4.9, data["left_h"], data["left_b"])
            add_card(slide, 6.83, 1.72, 5.75, 4.9, data["right_h"], data["right_b"], bg=RGBColor(0xFF, 0xFF, 0xFF), border=CYAN)

        elif kind == "FIG_RIGHT":
            add_header_footer(slide, idx, total, title, data.get("sub", ""))
            fig_path = os.path.join(FIG_DIR, data["fig"])
            if os.path.exists(fig_path):
                slide.shapes.add_picture(fig_path, Inches(0.75), Inches(1.72), width=Inches(6.7))
            add_card(slide, 7.7, 1.72, 4.88, 4.9, data["h"], data["b"], bg=RGBColor(0xFF, 0xFF, 0xFF), border=INDIGO)

        elif kind == "TITLE_CLOSING":
            add_header_footer(slide, idx, total, "DWDM Capstone Technical Defense & Live Demonstration", "Questions & Interactive Verification")
            add_card(slide, 1.5, 2.1, 10.33, 3.8, "LIVE DEPLOYMENT & REPOSITORY VERIFICATION", [
                f"Live Production Web App (Vercel): {VERCEL_URL}",
                f"Source Code & Smart Contract (GitHub): {GITHUB_URL}",
                "Interactive Demo Modules: Multi-Modal Forensics • Canvas ELA Heatmap • Red-Team GenAI Lab • Base Sepolia Provenance • OLAP Cube",
                "Thank You, Prof. K. Ravikanth & Evaluation Panel!"
            ])

    os.makedirs(os.path.dirname(OUT_PPTX), exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Saved presentation PPTX to: {OUT_PPTX}")


if __name__ == "__main__":
    build_pptx()
