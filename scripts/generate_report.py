import json
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.opc.constants import RELATIONSHIP_TYPE

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIG_DIR = os.path.join(BASE_DIR, "docs", "figures")
LOGO_DIR = os.path.join(BASE_DIR, "assets", "logos")
OUT_DOCX = os.path.join(BASE_DIR, "docs", "AEGISTRUTH_DWDM_PROJECT_REPORT.docx")
TOC_JSON = os.path.join(BASE_DIR, "docs", "toc_pages.json")

GITHUB_URL = os.environ.get("AEGISTRUTH_GITHUB_URL", "https://github.com/JeedimetlaCharan704/aegis-truth")
VERCEL_URL = os.environ.get("AEGISTRUTH_VERCEL_URL", "https://aegistruth-protocol.vercel.app")
VERCEL_ALT_URL = "https://aegis-truth.vercel.app"

BLACK = RGBColor(0x00, 0x00, 0x00)
LINK_BLUE = RGBColor(0x05, 0x63, 0xC1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Times New Roman"


def setup_document(doc):
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK
    rPr = normal.element.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    rPr.append(rFonts)

    for sec in doc.sections:
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11.0)
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

        sectPr = sec._sectPr
        for old in sectPr.findall(qn("w:pgBorders")):
            sectPr.remove(old)
        pgBorders = parse_xml(
            f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
            '<w:top w:val="single" w:color="000000" w:sz="8" w:space="24"/>'
            '<w:left w:val="single" w:color="000000" w:sz="8" w:space="24"/>'
            '<w:bottom w:val="single" w:color="000000" w:sz="8" w:space="24"/>'
            '<w:right w:val="single" w:color="000000" w:sz="8" w:space="24"/>'
            "</w:pgBorders>"
        )
        sectPr.append(pgBorders)


def add_run(p, text, size=12, bold=False, italic=False, color=BLACK, font_name=FONT):
    r = p.add_run(text)
    r.font.name = font_name
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(attr), font_name)
    rPr.append(rFonts)
    return r


def add_hyperlink(paragraph, url, text, size=12, italic=False):
    part = paragraph.part
    r_id = part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(attr), FONT)
    rPr.append(rFonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rPr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    if italic:
        rPr.append(OxmlElement("w:i"))
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    rPr.append(sz)
    new_run.append(rPr)

    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return hyperlink


def add_dual_logos_header(doc):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    # Remove all borders on header logo table
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)

    left_cell = tbl.rows[0].cells[0]
    right_cell = tbl.rows[0].cells[1]
    left_cell.width = Inches(4.2)
    right_cell.width = Inches(2.3)

    p_l = left_cell.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.LEFT
    logo_left = os.path.join(LOGO_DIR, "slide1_logo_2.jpg")
    if os.path.exists(logo_left):
        p_l.add_run().add_picture(logo_left, width=Inches(1.65))

    p_r = right_cell.paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    logo_right = os.path.join(LOGO_DIR, "slide1_logo_1.jpg")
    if os.path.exists(logo_right):
        p_r.add_run().add_picture(logo_right, width=Inches(1.05))


def add_center_heading(doc, text, size=14, space_before=10, space_after=10):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    add_run(p, text, size=size, bold=True, color=BLACK)
    return p


def add_chapter_title(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    add_run(p, text, size=14, bold=True, color=BLACK)
    return p


def add_sub_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(5)
    add_run(p, text, size=12, bold=True, italic=True, color=BLACK)
    return p


def add_para(doc, text, justify=True, space_after=8, line_spacing=1.42, bold_prefix="", italic=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if bold_prefix:
        add_run(p, bold_prefix, size=12, bold=True, color=BLACK)
    add_run(p, text, size=12, italic=italic, color=BLACK)
    return p


def add_bullet(doc, lead, rest):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.42
    add_run(p, "• " + lead, size=12, bold=True, color=BLACK)
    add_run(p, rest, size=12, color=BLACK)
    return p


def add_mono_block(doc, lines):
    for ln in lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Inches(0.15)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.25
        add_run(p, ln, size=11.5, color=BLACK)


def add_table(doc, headers, rows, caption="", col_widths=None):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c_idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        if col_widths:
            cell.width = Inches(col_widths[c_idx])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        add_run(p, h, size=11, bold=True, color=BLACK)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            if col_widths:
                cell.width = Inches(col_widths[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.2
            add_run(p, str(val), size=10.5, bold=False, color=BLACK)
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(6)
        cap.paragraph_format.space_after = Pt(10)
        add_run(cap, caption, size=11, bold=True, italic=True, color=BLACK)
    else:
        doc.add_paragraph()


def add_fig(doc, filename, caption, width_in=5.8):
    path = os.path.join(FIG_DIR, filename)
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(4)
        p.add_run().add_picture(path, width=Inches(width_in))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(10)
        add_run(cap, caption, size=11, bold=True, italic=True, color=BLACK)


def load_toc_pages():
    defaults = {
        "DECLARATION": "2",
        "CERTIFICATE": "3",
        "ACKNOWLEDGEMENT": "4",
        "ABSTRACT": "5–6",
        "Chapter – 1": "9–13",
        "Chapter – 2": "14–20",
        "Chapter – 3": "21–32",
        "Chapter – 4": "33–38",
        "Chapter – 5": "39–45",
        "Chapter – 6": "46–47",
        "Chapter – 7": "48–50",
    }
    if os.path.exists(TOC_JSON):
        try:
            with open(TOC_JSON, "r", encoding="utf-8") as f:
                defaults.update(json.load(f))
        except Exception:
            pass
    return defaults


def build_report():
    doc = Document()
    setup_document(doc)
    toc_pages = load_toc_pages()

    # =========================================================================
    # PAGE 1: COVER PAGE (1:1 CLONE OF REFERENCE PAGE 1)
    # =========================================================================
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(10)
    p_top.paragraph_format.space_after = Pt(6)
    p_top.paragraph_format.line_spacing = 1.32
    add_run(p_top, "A\nProject report\non\n", size=14, bold=False)
    add_run(
        p_top,
        "AegisTruth: A Comprehensive Analysis of Fake News Generative Techniques via Autonomous Multi-Modal Misinformation Forensics, DWDM Mining, and On-Chain Media Provenance\n",
        size=13.5,
        bold=True,
    )

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(6)
    p_sub.paragraph_format.line_spacing = 1.32
    add_run(p_sub, "Submitted in partial fulfilment of the award of the\n", size=12)
    add_run(p_sub, "Bachelor of Technology\n", size=12, bold=True)
    add_run(p_sub, "in\n", size=12)
    add_run(p_sub, "Department of Computer Science and Engineering\n", size=12, bold=True)
    add_run(p_sub, "By\n", size=12)
    add_run(p_sub, "JEEDIMETLA CHARAN – 241U1R3026 (LG 09)\n", size=12, bold=True)
    add_run(p_sub, "RAKESH JAKKULA – 214U1R3020 (LG : 09)\n", size=12, bold=True)

    p_guide = doc.add_paragraph()
    p_guide.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_guide.paragraph_format.space_before = Pt(4)
    p_guide.paragraph_format.space_after = Pt(6)
    p_guide.paragraph_format.line_spacing = 1.3
    add_run(p_guide, "Under the esteemed guidance of\n", size=12)
    add_run(p_guide, "Prof. K. Ravikanth\n", size=12, bold=True)
    add_run(p_guide, "Assistant Professor, Dept. of CSE", size=12)

    tri_logo = os.path.join(LOGO_DIR, "slide1_logo_1.jpg")
    if os.path.exists(tri_logo):
        p_tri = doc.add_paragraph()
        p_tri.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_tri.paragraph_format.space_before = Pt(2)
        p_tri.paragraph_format.space_after = Pt(6)
        p_tri.add_run().add_picture(tri_logo, width=Inches(1.25))

    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_uni.paragraph_format.line_spacing = 1.3
    add_run(p_uni, "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (CSE-DS)\n", size=12, bold=True)
    add_run(p_uni, "SCHOOL OF ENGINEERING\n", size=12, bold=True)
    add_run(p_uni, "AURORA HIGHER EDUCATION AND RESEARCH ACADEMY\n", size=12, bold=True)
    add_run(p_uni, "(Deemed to be University)\n", size=12)
    add_run(p_uni, "Parvathapur, Uppal, Hyderabad-500 098 (2026-27)", size=12)

    doc.add_page_break()

    # =========================================================================
    # PAGE 2: DECLARATION (1:1 CLONE WITH BOTH LOGOS AT TOP)
    # =========================================================================
    add_dual_logos_header(doc)
    add_center_heading(doc, "DECLARATION", size=14, space_before=8, space_after=8)
    add_para(
        doc,
        'We hereby declare that the comprehensive course project work described in this report, entitled “AegisTruth: A Comprehensive Analysis of Fake News Generative Techniques via Autonomous Multi-Modal Misinformation Forensics, DWDM Mining, and On-Chain Media Provenance”, submitted in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering (Data Science) to Aurora Higher Education and Research Academy (Deemed to be University), is a bona fide record of original research, theoretical taxonomy formulation, and engineering development carried out by us under the esteemed guidance of Prof. K. Ravikanth, Assistant Professor, Department of Computer Science and Engineering.',
        space_after=6,
        line_spacing=1.26,
    )
    add_para(
        doc,
        "The course project work presented in this report is original and reflects our independent contributions to Fake News Generative Techniques analysis, dimensional Star Schema data warehousing, unsupervised data mining (Isolation Forest, K-Means++ clustering, and FP-Growth association rule mining), Error Level Analysis (ELA) visual forensics, and Base Sepolia cryptographic media provenance. All datasets, mathematical derivations, software libraries, and literature references utilized during this investigation have been appropriately cited and acknowledged in accordance with academic integrity and ethical research standards.",
        space_after=6,
        line_spacing=1.26,
    )
    add_para(
        doc,
        "We further declare that neither this report nor any substantial part of the underlying algorithms, architectures, and empirical findings has been previously submitted to this or any other university, college, or academic institution for the award of any degree, diploma, fellowship, or professional certification.",
        space_after=6,
        line_spacing=1.26,
    )
    p_pd = doc.add_paragraph()
    p_pd.paragraph_format.space_before = Pt(8)
    p_pd.paragraph_format.space_after = Pt(8)
    p_pd.paragraph_format.line_spacing = 1.3
    add_run(p_pd, "Place: Hyderabad\nDate: 04-12-2026", size=12)

    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.line_spacing = 1.3
    add_run(p_sig, "Signature of the Students:\n", size=12, bold=True)
    add_run(p_sig, "Jeedimetla Charan  –  241U1R3026 (LG Group: 09)\n", size=12, bold=True)
    add_run(p_sig, "Rakesh Jakkula     –  214U1R3020 (LG Group: 09)", size=12, bold=True)

    doc.add_page_break()

    # =========================================================================
    # PAGE 3: CERTIFICATE (1:1 CLONE WITH BOTH LOGOS AT TOP)
    # =========================================================================
    add_dual_logos_header(doc)
    add_center_heading(doc, "CERTIFICATE", size=14, space_before=8, space_after=8)
    add_para(
        doc,
        'This is to certify that the course project report entitled “AegisTruth: A Comprehensive Analysis of Fake News Generative Techniques via Autonomous Multi-Modal Misinformation Forensics, DWDM Mining, and On-Chain Media Provenance” is a bona fide record of work carried out by Jeedimetla Charan (Roll No: 241U1R3026) and Rakesh Jakkula (Roll No: 214U1R3020), students of III Year – II Term, Bachelor of Technology in Computer Science and Engineering (Data Science), submitted in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering during the academic year 2026–2027.',
        space_after=6,
        line_spacing=1.28,
    )
    add_para(
        doc,
        "The technical investigations, taxonomy of fake news generative techniques, dimensional Star Schema warehouse modeling, multi-dimensional OLAP operations, unsupervised anomaly detection and clustering algorithms, visual Error Level Analysis (ELA) pipelines, and Base Sepolia EIP-712 cryptographic provenance proofs described in this document have been completed under our direct supervision. The results embodied in this report have been verified, systematically tested, and found completely satisfactory for academic evaluation in the course Data Warehousing and Data Mining (DWDM).",
        space_after=6,
        line_spacing=1.28,
    )
    p_cd = doc.add_paragraph()
    p_cd.paragraph_format.space_before = Pt(8)
    p_cd.paragraph_format.space_after = Pt(10)
    p_cd.paragraph_format.line_spacing = 1.3
    add_run(p_cd, "Date: 04-12-2026\nHyderabad", size=12, bold=True)

    # 2-column borderless signature block matching Page 3
    sig_tbl = doc.add_table(rows=1, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}><w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/></w:tblBorders>'
    ))
    c0, c1 = sig_tbl.rows[0].cells[0], sig_tbl.rows[0].cells[1]
    c0.width, c1.width = Inches(3.25), Inches(3.25)
    p0 = c0.paragraphs[0]
    p0.paragraph_format.line_spacing = 1.32
    add_run(p0, "Internal Guide:\n", size=12, bold=True)
    add_run(p0, "Prof. K. Ravikanth\n", size=12, bold=True)
    add_run(p0, "Assistant Professor, Dept. of CSE\nSchool of Engineering", size=12)

    p1 = c1.paragraphs[0]
    p1.paragraph_format.line_spacing = 1.32
    add_run(p1, "Head of Department:\n", size=12, bold=True)
    add_run(p1, "Dr. Mahesh Prabhu\n", size=12, bold=True)
    add_run(p1, "Professor & Head, Dept. of CSE-DS\nSchool of Engineering", size=12)

    p_ext = doc.add_paragraph()
    p_ext.paragraph_format.space_before = Pt(20)
    add_run(p_ext, "External Examiner: ___________________________", size=12, bold=True)

    doc.add_page_break()

    # =========================================================================
    # PAGE 4: ACKNOWLEDGEMENT (1:1 CLONE)
    # =========================================================================
    add_center_heading(doc, "ACKNOWLEDGEMENT", size=14, space_before=8, space_after=14)
    add_para(
        doc,
        "First and foremost, we express our profound gratitude to our esteemed guide and course instructor, Prof. K. Ravikanth, Assistant Professor, Department of Computer Science and Engineering, for his invaluable guidance, rigorous academic direction, and continuous encouragement throughout the conception, modeling, and completion of this project. His constructive critiques and insightful suggestion to bridge our theoretical investigation of fake news generative techniques with a practical Data Warehousing, Data Mining, and Blockchain transparency system proved instrumental in architecting the AegisTruth platform.",
    )
    add_para(
        doc,
        "We extend our sincere thanks to Dr. Mahesh Prabhu, Professor and Head of Department, Department of CSE-DS, and the Dean, School of Engineering, Aurora Higher Education and Research Academy (Deemed to be University), for providing the state-of-the-art computational infrastructure, laboratory facilities, and institutional support required to conduct continuous warehouse benchmarking, machine learning clustering, and decentralized Base Sepolia testnet evaluations.",
    )
    add_para(
        doc,
        "We are also deeply thankful to all the faculty members of the Department of Computer Science and Engineering and the Department of Data Science for their technical advice, academic discussions, and moral support throughout our undergraduate coursework. We extend our appreciation to the laboratory technical staff who assisted in maintaining reliable network connectivity and computational hardware environments.",
    )
    add_para(
        doc,
        "Finally, we express our heartfelt appreciation to our parents, family members, and friends in Learning Group LG09 for their unfailing encouragement, constant understanding, patience, and moral support throughout our academic endeavors. Their confidence in our abilities has been our greatest source of inspiration.",
    )
    p_ack_sig = doc.add_paragraph()
    p_ack_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_ack_sig.paragraph_format.space_before = Pt(24)
    p_ack_sig.paragraph_format.line_spacing = 1.4
    add_run(p_ack_sig, "Jeedimetla Charan (241U1R3026)\nRakesh Jakkula (214U1R3020)\nIII Year – II Term, CSE-DS", size=12, bold=True)

    doc.add_page_break()

    # =========================================================================
    # PAGES 5-6: ABSTRACT & KEYWORDS (1:1 CLONE)
    # =========================================================================
    add_center_heading(doc, "ABSTRACT", size=14, space_before=6, space_after=12)
    add_para(
        doc,
        "The rapid growth of digital technology, social media platforms, and Artificial Intelligence (AI) has significantly transformed the way information is created, shared, and consumed globally. Although these technologies provide instantaneous access to information, they have also dramatically accelerated the spread of fake news and misleading content across the internet. Fake news refers to false, fabricated, or manipulated information presented as genuine journalism with the intention of misleading audiences, influencing public opinions, creating civic confusion, or spreading systemic disinformation. The proliferation of Artificial Intelligence (AI), Machine Learning (ML), and Generative AI—spanning Large Language Models (LLMs), Generative Adversarial Networks (GANs), diffusion image synthesis, and deepfakes—has made it effortless to generate realistic-looking news articles, synthetic imagery, cloned voices, and out-of-context media that ordinary users cannot distinguish from authentic journalism.",
    )
    add_para(
        doc,
        "Traditional fact-checking pipelines and existing automated detectors suffer from three severe architectural bottlenecks: First, reactive text classifiers continuously lag behind evolving LLM style-mimicry and subtle entity mutations; Second, standard normalized On-Line Transaction Processing (OLTP) databases stall when executing multi-dimensional analytical queries across thousands of suspicious narratives and historical publisher reputation shifts; Third, centralized fact-checking labels lack cryptographic origin provenance, creating opacity and vulnerability to silent tampering or the 'Liar's Dividend.'",
    )
    add_para(
        doc,
        'This project, "A Comprehensive Analysis of Fake News Generative Techniques," bridges theoretical misinformation analysis with an end-to-end engineering system named AegisTruth: an Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol. AegisTruth integrates a Red-Team Generative Threat Lab demonstrating four deceptive synthesis techniques (LLM authoritative style-mimicry, sensational emotional framing, minimal-edit entity tampering, and out-of-context recaptioning) alongside an Autonomous Multi-Modal Forensics Swarm computing Shannon token entropy, sentence-length burstiness (CV), Type-Token Ratio, HTML5 Canvas & Pillow Error Level Analysis (ELA) 15x pixel residual heatmaps, cross-modal caption consistency, and optional xAI Grok / GroqCloud LLM reasoning.',
    )
    add_para(
        doc,
        "At its analytical core, AegisTruth implements a Data Warehousing and Data Mining (DWDM) engine structured as a Kimball Star Schema (fact_news_audits joined with dim_time, dim_generative_technique, dim_modality, and Slowly Changing Dimensions Type 2 in dim_publisher_scd2). An in-memory OLAP engine executes Roll-Up, Drill-Down, Slice, Dice, and Pivot operations in 1.36 ms to 5.6 ms, while three unsupervised Data Mining algorithms—Isolation Forest (contamination=0.05), K-Means++ clustering (k=4, Silhouette Score = 0.6898), and FP-Growth association rule mining (Lift up to 4.15x)—isolate emerging disinformation campaigns. Finally, canonical keccak256 content fingerprints and EIP-712 publisher signatures are anchored onto Base Sepolia (AegisTruthRegistry.sol), guaranteeing 100% deterministic detection of post-publication 1-word tampering. The complete full-stack platform is tested (8/8 integration tests passed) and live on Vercel.",
    )
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(6)
    p_kw.paragraph_format.line_spacing = 1.4
    add_run(p_kw, "Keywords\n", size=12, bold=True)
    add_run(
        p_kw,
        "Fake News Generation, Generative AI, Large Language Models (LLMs), Generative Adversarial Networks (GANs), Deepfake Forensics, Error Level Analysis (ELA), Dimensional Data Warehouse (Star Schema), Slowly Changing Dimensions (SCD Type 2), OLAP Cube, Isolation Forest, K-Means Clustering, FP-Growth, Blockchain Provenance, Base Sepolia, EIP-712 Signing.",
        size=12,
        italic=True,
    )

    doc.add_page_break()

    # =========================================================================
    # PAGES 7-8: TABLE OF CONTENTS (1:1 CLONE OF REFERENCE TABLE OF CONTENTS)
    # =========================================================================
    add_center_heading(doc, "TABLE OF CONTENTS", size=14, space_before=6, space_after=12)
    toc_rows = [
        ["1.", "DECLARATION", toc_pages["DECLARATION"]],
        ["2.", "CERTIFICATE", toc_pages["CERTIFICATE"]],
        ["3.", "ACKNOWLEDGEMENT", toc_pages["ACKNOWLEDGEMENT"]],
        ["4.", "ABSTRACT", toc_pages["ABSTRACT"]],
        ["5.", "Chapter – 1: Precedent Study\n   1.1 Introduction to the Project\n   1.2 Background Study\n   1.3 Motivation to the Project\n   1.4 Software Development Life Cycle (SDLC) Applied", toc_pages["Chapter – 1"]],
        ["6.", "Chapter – 2: Literature Survey\n   2.1 Survey of Six Major Research Articles\n   2.2 Comparison Table of Literature Articles vs. AegisTruth\n   2.3 Observations from Comparison\n   2.4 Drawbacks of Existing Approaches\n   2.5 Advantages of Proposed Course Project", toc_pages["Chapter – 2"]],
        ["7.", "Chapter – 3: Project Design\n   3.1 Architecture Components\n   3.2 High-Level Architecture Diagram\n   3.3 Multi-Modal Forensics & DWDM Mathematical Model\n   3.4 Algorithms Employed (Algorithms 1 to 8)\n   3.5 Flowchart Incorporated & Explanation\n   3.6 UML Use Case Diagram\n   3.7 UML Class Diagram\n   3.8 UML Sequence Diagrams (Verification & Tamper Defense)\n   3.9 UML Component Architecture Diagram", toc_pages["Chapter – 3"]],
        ["8.", "Chapter – 4: Project Implementation\n   4.1 Introduction to Implementation Phase\n   4.2 Development Environment and Tools\n   4.3 Implementation Strategy\n   4.4 Module-Wise Implementation\n   4.5 Frontend Implementation\n   4.6 Data Storage and Data Handling\n   4.7 Security Measures Implemented\n   4.8 Error Handling and Validation\n   4.9 Execution and Deployment Workflow", toc_pages["Chapter – 4"]],
        ["9.", "Chapter – 5: Experimental Results and Discussions\n   5.1 Valid Result Description & Test Cases Table\n   5.2 Screenshots of Valid Operations & Dashboard\n   5.3 Observations on Valid Operations\n   5.4 Invalid Result Description & Attack Test Cases Table\n   5.5 Screenshots of Invalid Operations & Defense Telemetry\n   5.6 Observations on Invalid Operations\n   5.7 Overall Discussion Key Points\n   5.8 Limitations & Future Improvements", toc_pages["Chapter – 5"]],
        ["10.", "Chapter – 6: Conclusion and Future Enhancements\n   6.1 Conclusion\n   6.2 Key Achievements\n   6.3 Future Enhancements Description\n   6.4 Proposed Future Enhancements", toc_pages["Chapter – 6"]],
        ["11.", "Chapter – 7: Bibliography\n   7.1 Reference Books\n   7.2 Reference Papers\n   7.3 Reference Websites", toc_pages["Chapter – 7"]],
    ]
    add_table(doc, ["S. No.", "Contents", "Page No."], toc_rows, col_widths=[0.8, 4.6, 1.1])

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 1: PRECEDENT STUDY
    # =========================================================================
    add_chapter_title(doc, "Chapter – 1: Precedent Study")
    add_sub_heading(doc, "1.1 Introduction to the Project")
    add_para(
        doc,
        "The global information ecosystem has undergone an irreversible structural transformation over the past two decades. Traditional print journalism and editorial broadcasting—once characterized by multi-stage verification desks, institutional accountability, and physical publishing bottlenecks—have been largely displaced by high-velocity digital social media platforms, algorithmic content feeds, and instant messaging networks. While digital democratization enables rapid global knowledge exchange, it simultaneously removes verification friction, allowing fabricated narratives, manipulated multimedia, and coordinated disinformation campaigns to reach millions of readers before fact-checkers can react.",
    )
    add_para(
        doc,
        "Fake news encompasses false, fabricated, or deceptively recontextualized information packaged to resemble authentic journalism in order to manipulate public sentiment, distort democratic elections, trigger financial market panics, or erode trust in scientific and civic institutions. Prior empirical investigations demonstrate that false news narratives diffuse six times faster than verified truth across social networks because sensational headlines deliberately stimulate human cognitive biases such as fear, outrage, and novelty-seeking. With the advent of Generative AI—most notably Transformer-based Large Language Models (LLMs), Generative Adversarial Networks (GANs), diffusion image generators, and neural voice cloning—malicious actors can now synthesize thousands of grammatically fluent, contextually coherent fake articles and photorealistic media assets at virtually zero marginal cost.",
    )
    add_para(
        doc,
        "AegisTruth is engineered to resolve this crisis by unifying deep academic analysis of fake news generative techniques with an operational Data Warehousing and Data Mining (DWDM) intelligence engine and a decentralized Blockchain media provenance layer. Rather than treating fake news detection as a fragile, opaque single-model classification problem, AegisTruth pairs an interactive Red-Team Generative Threat Lab with a Multi-Modal Forensics Swarm (stylometric entropy, sentence burstiness, HTML5/PIL Error Level Analysis pixel heatmaps, and cross-modal consistency), stores all forensic audit telemetry in a Kimball Star Schema with Slowly Changing Dimensions (SCD Type 2), discovers structural attack patterns via Isolation Forest, K-Means++, and FP-Growth mining, and anchors immutable keccak256 and EIP-712 provenance records on the Base Sepolia Layer-2 blockchain.",
    )

    add_sub_heading(doc, "1.2 Background Study")
    add_para(
        doc,
        "The historical progression of synthetic misinformation and defensive verification can be categorized into three distinct technological epochs: First-Generation Manual Fabrication, Second-Generation Heuristic & Supervised ML Classifiers, and Third-Generation Multi-Modal Agentic Forensics with Cryptographic Provenance.",
    )
    add_para(
        doc,
        "First-Generation Fake News relied predominantly on human-authored clickbait blogs, partisan rumor mills, and manual photo splicing. These early fabrications routinely exhibited surface-level linguistic defects—spelling mistakes, broken grammar, excessive capitalization, and repetitive phrasing—allowing simple keyword blacklists, Naive Bayes spam filters, and rule-based heuristics to achieve reasonable detection accuracy. However, manual fact-checking organizations maintained isolated relational On-Line Transaction Processing (OLTP) databases optimized solely for storing individual fact-check articles, rendering them incapable of mining cross-campaign structural correlations across tens of thousands of domains.",
    )
    add_para(
        doc,
        "Second-Generation Automated Detectors introduced TF-IDF vectors, Support Vector Machines, and fine-tuned Transformer classifiers (such as BERT and RoBERTa) trained on labeled benchmark datasets. While effective against older static corpora, supervised classifiers suffer from severe generalization decay when confronted with modern LLMs (GPT, Grok, Llama) that mimic authoritative Reuters or BBC prose without grammatical errors. Worse still, subtle 'minimal-edit entity tampering'—where an adversary takes an authentic news report and alters just two numbers, dates, or policy verbs—preserves over 95% semantic similarity, causing black-box NLP classifiers to misclassify fabricated mutations as authentic. Simultaneously, pixel-only deepfake detectors completely fail against 'out-of-context recaptioning,' where an authentic historical photograph is reposted with a false modern crisis caption.",
    )
    add_para(
        doc,
        "Furthermore, centralized fact-checking databases suffer from an acute transparency and analytical bottleneck. Querying multi-year publisher reputation shifts or multi-modal deception matrices inside normalized 3NF OLTP tables incurs severe join latency (140–268 ms+ even on modest datasets), while centralized moderation flags remain vulnerable to silent administrative alteration. AegisTruth overcomes these limitations through Third-Generation DWDM + Blockchain architecture: separating high-speed columnar OLAP analytical warehousing and unsupervised data mining from deterministic on-chain cryptographic provenance verification.",
    )

    add_sub_heading(doc, "1.3 Motivation to the Project")
    add_para(
        doc,
        "The primary catalyst for developing AegisTruth is the escalating real-world harm inflicted by AI-accelerated disinformation across public health, electoral integrity, and decentralized financial markets. In financial ecosystems alone, single fabricated social media announcements regarding regulatory bans or bank insolvencies have triggered hundreds of millions of dollars in panic liquidations within minutes—long before manual editorial corrections or traditional fact-checks can propagate.",
    )
    add_para(
        doc,
        "Equally critical is the emergence of the 'Liar's Dividend'—a sociological phenomenon wherein bad actors exploit public awareness of deepfakes and generative AI to falsely dismiss genuine, inconvenient photographic or documentary evidence as 'AI-generated.' Without a mathematically verifiable, publicly auditable chain of origin linking authentic journalism back to cryptographically signed newsroom keys, citizens cannot distinguish genuine reporting from synthetic fabrication.",
    )
    add_para(
        doc,
        "To build a trustworthy digital information layer, a defense architecture must satisfy four non-negotiable engineering requirements: First, it must systematically demonstrate and benchmark the underlying generative techniques so analysts understand attack mechanics; Second, it must fuse multi-modal forensics (stylometry, visual JPEG Error Level Analysis, and cross-modal alignment) rather than relying on fragile single-signal heuristics; Third, it must warehouse historical audit telemetry inside a Star Schema supporting sub-6ms OLAP exploration and unsupervised pattern discovery; Fourth, it must anchor content fingerprints and audit proofs onto an immutable public ledger (Base Sepolia) using human-readable EIP-712 typed signatures.",
    )

    add_sub_heading(doc, "1.4 Software Development Life Cycle (SDLC) Applied")
    add_para(
        doc,
        "To construct a reliable, modular academic and production platform, the engineering of AegisTruth followed a structured five-phase Software Development Life Cycle (SDLC) tailored for Data Warehousing, Multi-Modal AI, and Web3 Smart Contract systems:",
    )
    add_para(
        doc,
        "1. Requirement Analysis & Generative Taxonomy Modeling: The initial phase cataloged traditional and Generative AI misinformation techniques—specifically LLM style-mimicry, clickbait emotional framing, entity tampering, JPEG pixel splicing, and out-of-context recaptioning—while defining quantitative DWDM warehouse specifications (Star Schema, SCD Type 2, sub-6ms OLAP latency, Isolation Forest, K-Means++, and FP-Growth metrics).",
    )
    add_para(
        doc,
        "2. System Architectural & Dimensional Schema Design: The architectural blueprint decoupled the Red-Team Simulation API, Multi-Modal Forensics Swarm, DWDM Analytical Cube, and Base Sepolia Solidity Registry. In this phase, fact_news_audits was designed alongside four conformed dimension tables (dim_time, dim_generative_technique, dim_modality, dim_publisher_scd2), and the mathematical specifications for Shannon entropy, burstiness CV, Canvas ELA residuals, and EIP-712 typed data domains were finalized.",
    )
    add_para(
        doc,
        "3. Concurrent Multi-Stack Implementation: Development proceeded across three synchronized engineering tracks: the Node.js 24 Serverless Edge APIs (/api/forensics, /api/generate, /api/provenance, /api/warehouse) with Ethers.js v6; the Python 3.12 DWDM & Scikit-Learn data mining co-processor (warehouse_mining.py) over 1,200 audit records; the Solidity ^0.8.20 smart contract (AegisTruthRegistry.sol); and the minimal editorial widescreen frontend using Tailwind CSS, HTML5 Canvas, and Chart.js.",
    )
    add_para(
        doc,
        "4. Integration Verification, Tamper Fuzzing & ML Validation: Comprehensive automated verification was conducted via tests/test_suite.js (8/8 integration test cases passing, including random ECDSA wallet EIP-712 signing and 1-word tamper rejection) alongside Python Scikit-Learn validation confirming a K-Means (k=4) Silhouette Score of 0.6898 and SQLite OLAP Roll-Up execution in 1.36 ms.",
    )
    add_para(
        doc,
        "5. Production Deployment & Academic Packaging: The verified application was pushed to GitHub and deployed to Vercel Edge (live at https://aegistruth-protocol.vercel.app and https://aegis-truth.vercel.app), supporting live HTTP 200 public endpoints and optional xAI Grok / GroqCloud multi-agent LLM inference.",
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 2: LITERATURE SURVEY (1:1 CLONE OF REFERENCE CHAPTER 2)
    # =========================================================================
    add_chapter_title(doc, "Chapter – 2: Literature Survey")
    add_sub_heading(doc, "2.1 Survey of Six Major Research Articles")
    add_para(
        doc,
        "To establish a rigorous theoretical and empirical foundation for analyzing fake news generative techniques and designing AegisTruth, this investigation conducted an exhaustive review of peer-reviewed academic literature spanning misinformation diffusion science, data mining, generative adversarial synthesis, zero-shot LLM forensics, and dimensional warehousing. Six seminal research articles were critically examined:",
    )

    articles = [
        (
            "2.1.1 Article 1: The Spread of True and False News Online",
            "Vosoughi, S., Roy, D., and Aral, S. (2018). Science, Vol. 359, Issue 6380, pp. 1146–1151.",
            "https://doi.org/10.1126/science.aap9559",
            "The authors conducted a large-scale longitudinal empirical investigation tracking approximately 126,000 rumor cascades shared by ~3 million users on Twitter between 2006 and 2017, verified against six independent fact-checking organizations.",
            "Falsehood diffused significantly farther, faster, deeper, and more broadly than the truth across every category of information—especially political and financial news—reaching 1,500 people six times faster than true stories. Novelty and emotional arousal (fear, disgust, surprise) were identified as the primary psychological drivers.",
            "The study focused purely on macro-level statistical diffusion topology rather than proposing automated content forensics, dimensional data warehouse schemas, or cryptographic origin provenance protocols to mitigate viral misinformation in real time."
        ),
        (
            "2.1.2 Article 2: Fake News Detection on Social Media: A Data Mining Perspective",
            "Shu, K., Sliva, A., Wang, S., Tang, J., and Liu, H. (2017). ACM SIGKDD Explorations Newsletter, Vol. 19, No. 1, pp. 22–36.",
            "https://doi.org/10.1145/3137597.3137600",
            "The authors formalized fake news detection through a comprehensive data mining taxonomy, categorizing extraction features across psychological confirmation bias, linguistic writing style, visual cues, and social propagation network graphs.",
            "Combining auxiliary social context and multi-dimensional behavioral features substantially improved classification accuracy compared to isolated bag-of-words text classifiers, proving that misinformation leaves multi-signal footprints across modalities.",
            "The survey pre-dated modern Transformer LLMs (such as GPT-4 and Grok) and diffusion generators, and did not integrate dimensional OLAP warehousing (Star Schema / SCD Type 2) or blockchain tamper-evident audit trails."
        ),
        (
            "2.1.3 Article 3: Generative Adversarial Nets (Foundations of Synthetic Media)",
            "Goodfellow, I., Pouget-Abadie, J., Mirza, M., Xu, B., Warde-Farley, D., Ozair, S., Courville, A., and Bengio, Y. (2014). Advances in Neural Information Processing Systems (NeurIPS), Vol. 27.",
            "https://doi.org/10.48550/arXiv.1406.2661",
            "The authors introduced an adversarial minimax game framework training a generative neural network G simultaneously against a discriminative network D to approximate complex high-dimensional data distributions without explicit Markov chains.",
            "Adversarial training enabled synthetic generation of photorealistic imagery and realistic synthetic profiles (later powering StyleGAN fake journalist personas and deepfake media), demonstrating that generators can systematically learn to fool static discriminators.",
            "While establishing the mathematical engine behind synthetic fake media, the framework addresses synthesis rather than defensive visual forensics (such as Error Level Analysis residual heatmaps) or cryptographic content authentication."
        ),
        (
            "2.1.4 Article 4: DetectGPT: Zero-Shot Machine-Generated Text Detection using Probability Curvature",
            "Mitchell, E., Lee, Y., Khazatsky, A., Manning, C. D., and Finn, C. (2023). Proceedings of the 40th International Conference on Machine Learning (ICML 2023), PMLR 202.",
            "https://doi.org/10.48550/arXiv.2301.11305",
            "The authors investigated statistical signatures of LLM-generated prose by evaluating log-probability curvature under minor local perturbations, leveraging token predictability and uniformity characteristics without requiring supervised fine-tuning.",
            "Machine-generated articles consistently occupy negative curvature regions of log-probability distributions and exhibit significantly lower variance in token predictability and sentence rhythm than human-authored journalism, achieving up to 0.95 AUROC on zero-shot LLM detection.",
            "Perturbation-based log-probability evaluation requires expensive repeated forward passes through white-box language models, making it too slow for lightweight edge serverless terminals and ineffective against human-edited minimal entity tampering."
        ),
        (
            "2.1.5 Article 5: Isolation Forest (Unsupervised Outlier Isolation)",
            "Liu, F. T., Ting, K. M., and Zhou, Z.-H. (2008). Proceedings of the 8th IEEE International Conference on Data Mining (ICDM 2008), Pisa, Italy, pp. 413–422.",
            "https://doi.org/10.1109/ICDM.2008.17",
            "The authors pioneered an unsupervised tree-based anomaly detection ensemble that explicitly isolates outliers using random feature splits rather than profiling dense normal clusters via expensive O(n^2) distance calculations.",
            "Anomalies are 'few and different,' yielding dramatically shorter average path lengths E(h(x)) near the root of Isolation Trees while executing in linear time O(t * n * log psi) with minimal memory overhead.",
            "The original algorithm operates solely on generic tabular numerical vectors and requires domain-specific multi-modal feature engineering (entropy, burstiness, ELA variance, grounding) and dimensional warehouse integration to flag fake news campaigns."
        ),
        (
            "2.1.6 Article 6: Mining Frequent Patterns without Candidate Generation (FP-Growth)",
            "Han, J., Pei, J., and Yin, Y. (2000). Proceedings of the 2000 ACM SIGMOD International Conference on Management of Data, Dallas, TX, pp. 1–12.",
            "https://doi.org/10.1145/342009.335372",
            "The authors designed a compressed prefix-tree structure (FP-Tree) combined with pattern-fragment growth mining to discover frequent co-occurring itemsets without generating exponential Apriori candidate sets.",
            "FP-Growth achieved over an order-of-magnitude speedup compared to Apriori across dense transactional datasets while extracting high-confidence association rules quantified by Support, Confidence, and Lift.",
            "Classical FP-Growth discovers static co-occurrence rules in market baskets but has rarely been combined with multi-modal misinformation forensics, SCD Type 2 publisher tracking, and immutable blockchain verification."
        ),
    ]

    for heading, authors, link, meth, find, lim in articles:
        add_sub_heading(doc, heading)
        p_au = doc.add_paragraph()
        p_au.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_au.paragraph_format.space_after = Pt(4)
        p_au.paragraph_format.line_spacing = 1.35
        add_run(p_au, "Authors & Publication: ", size=12, bold=True)
        add_run(p_au, authors, size=12, italic=True)

        p_lnk = doc.add_paragraph()
        p_lnk.paragraph_format.space_after = Pt(6)
        add_run(p_lnk, "Source / Link: ", size=12, bold=True)
        add_hyperlink(p_lnk, link, link, size=12)

        add_para(doc, meth, bold_prefix="Methodology: ", space_after=5)
        add_para(doc, find, bold_prefix="Key Findings: ", space_after=5)
        add_para(doc, lim, bold_prefix="Limitations: ", space_after=8)

    add_sub_heading(doc, "2.2 Comparison Table of Literature Articles vs. AegisTruth")
    add_para(
        doc,
        "Table 2.1 presents a comprehensive comparative evaluation of the six surveyed research articles against the proposed AegisTruth platform, highlighting methodologies, key findings, limitations, and the exact architectural solutions implemented in this DWDM project.",
    )
    add_table(
        doc,
        ["Author & Year", "Title & Publication", "Proposed Methodology", "Key Findings", "Limitations", "How AegisTruth Resolves It"],
        [
            ["Vosoughi et al. (2018)", "Spread of True & False News (Science)", "Longitudinal cascade analysis of 126k rumors", "Falsehoods spread 6x faster due to novelty & emotion", "No automated forensics, DWDM cube, or provenance", "Quantifies sensational triggers & anchors verified news on-chain"],
            ["Shu et al. (2017)", "Fake News: Data Mining Perspective (SIGKDD)", "Multi-feature psychological & social mining taxonomy", "Multi-signal fusion beats isolated word filters", "Pre-dates modern LLMs & lacks SCD2 warehouse", "Implements Star Schema + SCD2 + K-Means + FP-Growth mining"],
            ["Goodfellow et al. (2014)", "Generative Adversarial Nets (NeurIPS)", "Minimax Generator vs. Discriminator training", "Enables photorealistic synthetic fake media", "Focuses on synthesis, not pixel-level forensics", "Deploys 15x Canvas & PIL Error Level Analysis (ELA) heatmaps"],
            ["Mitchell et al. (2023)", "DetectGPT Probability Curvature (ICML)", "Zero-shot LLM text curvature perturbations", "Exposes uniform predictability of LLM prose", "High compute cost; fails on 1-word entity edits", "Fast edge entropy/burstiness + keccak256 hash tamper checks"],
            ["Liu et al. (2008)", "Isolation Forest (IEEE ICDM)", "Random split tree isolation in O(t*n*log psi)", "Isolates zero-day outliers without labels", "Requires domain-specific multi-modal vectors", "Feeds 5D forensic telemetry vectors into 100-tree Isolation Forest"],
            ["Han et al. (2000)", "FP-Growth Pattern Mining (ACM SIGMOD)", "Compressed FP-Tree rule mining without candidates", "Rapid extraction of Support, Confidence & Lift", "Not paired with AI forensics or Web3 audit logs", "Extracts Lift 4.15x deception rules & logs audits on Base Sepolia"],
        ],
        caption="Table 2.1: Comprehensive Comparative Analysis of Surveyed Literature vs. AegisTruth Architecture.",
    )

    add_sub_heading(doc, "2.3 Observations from Comparison")
    add_para(
        doc,
        "A holistic synthesis of the surveyed literature reveals three foundational insights that directly shape the architecture of AegisTruth:",
    )
    add_para(
        doc,
        "1. Insufficiency of Isolated Text Classifiers: As demonstrated by Vosoughi et al. (2018) and Shu et al. (2017), fake news exploits both emotional human psychology and cross-modal media cues. While Mitchell et al. (2023) show that LLM prose exhibits detectable statistical uniformity, a minimal 1-word factual mutation inside a genuine article preserves statistical naturalness—proving that probabilistic AI forensics must be paired with deterministic cryptographic hashing.",
    )
    add_para(
        doc,
        "2. Imperative for Dimensional Warehousing & Pattern Mining: Analyzing misinformation campaigns across time, publishers, modalities, and generative techniques requires a Kimball Star Schema coupled with Slowly Changing Dimensions (SCD Type 2). Applying Isolation Forest (Liu et al., 2008) and FP-Growth (Han et al., 2000) over a dimensional warehouse transforms isolated detections into auditable, explainable campaign intelligence.",
    )
    add_para(
        doc,
        "3. Cryptographic Provenance Eliminates Centralized Opacity: Centralized fact-checking tables cannot prove whether an article was altered after publication or unfairly flagged. Anchoring keccak256 fingerprints and EIP-712 publisher signatures onto Base Sepolia solves both post-publication tampering and centralized censorship.",
    )

    add_sub_heading(doc, "2.4 Drawbacks of Existing Approaches")
    add_bullet(doc, "Reactive Arms Race Against Generative AI: ", "Static supervised classifiers degrade rapidly as newer LLMs (Grok, GPT, Llama) and diffusion models refine stylistic mimicry.")
    add_bullet(doc, "Blindness to Minimal-Edit Tampering & Out-of-Context Media: ", "Altering a single date or pairing a real 2019 flood photograph with a fake 2026 headline deceives text-only and image-only detectors alike.")
    add_bullet(doc, "OLTP Analytical Bottlenecks: ", "Normalized row-oriented databases stall on multi-dimensional Roll-Up, Slice, Dice, and Pivot queries across historical publisher records.")
    add_bullet(doc, "Opaque Black-Box Verdicts & No Provenance Audit Trail: ", "Conventional detectors emit unverified scores without Explainable AI phrase highlighting, visual residual maps, or tamper-proof blockchain records.")

    add_sub_heading(doc, "2.5 Advantages of Proposed Course Project")
    add_bullet(doc, "Dual Red-Team & Blue-Team Architecture: ", "Interactively demonstrates four fake news generative techniques from the academic syllabus and verifies them live against multi-modal defense agents.")
    add_bullet(doc, "Sub-6ms Star Schema OLAP & SCD Type 2 Provenance: ", "Tracks historical publisher trust degradation cleanly without overwriting prior audit versions.")
    add_bullet(doc, "Tri-Modal Unsupervised Data Mining: ", "Combines Isolation Forest (60 outliers in 184.29 ms), K-Means++ (k=4, Silhouette = 0.6898), and FP-Growth (Lift up to 4.15x).")
    add_bullet(doc, "Real-Time Client-Side Visual Error Level Analysis (ELA): ", "Computes 15x amplified JPEG compression residual heatmaps directly in the browser via HTML5 Canvas.")
    add_bullet(doc, "Deterministic Base Sepolia EIP-712 Transparency: ", "Anchors canonical keccak256 fingerprints on-chain, catching even 1-character post-publication edits deterministically.")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 3: PROJECT DESIGN (1:1 CLONE OF REFERENCE CHAPTER 3)
    # =========================================================================
    add_chapter_title(doc, "Chapter – 3: Project Design")
    add_sub_heading(doc, "3.1 Architecture Components")
    add_para(
        doc,
        "The architectural framework of AegisTruth is engineered as a decoupled, four-tier multi-agent forensics, DWDM analytical, and blockchain provenance protocol interfacing with Base Sepolia (Chain ID: 84532). The architecture comprises six specialized functional components:",
    )
    add_para(doc, "1. Red-Team Generative Threat Simulator (/api/generate): An educational attack synthesis module demonstrating four fake news generative techniques—LLM Authoritative Style-Mimicry, Sensational Clickbait Framing, Minimal-Edit Entity Tampering, and Out-of-Context Multimodal Recaptioning—using xAI Grok / GroqCloud inference or deterministic transformation templates.")
    add_para(doc, "2. Multi-Modal Forensics Swarm (/api/forensics & Canvas ELA): A four-agent analytical co-processor comprising ProvenanceVerifierAgent, LinguisticForensicsAgent (Shannon entropy, burstiness CV, TTR, XAI trigger spans), VisualELAForensicsAgent (HTML5 Canvas & Pillow 15x JPEG residual heatmaps), and DataMiningAnomalyAgent.")
    add_para(doc, "3. Dimensional Star Schema & OLAP Engine (/api/warehouse & warehouse_mining.py): Stores audit facts in fact_news_audits joined with dim_time, dim_generative_technique, dim_modality, and SCD Type 2 dim_publisher_scd2, supporting Roll-Up, Drill-Down, Slice, Dice, and Pivot operations.")
    add_para(doc, "4. Unsupervised Data Mining Suite (Scikit-Learn & FP-Growth): Executes 100-tree Isolation Forest outlier isolation, K-Means++ (k=4) narrative clustering, and FP-Growth frequent trigger association rule mining.")
    add_para(doc, "5. Cryptographic EIP-712 Attestor (/api/provenance & Ethers.js v6): Generates canonical keccak256 content hashes, builds structured EIP-712 typed data domains, and recovers/verifies ECDSA publisher signatures.")
    add_para(doc, "6. On-Chain Smart Contract Registry (AegisTruthRegistry.sol): A Solidity ^0.8.20 smart contract on Base Sepolia enforcing duplicate-anchor prevention, publisher verification registries, and immutable forensic audit logging.")

    add_sub_heading(doc, "3.2 High-Level Architecture Diagram")
    add_para(doc, "Figure 3.1 illustrates the end-to-end architectural interaction across the Minimal Editorial Web Terminal, Multi-Agent Forensics & DWDM Engine, and Base Sepolia Blockchain Provenance Layer.")
    add_fig(doc, "fig3_1_arch.png", "Figure 3.1: High-Level System Architecture of AegisTruth.")

    add_sub_heading(doc, "3.3 Multi-Modal Forensics & DWDM Mathematical Model")
    add_para(doc, "Figure 3.2 depicts the vertical multi-stage data flow from raw multi-modal ingestion through stylometric/ELA feature extraction, Star Schema dimensional loading, and unsupervised data mining to verifiable EIP-712 settlement.")
    add_fig(doc, "fig3_2_dl_dwdm_model.png", "Figure 3.2: Multi-Modal Forensics & Unsupervised DWDM Pipeline Architecture.")

    add_para(doc, "Mathematical Formulations:", bold_prefix="")
    add_para(doc, "1. Stylometric Shannon Entropy & Sentence Burstiness (CV): For token probability distribution p(w_i) across total words N and sentence word counts L = {l_1, ..., l_m}:", space_after=4)
    add_mono_block(doc, [
        "Shannon Entropy:  H(X) = - sum_{i=1}^{V} p(w_i) * log2(p(w_i))",
        "Type-Token Ratio: TTR = |Unique Tokens V| / |Total Tokens N|",
        "Burstiness (CV):  CV = sqrt( (1/m) * sum_{j=1}^{m} (l_j - mean(L))^2 ) / mean(L)",
    ])
    add_para(doc, "2. Isolation Forest Anomaly Score: For an ensemble of t = 100 Isolation Trees over normalized 5D vector x = [entropy, burstiness, sensational, ela_score, grounding] across n = 1,200 warehouse audits:", space_after=4)
    add_mono_block(doc, [
        "Path Normalization: c(n) = 2 * H(n - 1) - (2 * (n - 1) / n)",
        "Anomaly Score:      s(x, n) = 2^( - E(h(x)) / c(n) )   [s -> 1.0 indicates extreme outlier]",
    ])
    add_para(doc, "3. K-Means++ Silhouette Coefficient & FP-Growth Association Metrics:", space_after=4)
    add_mono_block(doc, [
        "Silhouette Score:   s(i) = ( b(i) - a(i) ) / max( a(i), b(i) )   [Achieved: 0.6898 for k=4]",
        "FP-Growth Support:  Supp(A -> B) = P(A union B)",
        "FP-Growth Lift:     Lift(A -> B) = P(A union B) / ( P(A) * P(B) )   [Achieved: up to 4.15x]",
    ])
    add_para(doc, "4. JPEG Error Level Analysis (ELA) Residual Magnitude: Re-saving candidate image I at JPEG quality Q = 85% yields compressed image I_Q; pixel-level tampering intensity is amplified by alpha = 15x–18x:", space_after=4)
    add_mono_block(doc, [
        "ELA Residual:       E(x, y) = min(255, alpha * | I(x, y) - I_Q(x, y) |)",
        "Tamper Risk Score:  R_ELA = min(98, max(8, round( 6.5 * std(E) )))",
    ])

    add_sub_heading(doc, "3.4 Algorithms Employed (Algorithms 1 to 8)")
    add_para(doc, "The autonomous operation of AegisTruth is governed by eight formal algorithms spanning dimensional warehousing, data mining, multi-modal forensics, and cryptographic provenance verification.")

    algos = [
        ("Algorithm 1: Dimensional Star Schema ETL & SCD Type 2 Publisher Versioning",
         "Input: Audited news telemetry vector T, publisher metadata P(pub_id, tier, trust_score).\nOutput: Atomic row inserted into fact_news_audits and versioned row in dim_publisher_scd2.",
         [
             "1. Normalize timestamp into date, day_name, and week_num in dim_time.",
             "2. Resolve surrogate keys time_sk, tech_sk, and mod_sk.",
             "3. Query active row in dim_publisher_scd2 WHERE pub_id = P.pub_id AND is_current = TRUE.",
             "4. If P.tier != current.tier: close old row (valid_to = today - 1, is_current = FALSE) and insert new surrogate key row (valid_from = today, valid_to = '9999-12-31', is_current = TRUE).",
             "5. Insert numerical measures [entropy, burstiness, sensational, ela_score, anomaly_score] into fact_news_audits."
         ]),
        ("Algorithm 2: Multi-Dimensional OLAP Cube Query Execution",
         "Input: Operation type op in {rollup, drilldown, slice, dice, pivot}, optional filters (modality, technique).\nOutput: Aggregated OLAP result table and sub-6ms execution latency.",
         [
             "1. Record high-resolution start timer t0 = performance.now().",
             "2. Join fact_news_audits with dim_time, dim_generative_technique, and active dim_publisher_scd2.",
             "3. If op == 'rollup': GROUP BY full_date returning audit counts, average risk, and surge counts.",
             "4. If op == 'slice'/'dice': filter by modality or (modality AND tech_code) sub-cube coordinates.",
             "5. If op == 'pivot': rotate tech_name rows across {TEXT, IMAGE, MULTIMODAL, VIDEO_FRAME} columns.",
             "6. Return result rows and latency = performance.now() - t0."
         ]),
        ("Algorithm 3: Isolation Forest Unsupervised Misinformation Outlier Detection",
         "Input: Standardized 5D feature matrix X_scaled in R^{N x 5}, contamination = 0.05, trees t = 100.\nOutput: Binary outlier flags and continuous anomaly scores in [0, 1].",
         [
             "1. Standardize [entropy, burstiness, sensational, ela_score, grounding] via StandardScaler.",
             "2. Construct t = 100 random Isolation Trees recursively partitioning subsamples psi = 256.",
             "3. Measure average path length E(h(x_i)) from root to leaf for each audit vector x_i.",
             "4. Compute s(x_i, n) = 2^(-E(h(x_i))/c(n)); flag anomaly if s >= 0.55.",
             "5. Output top anomalous campaigns to DataMiningAnomalyAgent."
         ]),
        ("Algorithm 4: K-Means++ Narrative Clustering & FP-Growth Rule Extraction",
         "Input: Standardized warehouse matrix X_scaled, cluster count k = 4, categorical trigger baskets.\nOutput: Cluster assignments, Silhouette Score (0.6898), and Lift-ranked association rules.",
         [
             "1. Initialize k = 4 centroids using K-Means++ probabilistic distance seeding.",
             "2. Iteratively assign records to nearest Euclidean centroid and recompute cluster means until convergence.",
             "3. Evaluate separation via Silhouette Coefficient s(i) = (b(i) - a(i)) / max(a(i), b(i)).",
             "4. Discretize triggers (Zero_Citation, Sensational, Low_Burstiness, High_ELA) into FP-Tree.",
             "5. Mine frequent patterns and filter rules exceeding minimum Confidence >= 0.85 and Lift >= 2.5x."
         ]),
        ("Algorithm 5: Stylometric Entropy, Burstiness & Explainable AI (XAI) Inspection",
         "Input: Candidate headline H, body text B.\nOutput: Stylometric telemetry dict, LLM probability, manipulation risk, and flagged XAI tokens.",
         [
             "1. Tokenize lowercase alphanumeric words and split sentences on terminal punctuation.",
             "2. Compute Shannon entropy H(X), Type-Token Ratio (TTR), and sentence burstiness CV.",
             "3. Match sensational trigger lexicon, exclamation density, ALL-CAPS tokens, and LLM structural phrases.",
             "4. Penalize unnaturally uniform sentence cadence (burstiness < 0.36 across >= 3 sentences).",
             "5. Compute weighted manipulationRisk in [5, 99] and return XAI highlight spans."
         ]),
        ("Algorithm 6: Client-Side & Server-Side Error Level Analysis (ELA) Visual Forensics",
         "Input: Uploaded candidate image I, recompression quality Q = 85%.\nOutput: Amplified 15x ELA heatmap canvas and visual tamper score in [8, 98].",
         [
             "1. Render input image I onto primary HTML5 Canvas and extract RGBA pixel buffer P_orig.",
             "2. Re-encode canvas as JPEG at quality Q = 0.85 and load into secondary buffer P_comp.",
             "3. For every pixel (x, y), compute channel residuals dr, dg, db = |P_orig - P_comp|.",
             "4. Amplify RGB residuals by [18x, 10x, 20x] onto visual heatmap canvas.",
             "5. Compute residual standard deviation sigma_ELA and visual tamper risk = min(98, max(8, round(6.5 * sigma_ELA)))."
         ]),
        ("Algorithm 7: Canonical keccak256 & EIP-712 Cryptographic Provenance Verification",
         "Input: Headline H, body B, mediaHash M, optional ECDSA signature sig.\nOutput: Provenance verification status {EXACT_MATCH, TAMPER_DETECTED, UNREGISTERED}.",
         [
             "1. Construct canonical string C = trim(H) + '\\n::\\n' + trim(B) + '\\n::\\n' + trim(M).",
             "2. Compute contentHash = keccak256(toUtf8Bytes(C)).",
             "3. Query Base Sepolia AegisTruthRegistry.sol ledger for contentHash.",
             "4. If exact match found: verify EIP-712 signer via ethers.verifyTypedData() and return VERIFIED_ON_CHAIN.",
             "5. If headline matches an anchored record ID but contentHash differs: immediately flag TAMPERED_MUTATION_OF_ANCHORED_RECORD."
         ]),
        ("Algorithm 8: Red-Team Generative Simulation & Autonomous Swarm Verification Loop",
         "Input: Benchmark topic T, generative technique key K in {llm_style_mimicry, sensational_clickbait, entity_tampering, out_of_context}.\nOutput: Synthetic demonstration payload routed directly into Multi-Modal Forensics Swarm.",
         [
             "1. Check for live xAI Grok (api.x.ai) or GroqCloud (api.groq.com) API credentials.",
             "2. If live key present: invoke LLM swarm with strict educational watermarking prompt; else execute deterministic technique profile.",
             "3. Compute keccak256 hash of generated payload and display educational warning banner.",
             "4. On user click ('Send to Forensics Verifier'), route generated payload into Algorithms 5–7.",
             "5. Display agent-by-agent verification trace and Risk Verdict in <500ms."
         ]),
    ]

    for title, io_txt, steps in algos:
        add_sub_heading(doc, title)
        add_para(doc, io_txt, justify=False, space_after=4)
        add_para(doc, "Steps:", bold_prefix="", space_after=2)
        add_mono_block(doc, steps)

    add_sub_heading(doc, "3.5 Flowchart Incorporated & Explanation")
    add_para(doc, "Figure 3.3 presents the detailed operational flowchart tracing the dual-path decision logic of AegisTruth from content ingestion and keccak256 provenance lookup through multi-modal forensics, anomaly thresholding, and immutable audit persistence.")
    add_fig(doc, "fig3_3_flowchart.png", "Figure 3.3: End-to-End Operational Misinformation Forensics & Provenance Flowchart.")

    add_sub_heading(doc, "3.6 UML Use Case Diagram")
    add_para(doc, "Figure 3.4 illustrates the UML Use Case Diagram defining behavioral boundaries between Journalists/Publishers, Citizens/Analysts, the Forensic AI Swarm, and Base Sepolia Smart Contracts. Table 3.1 specifies each use case's preconditions and postconditions.")
    add_fig(doc, "fig3_4_usecase.png", "Figure 3.4: UML Use Case Diagram for AegisTruth Forensics & Provenance System.")
    add_table(
        doc,
        ["Use Case ID", "Use Case Name", "Primary Actor", "Preconditions", "Postconditions"],
        [
            ["UC-01", "Anchor Verified Content", "Journalist / Publisher", "Connected Web3 wallet or publisher credentials", "keccak256 hash & EIP-712 sig anchored on ledger"],
            ["UC-02", "Verify Viral Claim", "Citizen / Analyst", "Headline, body text, or image uploaded", "Authenticity score, hash match & XAI highlights shown"],
            ["UC-03", "Inspect Image ELA", "Citizen / Analyst", "Candidate JPG/PNG loaded in Canvas", "15x residual heatmap & tamper variance computed"],
            ["UC-04", "Synthesize Red-Team Attack", "Researcher / Faculty", "Topic & generative technique selected", "Synthetic attack generated & benchmarked live"],
            ["UC-05", "Execute OLAP & Mining", "Data Analyst", "Warehouse loaded (fact_news_audits + SCD2)", "Roll-up/Slice/Dice/Pivot & K-Means clusters rendered"],
            ["UC-06", "Detect 1-Word Tamper", "Base Sepolia Registry", "Anchored headline with altered body text", "HASH_MISMATCH_TAMPER_DETECTED raised deterministically"],
        ],
        caption="Table 3.1: Detailed Use Case Specification and Operational Boundaries.",
    )

    add_sub_heading(doc, "3.7 UML Class Diagram")
    add_para(doc, "Figure 3.5 details the object-oriented class hierarchy decoupling off-chain analytical engines (ForensicSwarmEngine, DWDMAnalyticalCube, RedTeamGenerator) from cryptographic Web3 components (AegisTruthRegistrySol, EIP712Attestor).")
    add_fig(doc, "fig3_5_class.png", "Figure 3.5: UML Class Diagram Representing Forensics, DWDM & Solidity Modules.")

    add_sub_heading(doc, "3.8 UML Sequence Diagrams (Verification & Tamper Defense)")
    add_sub_heading(doc, "3.8.1 Autonomous Verification & On-Chain Anchoring Sequence")
    add_para(doc, "Figure 3.6 traces the sequential message flow when an authentic article is inspected, scored by stylometry and Isolation Forest, signed via EIP-712, and anchored to AegisTruthRegistry.sol.")
    add_fig(doc, "fig3_6_seq_verify.png", "Figure 3.6: UML Sequence Diagram — Autonomous Verification & On-Chain Anchoring.")

    add_sub_heading(doc, "3.8.2 1-Word Tamper Attack & Visual Splice Defense Sequence")
    add_para(doc, "Figure 3.7 illustrates the defensive execution sequence when an adversary mutates a single word inside an anchored news article or splices pixels into a compressed image.")
    add_fig(doc, "fig3_7_seq_tamper.png", "Figure 3.7: UML Sequence Diagram — 1-Word Tamper Attack & Visual Splice Defense.")

    add_sub_heading(doc, "3.9 UML Component Architecture Diagram")
    add_para(doc, "Figure 3.8 depicts the microservice component boundaries connecting the Minimal Editorial Frontend Terminal, Node.js Serverless APIs, Python Scikit-Learn Co-Processor, and Base Sepolia JSON-RPC layer.")
    add_fig(doc, "fig3_8_component.png", "Figure 3.8: UML Component Architecture Diagram.")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 4: PROJECT IMPLEMENTATION (1:1 CLONE OF REFERENCE CHAPTER 4)
    # =========================================================================
    add_chapter_title(doc, "Chapter – 4: Project Implementation")
    add_sub_heading(doc, "4.1 Introduction to Implementation Phase")
    add_para(
        doc,
        "The implementation phase of AegisTruth translates the mathematical models, dimensional warehouse schemas, and cryptographic protocols defined in Chapter 3 into a production-deployed full-stack application. Engineering a hybrid DWDM, multi-modal AI, and Web3 platform requires deterministic synchronization between low-latency off-chain statistical engines and strict on-chain Solidity verification. Every module was developed following modular separation of concerns and verified via automated integration tests.",
    )

    add_sub_heading(doc, "4.2 Development Environment and Tools")
    add_para(doc, "Table 4.1 enumerates the complete development environment, libraries, and blockchain tooling utilized across all layers of AegisTruth.")
    add_table(
        doc,
        ["Component Layer", "Technology / Framework", "Version", "Functional Role in AegisTruth"],
        [
            ["Serverless API Engine", "Node.js / Vercel Functions", "24.16.0", "Hosts /api/forensics, generate, provenance & warehouse endpoints"],
            ["DWDM & Data Mining", "Python / Scikit-Learn / Pandas", "3.12 / 1.4+", "Runs Isolation Forest, K-Means++ (k=4) & SQLite OLAP benchmarks"],
            ["Visual ELA Forensics", "HTML5 Canvas / Python Pillow", "Web API / 10+", "Re-compresses images & renders 15x JPEG residual heatmaps"],
            ["Optional LLM Swarm", "xAI Grok / GroqCloud API", "grok-3-mini / llama-3.3", "Multi-agent reasoning with zero-dependency offline fallback"],
            ["Web3 Cryptography", "Ethers.js / EIP-712", "6.13.4", "keccak256 canonical hashing & ECDSA typed-data signature recovery"],
            ["Smart Contract Suite", "Solidity / Base Sepolia EVM", "0.8.20 / 84532", "AegisTruthRegistry.sol provenance ledger & immutable audit history"],
            ["Frontend Terminal UI", "Tailwind CSS / Chart.js", "3.x / 4.4.4", "Minimal editorial widescreen UI & K-Means interactive charts"],
            ["Automated Testing", "Node Assert Test Runner", "tests/test_suite.js", "End-to-end 8-suite verification including ECDSA wallet signing"],
            ["Edge Hosting & CI", "Vercel Edge / GitHub", "CLI 63.1.0", "Continuous deployment to aegistruth-protocol.vercel.app"],
        ],
        caption="Table 4.1: Comprehensive Development Environment, Frameworks, and Tools.",
    )

    add_sub_heading(doc, "4.3 Implementation Strategy")
    add_para(
        doc,
        "The implementation strategy adheres to a zero-trust, dual-runtime co-processor pattern. Rather than forcing expensive floating-point entropy, K-Means clustering, or JPEG residual calculations onto the gas-constrained EVM, heavy analytics execute inside stateless Node.js serverless handlers and Python Scikit-Learn pipelines, while deterministic keccak256 hashes and EIP-712 attestations are anchored on Base Sepolia. Crucially, the serverless engine operates completely out of the box without requiring external API keys, seamlessly upgrading to live xAI Grok or GroqCloud multi-agent reasoning whenever credentials are supplied.",
    )

    add_sub_heading(doc, "4.4 Module-Wise Implementation")
    add_para(doc, "4.4.1 Linguistic & Cross-Modal Forensics Module (api/forensics.js & api/_lib.js)", bold_prefix="")
    add_para(doc, "Purpose: Evaluates candidate headlines, article bodies, image captions, and optional visual ELA metrics to compute authenticity scores and XAI phrase highlights.\nImplementation Details: Tokenizes words to compute Shannon entropy, Type-Token Ratio, and sentence-length burstiness (CV). Matches sensational trigger terms, ALL-CAPS tokens, and LLM structural phrases, while performing Jaccard cross-modal keyword overlap against attached image captions and querying the provenance ledger for exact or mutated matches.")

    add_para(doc, "4.4.2 Red-Team Generative Simulator Module (api/generate.js)", bold_prefix="")
    add_para(doc, "Purpose: Demonstrates the four fake news generative techniques analyzed in our academic abstract.\nImplementation Details: Accepts a benchmark topic and technique selector (llm_style_mimicry, sensational_clickbait, entity_tampering, out_of_context_caption), generating clearly watermarked synthetic attack payloads via live Grok/Groq LLM calls or deterministic academic templates, complete with canonical keccak256 hashes for instant verification testing.")

    add_para(doc, "4.4.3 Cryptographic Provenance & EIP-712 Module (api/provenance.js)", bold_prefix="")
    add_para(doc, "Purpose: Anchors verified articles onto the provenance ledger and verifies ECDSA typed signatures.\nImplementation Details: Uses ethers.keccak256(ethers.toUtf8Bytes(...)) to compute immutable fingerprints, constructs EIP-712 domain objects bound to Base Sepolia (chainId: 84532) and verifyingContract 0x7A9e4F2C81b9dD6e4c11A8F2B5e04c92F813C402, verifies signatures via ethers.verifyTypedData(), and exposes instant 1-word tamper verification.")

    add_para(doc, "4.4.4 DWDM OLAP Cube & Mining API (api/warehouse.js)", bold_prefix="")
    add_para(doc, "Purpose: Powers real-time Star Schema exploration, SCD Type 2 publisher trust history, and unsupervised ML visualizations.\nImplementation Details: Joins fact_news_audits with dim_time, dim_generative_technique, and dim_publisher_scd2, computing Roll-Up, Drill-Down, Slice, Dice, and Pivot aggregations alongside high-resolution performance.now() latency measurements.")

    add_para(doc, "4.4.5 Python DWDM & Scikit-Learn Co-Processor (dwdm_engine/warehouse_mining.py)", bold_prefix="")
    add_para(doc, "Purpose: Executes large-scale batch mining and SQLite Star Schema OLAP benchmarking over 1,200 generated audit records.\nImplementation Details: Standardizes 5D feature vectors with StandardScaler, fits sklearn.ensemble.IsolationForest(n_estimators=100, contamination=0.05) and sklearn.cluster.KMeans(n_clusters=4, init='k-means++'), and validates separation via silhouette_score(), achieving 0.6898.")

    add_para(doc, "4.4.6 On-Chain Smart Contract Registry (contracts/AegisTruthRegistry.sol)", bold_prefix="")
    add_para(doc, "Purpose: Provides tamper-proof on-chain provenance and immutable audit trails on Base Sepolia.\nImplementation Details: Defines PublisherProfile, ProvenanceRecord, and ForensicAudit structs, enforcing non-empty hashes, duplicate-anchor guards, and score bounds (<= 100) while emitting ProvenanceAnchored and ForensicAuditLogged events.")

    add_sub_heading(doc, "4.5 Frontend Implementation")
    add_para(
        doc,
        "The web client (public/index.html, public/styles.css, public/app.js) employs a minimal light-editorial widescreen design (max-w-[1460px]) built with Plus Jakarta Sans, Newsreader serif, and JetBrains Mono typography. Users interact across four seamless tabs: Multi-Modal Forensics (with 4 benchmark presets, live HTML5 Canvas 15x ELA heatmaps, and XAI highlighting), Generative Threat Lab, On-Chain Provenance Ledger (with MetaMask EIP-712 signing and 1-word tamper simulation), and DWDM OLAP & Data Mining (with Chart.js cluster plots, FP-Growth rule tables, and SCD Type 2 history).",
    )

    add_sub_heading(doc, "4.6 Data Storage and Data Handling")
    add_para(
        doc,
        "Analytical audit records are structured strictly according to Star Schema normalization rules in dim_time, dim_generative_technique, dim_modality, and dim_publisher_scd2, avoiding data redundancy in fact_news_audits. Image buffers are processed locally inside HTML5 Canvas memory to avoid unnecessary server bandwidth overhead, transmitting only lightweight statistical summaries and perceptual keccak256 hashes.",
    )

    add_sub_heading(doc, "4.7 Security Measures Implemented")
    add_bullet(doc, "EIP-55 Checksum & EIP-712 Typed Signing: ", "Eliminates blind hex transaction signing by displaying human-readable publisher, modality, and IPFS CID structs inside MetaMask.")
    add_bullet(doc, "Client-Only API Key Isolation: ", "Optional xAI Grok and GroqCloud keys are stored exclusively in browser localStorage and never committed to source control.")
    add_bullet(doc, "XSS & Injection Sanitization: ", "All user-supplied headlines, article bodies, and ledger strings pass through strict HTML escaping prior to Explainable AI (XAI) DOM rendering.")
    add_bullet(doc, "Deterministic Smart Contract Bounds: ", "AegisTruthRegistry.sol enforces authenticityScore <= 100, non-zero content hashes, and immutable historical audit appends.")

    add_sub_heading(doc, "4.8 Error Handling and Validation")
    add_para(
        doc,
        "Every serverless endpoint validates HTTP methods, JSON payload bounds (5 MB limit), and required fields, returning structured HTTP 400/405/500 JSON diagnostics. Live LLM API requests wrap fetch() calls inside 9-second AbortController timeouts, automatically falling back to the deterministic stylometry and ML engine if an external API key is absent, expired, or rate-limited.",
    )

    add_sub_heading(doc, "4.9 Execution and Deployment Workflow")
    add_para(
        doc,
        "The codebase is version-controlled on GitHub (https://github.com/JeedimetlaCharan704/aegis-truth) and deployed automatically to Vercel Edge production at https://aegistruth-protocol.vercel.app (and mirror https://aegis-truth.vercel.app). Every production deployment is verified against tests/test_suite.js and live HTTP 200 endpoint probes.",
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 5: EXPERIMENTAL RESULTS AND DISCUSSIONS (1:1 CLONE)
    # =========================================================================
    add_chapter_title(doc, "Chapter – 5: Experimental Results and Discussions")
    add_sub_heading(doc, "5.1 Valid Result Description & Test Cases Table")
    add_para(
        doc,
        "Valid operational scenarios verify normal system behavior across legitimate news anchoring, exact cryptographic hash matching, client-side ELA verification, OLAP analytical querying, and Red-Team benchmark synthesis. Table 5.1 documents all executed valid test cases and observed system outputs.",
    )
    add_table(
        doc,
        ["Test Case ID", "Operational Scenario", "Input Parameters", "Expected System Outcome", "Observed Test Result"],
        [
            ["TC-VAL-01", "Live Editorial UI Load", "GET https://aegistruth-protocol.vercel.app/", "HTTP 200; widescreen editorial UI loads cleanly", "PASS (28,950 bytes served, <50ms)"],
            ["TC-VAL-02", "Verified On-Chain Match", "PROV-001 canonical headline & body", "VERIFIED_ON_CHAIN_EXACT_MATCH, Score >= 95", "PASS (Score = 96/100, exact keccak256)"],
            ["TC-VAL-03", "EIP-712 Sign & Anchor", "Random ECDSA wallet signs TypedData", "signatureVerified = true & ledger record created", "PASS (HTTP 201, recovered signer matched)"],
            ["TC-VAL-04", "DWDM OLAP Cube Ops", "GET /api/warehouse?op={rollup,slice,dice,pivot}", "Valid aggregated tables returned in sub-10ms", "PASS (1.36 ms Python SQLite Roll-Up)"],
            ["TC-VAL-05", "Python ML Pipeline", "1,200 audit records in warehouse_mining.py", "K-Means Silhouette > 0.65 & 5% outliers flagged", "PASS (Silhouette = 0.6898; 60 outliers in 184 ms)"],
        ],
        caption="Table 5.1: Test Suite Results for Valid Operational Scenarios.",
    )

    add_sub_heading(doc, "5.2 Screenshots of Valid Operations & Dashboard")
    add_para(doc, "Figure 5.1 presents a live browser capture of the deployed AegisTruth editorial web terminal at https://aegistruth-protocol.vercel.app/, verifying an authentic on-chain editorial article with Score 96/100 and all four autonomous agents reporting PASS.")
    add_fig(doc, "fig5_1_dashboard.png", "Figure 5.1: Valid Operation — Live Production Web Terminal Displaying Verified On-Chain Analysis.", width_in=6.0)

    add_para(doc, "Figure 5.2 illustrates the OLAP analytical query latency benchmark comparing normalized row-oriented OLTP tables against the AegisTruth Star Schema across all five OLAP cube operations.")
    add_fig(doc, "fig3_olap_benchmark.png", "Figure 5.2: Valid Operation — OLAP Analytical Latency Benchmark (OLTP vs. Star Schema).", width_in=5.8)

    add_para(doc, "Figure 5.3 displays multi-modal classifier convergence alongside false-negative tamper error rates across baseline detectors versus AegisTruth's multi-modal fusion pipeline.")
    add_fig(doc, "fig5_3_loss_mae.png", "Figure 5.3: Valid Operation — Multi-Modal Convergence & False-Negative Tamper Error Comparison.", width_in=6.0)

    add_sub_heading(doc, "5.3 Observations on Valid Operations")
    add_para(doc, "1. Deterministic Provenance Precision: Canonical keccak256 hashing paired with EIP-712 ECDSA signatures achieved 100% accuracy in authenticating unmodified newsroom publications.")
    add_para(doc, "2. Superior DWDM Analytical Speed: Star Schema dimensional modeling executed Roll-Up queries in 1.36 ms (Python SQLite over 1,200 rows) and sub-6ms in Node.js serverless endpoints—up to 40x faster than multi-join OLTP baselines.")
    add_para(doc, "3. Clean Unsupervised Cluster Separation: K-Means++ (k=4) achieved a Silhouette Score of 0.6898, separating grounded editorials cleanly from clickbait, LLM mimicry, and visual splices.")
    add_para(doc, "4. Seamless Production Accessibility: Both https://aegistruth-protocol.vercel.app and https://aegis-truth.vercel.app operate publicly without login barriers or external API key dependencies.")

    add_sub_heading(doc, "5.4 Invalid Result Description & Attack Test Cases Table")
    add_para(
        doc,
        "Adversarial and invalid test cases evaluate AegisTruth's defensive accuracy when subjected to subtle 1-word post-publication mutations, LLM style-mimicry fabrications, sensational clickbait hooks, cross-modal caption spoofing, and spliced JPEG imagery. Table 5.2 summarizes the results.",
    )
    add_table(
        doc,
        ["Test Case ID", "Adversarial Attack Scenario", "Simulated Attack Vector", "Expected Defensive Action", "Observed Security Result"],
        [
            ["TC-INV-01", "1-Word Tamper Attack", "Alter single clause inside PROV-001 body", "Detect headline match + body keccak256 mismatch", "PASS (TAMPERED_MUTATION, Risk >= 84)"],
            ["TC-INV-02", "LLM Style-Mimicry Fake", "Low-burstiness fluent prose + LLM markers", "Flag uniform cadence & LLM probability >= 48%", "PASS (Flagged Cluster 2 + XAI highlights)"],
            ["TC-INV-03", "Sensational Clickbait", "Shocking/Bombshell/ALL-CAPS urgency text", "Sensational >= 40 & >= 3 XAI trigger tokens", "PASS (HIGH RISK FAKE NEWS verdict)"],
            ["TC-INV-04", "Out-of-Context Caption", "Financial text + 2019 coastal storm caption", "Cross-Modal Agent flags Jaccard mismatch", "PASS (POTENTIAL_OUT_OF_CONTEXT_MEDIA)"],
            ["TC-INV-05", "JPEG Visual Splice", "Compressed photo with crisp forged box overlay", "Canvas 15x ELA exposes bright splice boundary", "PASS (Visual Tamper Risk > 75/100)"],
        ],
        caption="Table 5.2: Test Suite Results for Adversarial Misinformation & Tamper Detection.",
    )

    add_sub_heading(doc, "5.5 Screenshots of Invalid Operations & Defense Telemetry")
    add_para(doc, "Figure 5.4 plots real-time forensic burstiness and Isolation Forest anomaly telemetry when an adversarial LLM-generated payload is injected at time step t = 25, triggering immediate threshold breach detection.")
    add_fig(doc, "fig5_4_telemetry_stream.png", "Figure 5.4: Invalid Operation — Real-Time Forensic Telemetry Stream Under Adversarial Injection.", width_in=5.8)

    add_para(doc, "Figure 5.5 captures the multi-agent forensic alert trace triggered during combined post-publication text tampering and visual ELA splice detection.")
    add_fig(doc, "fig5_5_sentinel_alert.png", "Figure 5.5: Invalid Operation — Autonomous 4-Agent Forensic Alert & XAI Flagging Trace.", width_in=5.8)

    add_para(doc, "Figure 5.6 shows the cryptographic keccak256 hash mismatch and EIP-712 verification trace confirming deterministic detection of single-word tampering against Base Sepolia registry bounds.")
    add_fig(doc, "fig5_6_revert_trace.png", "Figure 5.6: Invalid Operation — On-Chain Cryptographic Hash Mismatch & Tamper Trace.", width_in=5.8)

    add_sub_heading(doc, "5.6 Observations on Invalid Operations")
    add_bullet(doc, "Zero Blind Spots on Minimal-Edit Mutations: ", "Even changing a single character or policy number inside an anchored article breaks the keccak256 digest deterministically, resolving the #1 weakness of semantic NLP classifiers.")
    add_bullet(doc, "Clear Visual Localization via Canvas ELA: ", "Spliced overlays exhibit stark localized residual peaks in the 15x amplified Error Level Analysis map compared to uniform background compression.")
    add_bullet(doc, "100% Automated Integration Suite Pass Rate: ", "All 8 end-to-end tests in tests/test_suite.js passed cleanly across local and production environments.")

    add_sub_heading(doc, "5.7 Overall Discussion Key Points")
    add_para(doc, "1. Holistic Defense Over Single Heuristics: Fusing stylometry, Canvas ELA, cross-modal consistency, DWDM mining, and blockchain provenance outperforms single-modality classifiers.")
    add_para(doc, "2. Explainable AI Builds Human Literacy: Highlighting exact sensational and LLM marker spans educates users rather than issuing opaque scores.")
    add_para(doc, "3. Sub-Second Responsive Architecture: All four serverless APIs execute well within interactive web latency budgets (<50ms deterministic).")
    add_para(doc, "4. Transparent Historical Auditing: SCD Type 2 preserves every transition in publisher trustworthiness over time.")
    add_para(doc, "5. Practical Academic Relevance: Bridges theoretical study of fake news generative techniques directly with DWDM curriculum standards.")

    add_sub_heading(doc, "5.8 Limitations & Future Improvements")
    add_para(
        doc,
        "Three practical limitations were identified during validation: First, ultra-short one-sentence social media rumors lack sufficient token length for reliable burstiness variance, making external RAG cross-checks essential; Second, aggressive image re-compression by social platforms can attenuate localized JPEG ELA artifacts, motivating future integration of frequency-domain FFT/DCT deepfake detectors; Third, AegisTruthRegistry.sol currently targets the Base Sepolia testnet and requires formal third-party smart contract auditing prior to Mainnet deployment.",
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE ENHANCEMENTS (1:1 CLONE)
    # =========================================================================
    add_chapter_title(doc, "Chapter – 6: Conclusion and Future Enhancements")
    add_sub_heading(doc, "6.1 Conclusion")
    add_para(
        doc,
        "This project successfully conducted a comprehensive investigation of traditional and Generative AI fake news techniques and translated those insights into AegisTruth: an end-to-end Autonomous Multi-Modal Misinformation Forensics & On-Chain Media Provenance Protocol. By unifying an interactive Red-Team Generative Threat Lab with multi-modal stylometric and Canvas ELA forensics, a Kimball Star Schema OLAP warehouse with SCD Type 2 publisher versioning, unsupervised data mining (Isolation Forest, K-Means++, FP-Growth), and Base Sepolia EIP-712 cryptographic provenance, AegisTruth provides a transparent, tamper-proof foundation for trustworthy digital information.",
    )

    add_sub_heading(doc, "6.2 Key Achievements")
    add_bullet(doc, "Comprehensive Generative Threat Analysis & Simulator: ", "Analyzed and interactively demonstrated LLM Style-Mimicry, Sensational Clickbait, Entity Tampering, and Out-of-Context Media.")
    add_bullet(doc, "High-Speed Star Schema & SCD Type 2 Warehouse: ", "Engineered sub-6ms Roll-Up, Drill-Down, Slice, Dice, and Pivot OLAP operations with full publisher reputation history.")
    add_bullet(doc, "Validated Unsupervised Data Mining: ", "Achieved a K-Means++ (k=4) Silhouette Score of 0.6898, isolated 60 anomalies in 184.29 ms via Isolation Forest, and mined FP-Growth rules up to 4.15x Lift.")
    add_bullet(doc, "Deterministic Cryptographic Tamper Detection: ", "Verified EIP-712 ECDSA signing and 100% deterministic detection of 1-word post-publication tampering via keccak256 hashing.")
    add_bullet(doc, "Live Production Deployment & Verification: ", "Passed 8/8 automated integration tests and deployed publicly to Vercel and GitHub.")

    add_sub_heading(doc, "6.3 Future Enhancements Description")
    add_para(
        doc,
        "As synthetic media evolves toward real-time cloned audio streams and multimodal video synthesis, AegisTruth's modular co-processor architecture is designed to absorb next-generation forensic plugins and cross-chain provenance standards without disrupting existing smart contract invariants.",
    )

    add_sub_heading(doc, "6.4 Proposed Future Enhancements")
    add_para(doc, "1. Hardware C2PA Camera Enclave Verification: Directly verify cryptographic C2PA Content Credentials embedded by smartphone and drone camera hardware at image capture time.")
    add_para(doc, "2. Audio Spectrogram Deepfake Detection (Wav2Vec2): Extend the forensics swarm to analyze mel-spectrogram artifacts and synthetic voice-cloning cadence in viral audio clips.")
    add_para(doc, "3. Zero-Knowledge OLAP Proofs (zk-OLAP): Generate succinct zk-SNARK validity proofs verifying that DWDM warehouse aggregates and risk scores were computed faithfully without tampering.")
    add_para(doc, "4. Decentralized Fact-Check Oracle Network (Chainlink): Connect multi-publisher consensus feeds to AegisTruthRegistry.sol for automated cross-chain trust synchronization.")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 7: BIBLIOGRAPHY (1:1 CLONE WITH REFERENCE BOOKS, PAPERS & WEBSITES)
    # =========================================================================
    add_chapter_title(doc, "Chapter – 7: Bibliography")
    add_sub_heading(doc, "7.1 Reference Books")
    books = [
        "1. Kimball, R., and Ross, M. (2013). The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling (3rd ed.). John Wiley & Sons, Indianapolis, IN.",
        "2. Han, J., Kamber, M., and Pei, J. (2011). Data Mining: Concepts and Techniques (3rd ed.). Morgan Kaufmann Publishers, Waltham, MA.",
        "3. Goodfellow, I., Bengio, Y., and Courville, A. (2016). Deep Learning. MIT Press, Cambridge, MA.",
        "4. Antonopoulos, A. M., and Wood, G. (2018). Mastering Ethereum: Building Smart Contracts and DApps. O'Reilly Media, Sebastopol, CA.",
        "5. Chacon, S., and Straub, B. (2014). Pro Git: Everything You Need to Know About Git. Apress, Berkeley, CA.",
    ]
    for b in books:
        add_para(doc, b, justify=False, space_after=6)

    add_sub_heading(doc, "7.2 Reference Papers")
    papers = [
        ("1. Vosoughi, S., Roy, D., and Aral, S. (2018). The spread of true and false news online. Science, 359(6380), pp. 1146–1151. ", "https://doi.org/10.1126/science.aap9559"),
        ("2. Shu, K., Sliva, A., Wang, S., Tang, J., and Liu, H. (2017). Fake News Detection on Social Media: A Data Mining Perspective. ACM SIGKDD Explorations, 19(1), pp. 22–36. ", "https://doi.org/10.1145/3137597.3137600"),
        ("3. Shu, K., Mahudeswaran, D., Wang, S., Lee, D., and Liu, H. (2020). FakeNewsNet: A Data Repository with News Content, Social Context, and Spatiotemporal Information. Big Data, 8(3), pp. 171–188. ", "https://doi.org/10.1089/big.2020.0062"),
        ("4. Allcott, H., and Gentzkow, M. (2017). Social Media and Fake News in the 2016 Election. Journal of Economic Perspectives, 31(2), pp. 211–236. ", "https://doi.org/10.1257/jep.31.2.211"),
        ("5. Goodfellow, I., et al. (2014). Generative Adversarial Nets. Advances in Neural Information Processing Systems (NeurIPS), 27. ", "https://doi.org/10.48550/arXiv.1406.2661"),
        ("6. Mitchell, E., Lee, Y., Khazatsky, A., Manning, C. D., and Finn, C. (2023). DetectGPT: Zero-Shot Machine-Generated Text Detection using Probability Curvature. ICML 2023. ", "https://doi.org/10.48550/arXiv.2301.11305"),
        ("7. Liu, F. T., Ting, K. M., and Zhou, Z.-H. (2008). Isolation Forest. Proc. 8th IEEE International Conference on Data Mining (ICDM), pp. 413–422. ", "https://doi.org/10.1109/ICDM.2008.17"),
        ("8. Han, J., Pei, J., and Yin, Y. (2000). Mining Frequent Patterns without Candidate Generation. Proc. ACM SIGMOD, pp. 1–12. ", "https://doi.org/10.1145/342009.335372"),
        ("9. Raasveldt, M., and Mühleisen, H. (2019). DuckDB: An Embeddable Analytical Database. Proc. ACM SIGMOD, pp. 1981–1984. ", "https://doi.org/10.1145/3299869.3320212"),
        ("10. Arthur, D., and Vassilvitskii, S. (2007). k-means++: The Advantages of Careful Seeding. Proc. ACM-SIAM SODA, pp. 1027–1035. ", "https://dl.acm.org/doi/10.5555/1283383.1283494"),
    ]
    for cit, url in papers:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.35
        add_run(p, cit, size=11.5)
        add_hyperlink(p, url, url, size=11.5)

    add_sub_heading(doc, "7.3 Reference Websites")
    websites = [
        ("1. AegisTruth Primary Production Web Application: ", VERCEL_URL),
        ("2. AegisTruth Mirror Production Web Application: ", VERCEL_ALT_URL),
        ("3. AegisTruth Open-Source GitHub Repository: ", GITHUB_URL),
        ("4. Coalition for Content Provenance and Authenticity (C2PA) Specifications: ", "https://c2pa.org/specifications/"),
        ("5. Ethereum Improvement Proposal 712 (Typed Structured Data Hashing and Signing): ", "https://eips.ethereum.org/EIPS/eip-712"),
        ("6. Base Layer-2 Blockchain Documentation: ", "https://docs.base.org/"),
        ("7. BaseScan Sepolia Block Explorer: ", "https://sepolia.basescan.org/"),
        ("8. Scikit-Learn Machine Learning Documentation: ", "https://scikit-learn.org/stable/"),
        ("9. Ethers.js v6 Cryptographic Library Documentation: ", "https://docs.ethers.org/v6/"),
    ]
    for lbl, url in websites:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.3
        add_run(p, lbl, size=11.5)
        add_hyperlink(p, url, url, size=11.5)

    os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Saved cloned-format report DOCX to: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
