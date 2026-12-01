import os
import sys
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIG_DIR = os.path.join(BASE_DIR, "docs", "figures")
LOGO_DIR = os.path.join(BASE_DIR, "assets", "logos")
OUT_DOCX = os.path.join(BASE_DIR, "docs", "AEGISTRUTH_DWDM_PROJECT_REPORT.docx")

GITHUB_URL = os.environ.get("AEGISTRUTH_GITHUB_URL", "https://github.com/JeedimetlaCharan704/aegis-truth")
VERCEL_URL = os.environ.get("AEGISTRUTH_VERCEL_URL", "https://aegis-truth.vercel.app")

NAVY = RGBColor(0x1E, 0x1B, 0x4B)
INDIGO = RGBColor(0x43, 0x38, 0xCA)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)


def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_run(p, text, size=12, bold=False, italic=False, color=SLATE, font_name="Times New Roman"):
    r = p.add_run(text)
    r.font.name = font_name
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    return r


def add_heading_block(doc, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    add_run(p, title, size=16, bold=True, color=NAVY)
    return p


def add_subheading(doc, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    add_run(p, title, size=13, bold=True, color=INDIGO)
    return p


def add_body(doc, text, justify=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    add_run(p, text, size=12, color=SLATE)
    return p


def add_bullet(doc, lead, rest):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)
    add_run(p, lead, size=11.5, bold=True, color=NAVY)
    add_run(p, rest, size=11.5, color=SLATE)
    return p


def add_styled_table(doc, headers, rows):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c_idx, h in enumerate(headers):
        cell = table.rows[0].cells[c_idx]
        set_cell_bg(cell, "1E1B4B")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_run(p, h, size=10.5, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    for r_idx, row in enumerate(rows):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            add_run(p, str(val), size=10, color=SLATE)
    doc.add_paragraph()


def add_figure(doc, filename, caption, width_in=6.1):
    path = os.path.join(FIG_DIR, filename)
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Inches(width_in))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_run(cap, caption, size=10.5, italic=True, color=MUTED)


def build_report():
    doc = Document()
    for sec in doc.sections:
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11.0)
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    # COVER PAGE
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p_uni, "AURORA HIGHER EDUCATION AND RESEARCH ACADEMY\n(Deemed-to-be-University)\nParvathapur, Uppal, Hyderabad, Telangana – 500 098", size=15, bold=True, color=NAVY)

    logo_path = os.path.join(LOGO_DIR, "slide1_logo_2.jpg")
    if os.path.exists(logo_path):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.add_run().add_picture(logo_path, width=Inches(2.1))

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    add_run(p_title, "A PROJECT REPORT ON\n", size=12, bold=True, color=SLATE)
    add_run(p_title, "A COMPREHENSIVE ANALYSIS OF FAKE NEWS GENERATIVE TECHNIQUES\n", size=14, bold=True, color=NAVY)
    add_run(p_title, "Implemented via AegisTruth: Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol", size=12, bold=True, color=INDIGO)

    p_deg = doc.add_paragraph()
    p_deg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_deg.paragraph_format.space_before = Pt(14)
    add_run(p_deg, "Submitted in partial fulfillment of the requirements for the award of the degree of\nBACHELOR OF TECHNOLOGY\nin\nCOMPUTER SCIENCE & ENGINEERING (DATA SCIENCE)", size=11.5, bold=True, color=SLATE)

    p_dept = doc.add_paragraph()
    p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dept.paragraph_format.space_before = Pt(14)
    add_run(p_dept, "Submitted by\nJEEDIMETLA CHARAN (Roll No: 241U1R3026)\nRAKESH JAKKULA (Roll No: 214U1R3020)\nLearning Group: LG09\n\nUnder the Guidance of\nProf. K. RAVIKANTH\nAssistant Professor, Department of CSE\n\nDEPARTMENT OF COMPUTER SCIENCE & ENGINEERING (CSE-DS)\nSCHOOL OF ENGINEERING\nACADEMIC YEAR 2026–2027", size=11.5, bold=True, color=NAVY)

    doc.add_page_break()

    # CERTIFICATE
    add_heading_block(doc, "CERTIFICATE")
    add_body(doc, 'This is to certify that the project report entitled "A Comprehensive Analysis of Fake News Generative Techniques (AegisTruth: Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol)" is a bonafide record of the work carried out by JEEDIMETLA CHARAN (Roll No: 241U1R3026) and RAKESH JAKKULA (Roll No: 214U1R3020) of Learning Group LG09, in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science & Engineering (Data Science), School of Engineering, Aurora Higher Education and Research Academy (Deemed-to-be-University), Hyderabad, for the academic year 2026–2027.')
    add_body(doc, "The project integrates theoretical analysis of traditional and Generative AI fake news techniques with a practical Data Warehousing & Data Mining (DWDM) Star Schema, OLAP engine, Isolation Forest anomaly detection, K-Means narrative clustering, FP-Growth association rule mining, Error Level Analysis (ELA) visual forensics, and Base Sepolia Blockchain Media Provenance.")
    add_styled_table(doc, ["Internal Guide", "Head of Department / Dean"], [
        ["Prof. K. Ravikanth\nAssistant Professor, Dept. of CSE\nAurora Higher Education & Research Academy", "Dr. Mahesh Prabhu\nProfessor & Head / Dean, Dept. of CSE\nSchool of Engineering, Aurora University"]
    ])

    doc.add_page_break()

    # DECLARATION
    add_heading_block(doc, "DECLARATION")
    add_body(doc, "We, JEEDIMETLA CHARAN (Roll No: 241U1R3026) and RAKESH JAKKULA (Roll No: 214U1R3020), students of III Year B.Tech in Computer Science & Engineering (Data Science), Learning Group LG09, School of Engineering, Aurora Higher Education and Research Academy (Deemed-to-be-University), hereby declare that the project report entitled 'A Comprehensive Analysis of Fake News Generative Techniques — AegisTruth Protocol' is our original work conducted under the guidance of Prof. K. Ravikanth, Assistant Professor, Dept. of CSE, and Dr. Mahesh Prabhu, Professor & Head / Dean, Dept. of CSE.")
    add_body(doc, "We confirm that this project has not been submitted previously to any other university or institution for the award of any degree or diploma. All open-source datasets, libraries, and scholarly literature utilized have been properly acknowledged.")

    doc.add_page_break()

    # ACKNOWLEDGEMENTS
    add_heading_block(doc, "ACKNOWLEDGEMENTS")
    add_body(doc, "The completion of this project on Data Warehousing and Data Mining (DWDM) would not have been possible without the mentorship, encouragement, and computational facilities provided by our institution.")
    add_body(doc, "First and foremost, we express our profound gratitude to our internal guide and course instructor, Prof. K. RAVIKANTH, Assistant Professor, Dept. of CSE, for his insightful guidance, rigorous review, and continuous encouragement during the transition from theoretical misinformation analysis to our end-to-end AegisTruth DWDM and Blockchain architecture.")
    add_body(doc, "We extend our sincere thanks to Dr. MAHESH PRABHU, Professor & Head / Dean, Dept. of CSE / School of Engineering, for his visionary leadership and support.")
    add_body(doc, "Finally, we thank the management of AURORA HIGHER EDUCATION AND RESEARCH ACADEMY (Deemed-to-be-University), our parents, and our peers in Learning Group LG09 for their support throughout this academic journey.")

    doc.add_page_break()

    # ABSTRACT
    add_heading_block(doc, "ABSTRACT")
    add_body(doc, "The rapid growth of digital technology, social media platforms, and Artificial Intelligence (AI) has fundamentally transformed how information is created, shared, and consumed. While digital platforms enable instantaneous communication, they have also accelerated the proliferation of fake news—false, fabricated, or manipulated information presented as genuine journalism to mislead audiences, influence public opinion, and destabilize trust. Modern Generative AI technologies—including Large Language Models (LLMs), Generative Adversarial Networks (GANs), diffusion models, and deepfake synthesis—enable malicious actors to produce fluent articles, synthetic images, cloned voices, and out-of-context media that evade traditional detection.")
    add_body(doc, 'This project, "A Comprehensive Analysis of Fake News Generative Techniques," examines both traditional deception mechanisms (misleading headlines, sensational emotional framing, entity tampering) and modern Generative AI pipelines (LLM style-mimicry, synthetic imagery, deepfakes). Recognizing that theoretical surveys alone cannot defend digital ecosystems, we design and deploy AegisTruth: an end-to-end Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol.')
    add_body(doc, "AegisTruth integrates four tightly coupled layers: (1) a Red-Team Generative Threat Lab demonstrating LLM style-mimicry, clickbait framing, entity tampering, and out-of-context recaptioning; (2) an Autonomous Multi-Modal Forensics Swarm performing stylometric Shannon entropy/burstiness analysis, HTML5/PIL Error Level Analysis (ELA) pixel tampering heatmaps, cross-modal consistency scoring, and optional Grok/Groq LLM reasoning; (3) a DWDM Dimensional Warehouse implementing a Star Schema (fact_news_audits with SCD Type 2 dim_publisher_scd2), sub-6ms OLAP operations (Roll-up, Drill-down, Slice, Dice, Pivot), Isolation Forest outlier detection, K-Means clustering (k=4, Silhouette Score = 0.6898), and FP-Growth association rule mining (Lift up to 4.15x); and (4) a Blockchain Transparency Layer (AegisTruthRegistry.sol on Base Sepolia) using keccak256 content fingerprinting and EIP-712 publisher signatures. Production deployment is live on Vercel and GitHub.")
    add_body(doc, f"Live Web Terminal: {VERCEL_URL} | GitHub Repository: {GITHUB_URL}", justify=False)

    doc.add_page_break()

    # CHAPTER 1
    add_heading_block(doc, "CHAPTER 1: INTRODUCTION & BACKGROUND")
    add_subheading(doc, "1.1 Evolution of Fake News & Generative AI")
    add_body(doc, "Historically, disinformation relied on manual fabrication, rumor propagation, and rudimentary photo editing—often betraying itself through grammatical errors or low-resolution artifacts. With the emergence of Transformer-based Large Language Models (LLMs), Generative Adversarial Networks (GANs), and diffusion architectures, threat actors can now automate persuasive, grammatically fluent disinformation across text, image, audio, and video modalities at near-zero marginal cost.")
    add_subheading(doc, "1.2 Problem Statement & Limitations of Existing Detectors")
    add_body(doc, "Existing automated fact-checking systems face three critical limitations: (1) Reactive Arms Race — purely supervised text classifiers degrade rapidly as newer LLMs mimic journalistic style; (2) Out-of-Context Blind Spots — authentic historical photographs repackaged with fabricated crisis captions fool pixel-only deepfake detectors; and (3) Centralized Opacity — black-box classifiers output unverified scores without tamper-proof audit trails or origin provenance.")
    add_subheading(doc, "1.3 Primary Research Objectives")
    add_bullet(doc, "1. Taxonomy & Red-Team Simulation: ", "Analyze and interactively demonstrate traditional and GenAI fake news techniques (LLM style-mimicry, sensational framing, entity mutation, out-of-context media).")
    add_bullet(doc, "2. Multi-Modal Forensics Swarm: ", "Combine stylometric entropy/burstiness metrics, Error Level Analysis (ELA), cross-modal consistency, and Grok/Groq LLM reasoning.")
    add_bullet(doc, "3. DWDM Dimensional Warehousing & Mining: ", "Model misinformation audits in a Star Schema with SCD Type 2 publisher versioning, OLAP cube operations, Isolation Forest, K-Means (k=4), and FP-Growth rules.")
    add_bullet(doc, "4. Blockchain Media Provenance: ", "Deploy AegisTruthRegistry.sol on Base Sepolia (Chain ID: 84532) with keccak256 hashing and EIP-712 signatures to guarantee immutable content transparency.")

    add_figure(doc, "fig1_architecture.png", "Figure 1.1: AegisTruth 4-Layer Multi-Modal Forensics & On-Chain Provenance Architecture.")

    # CHAPTER 2
    add_heading_block(doc, "CHAPTER 2: TAXONOMY OF FAKE NEWS GENERATIVE TECHNIQUES & LITERATURE SURVEY")
    add_subheading(doc, "2.1 Traditional vs. Modern AI Generative Techniques")
    add_styled_table(doc, ["Technique Category", "Mechanism", "Cognitive / Technical Exploit", "AegisTruth Countermeasure"], [
        ["Misleading Headlines & Clickbait", "Emotional trigger injection, ALL-CAPS, urgency hooks", "Exploits human fear/outrage & social engagement algorithms", "Sensationalism Lexicon & XAI Phrase Highlighter"],
        ["LLM Authoritative Style-Mimicry", "GPT/Grok/Llama prompted as investigative journalists", "Uniform sentence cadence, zero typos, fluent tone", "Shannon Entropy + Sentence Burstiness (CV) + LLM Marker Check"],
        ["Subtle Entity / Fact Tampering", "Mutating numbers/dates inside real verified articles", "Evades semantic classifiers due to 95% authentic context", "Deterministic keccak256 Hash vs. Base Sepolia Registry"],
        ["GAN / Diffusion / ELA Visual Splicing", "Synthetic face generation or localized pixel splicing", "Creates false visual eyewitness credibility", "Error Level Analysis (ELA) 15x Residual Heatmap"],
        ["Out-of-Context Recaptioning", "Real archival photo paired with fabricated crisis text", "Pixel-only detectors report 'Real Image'", "Cross-Modal Keyword & Caption Consistency Agent"]
    ])
    add_subheading(doc, "2.2 Foundational Research Literature")
    add_bullet(doc, "Kimball & Ross (2013): ", "Dimensional Star Schema modeling and Slowly Changing Dimensions (SCD Type 2) for historical analytical auditability.")
    add_bullet(doc, "Liu, Ting & Zhou (2008): ", "Isolation Forest unsupervised tree-based anomaly detection for isolating rare structural outliers.")
    add_bullet(doc, "Han, Pei & Yin (2000): ", "FP-Growth frequent pattern mining without candidate generation for discovering co-occurring fraud patterns.")
    add_bullet(doc, "C2PA & EIP-712 Standards (2021–2025): ", "Cryptographic content provenance and human-readable typed structured data signatures for verifiable digital origin.")

    # CHAPTER 3
    add_heading_block(doc, "CHAPTER 3: SOFTWARE, HARDWARE & WEB3 REQUIREMENTS")
    add_bullet(doc, "Frontend & Edge Hosting: ", "HTML5 Canvas (real-time ELA), Tailwind CSS, Chart.js, Ethers.js v6, deployed via Vercel Serverless Edge Network.")
    add_bullet(doc, "Backend & Serverless Co-Processor: ", "Node.js Serverless Functions (/api/forensics, /api/generate, /api/provenance, /api/warehouse) + Python 3.12 DWDM engine (Scikit-Learn, Pandas, NumPy, Pillow, SQLite).")
    add_bullet(doc, "Optional Live LLM Swarm: ", "xAI Grok API (grok-3-mini) and GroqCloud LPU Inference (llama-3.3-70b-versatile) with deterministic mathematical fallback.")
    add_bullet(doc, "Blockchain Layer: ", "Solidity ^0.8.20 (AegisTruthRegistry.sol), Base Sepolia Layer-2 Testnet (Chain ID: 84532), EIP-712 Typed Data, IPFS CID anchoring.")

    # CHAPTER 4
    add_heading_block(doc, "CHAPTER 4: DIMENSIONAL DATA WAREHOUSE DESIGN (DWDM)")
    add_subheading(doc, "4.1 Star Schema & SCD Type 2 Modeling")
    add_body(doc, "To support high-speed analytical queries across misinformation campaigns, AegisTruth implements a Star Schema centered around fact_news_audits, storing additive numerical telemetry (shannon_entropy, burstiness_cv, ela_tamper_score, iso_anomaly_score). Surrounding dimension tables provide descriptive context across dim_time, dim_generative_technique, dim_modality, and dim_publisher_scd2.")
    add_body(doc, "Crucially, dim_publisher_scd2 implements Slowly Changing Dimensions Type 2: when a domain such as FlashBreaking24 Blog transitions from WATCHLIST (trust_score = 62.0) to FLAGGED_DISINFO_FARM (trust_score = 18.5), the old record is closed with a valid_to date and is_current = false, while a new surrogate-keyed version row is inserted—preserving complete historical audit provenance.")
    add_figure(doc, "fig2_star_schema.png", "Figure 4.1: AegisTruth Star Schema Entity-Relationship Model with SCD Type 2 Versioning.")

    add_subheading(doc, "4.2 Multi-Dimensional OLAP Operations")
    add_body(doc, "The analytical engine executes five core OLAP operations: (1) Roll-Up aggregates daily misinformation incidents across weeks; (2) Drill-Down isolates high-risk records (risk >= 70) down to individual audit IDs; (3) Slice filters across a single modality (e.g., MULTIMODAL); (4) Dice extracts sub-cubes across Modality x Generative Technique; and (5) Pivot constructs cross-tabulated matrices of Technique vs. Modality counts.")

    # CHAPTER 5
    add_heading_block(doc, "CHAPTER 5: DATA MINING ALGORITHMS & MULTI-MODAL FORENSICS")
    add_subheading(doc, "5.1 Unsupervised Data Mining Pipeline")
    add_bullet(doc, "Isolation Forest (contamination = 0.05, n_estimators = 100): ", "Isolates anomalous multi-modal news telemetry vectors (extreme sensationalism, abnormal burstiness, elevated ELA variance) without requiring labeled zero-day attack datasets.")
    add_bullet(doc, "K-Means++ Clustering (k = 4): ", "Segments news payloads into four distinct behavioral archetypes: Grounded Editorial, Viral Clickbait Amplification, Automated GenAI Disinformation, and Multimodal Deepfake/Splice.")
    add_bullet(doc, "FP-Growth Association Rule Mining: ", "Extracts high-confidence trigger rules linking generative indicators to deception outcomes (e.g., Zero_Source_Citation + Sensational_Headline -> High_Risk_Fake_News with Confidence = 0.91, Lift = 3.82x).")
    add_figure(doc, "fig4_kmeans_clusters.png", "Figure 5.1: K-Means (k=4) Narrative Archetype Clustering over Burstiness vs. Sensationalism.")

    add_subheading(doc, "5.2 Error Level Analysis (ELA) & Cryptographic Provenance")
    add_body(doc, "In visual forensics, authentic unedited photographs compress uniformly across 8x8 JPEG DCT blocks. When an attacker splices a fabricated object or text overlay onto a compressed image, the newly pasted region exhibits significantly higher quantization error residuals when re-saved at 85% quality. AegisTruth computes this pixel residual matrix in-browser via HTML5 Canvas and via Python Pillow, amplifying differences by 15x–18x to highlight forged regions.")
    add_figure(doc, "fig5_ela_forensics.png", "Figure 5.2: Linguistic vs. Visual/Cross-Modal Risk Signatures Across Generative Techniques.")

    # CHAPTER 6
    add_heading_block(doc, "CHAPTER 6: EXPERIMENTAL RESULTS, TESTING & BENCHMARKING")
    add_body(doc, "The end-to-end AegisTruth system was verified using an automated Node.js integration test suite (8/8 test cases passed covering frontend delivery, verified on-chain matching, 1-word tampering detection, clickbait/LLM flagging, cross-modal mismatch, Red-Team generation, EIP-712 cryptographic signature verification, and all OLAP operations) alongside our Python Scikit-Learn validation script over 1,200 warehouse records.")
    add_figure(doc, "fig3_olap_benchmark.png", "Figure 6.1: OLAP Query Latency Benchmark — Normalized OLTP vs. AegisTruth Star Schema.")
    add_styled_table(doc, ["Validation Metric", "Observed Result", "Verification Scope"], [
        ["Integration Test Suite (tests/test_suite.js)", "8 / 8 Passed (100%)", "Forensics, Red-Team, EIP-712 Sign/Verify, OLAP"],
        ["Python DWDM Pipeline (n = 1,200 records)", "Silhouette Score = 0.6898", "Scikit-Learn K-Means (k=4) & Isolation Forest"],
        ["OLAP Cube Query Latency", "Sub-6 ms in-memory", "Roll-Up, Drill-Down, Slice, Dice, Pivot"],
        ["Post-Publication Tamper Detection", "100% Deterministic (1-char)", "keccak256 vs. Base Sepolia Provenance Registry"]
    ])

    # CHAPTER 7
    add_heading_block(doc, "CHAPTER 7: ETHICAL IMPLICATIONS, CONCLUSION & FUTURE WORK")
    add_body(doc, "While Generative AI offers transformative productivity in education and journalism, unchecked synthetic misinformation erodes electoral integrity, public safety, and institutional trust. AegisTruth demonstrates that combining Explainable AI forensics with decentralized cryptographic provenance provides an auditable, bias-resistant foundation for digital truth without relying on centralized censorship.")
    add_body(doc, "Future enhancements include real-time C2PA hardware camera attestation integration, audio spectrogram deepfake detection (Wav2Vec2), and automated Base Sepolia Chainlink oracle feeds for live cross-publisher verification.")

    os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Saved report DOCX to: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
