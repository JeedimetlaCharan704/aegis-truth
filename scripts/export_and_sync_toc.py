import json
import os
import subprocess
import sys
import pymupdf
import win32com.client

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCX_PATH = os.path.join(BASE_DIR, "docs", "AEGISTRUTH_DWDM_PROJECT_REPORT.docx")
PDF_PATH = os.path.join(BASE_DIR, "docs", "AEGISTRUTH_DWDM_PROJECT_REPORT.pdf")
TOC_JSON = os.path.join(BASE_DIR, "docs", "toc_pages.json")
GEN_SCRIPT = os.path.join(BASE_DIR, "scripts", "generate_report.py")


def export_pdf_via_word():
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(os.path.abspath(DOCX_PATH))
        doc.ExportAsFixedFormat(os.path.abspath(PDF_PATH), 17)
        total = doc.ComputeStatistics(2)
        doc.Close(False)
        return total
    finally:
        try:
            word.Quit()
        except Exception:
            pass


def scan_pdf_pages():
    pdf = pymupdf.open(PDF_PATH)
    total = len(pdf)
    found = {}
    for pno in range(total):
        txt = pdf[pno].get_text("text")
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        # Front matter matches
        for m in ["DECLARATION", "CERTIFICATE", "ACKNOWLEDGEMENT", "ABSTRACT"]:
            if m not in found and len(lines) > 0 and any(l == m for l in lines[:4]):
                found[m] = pno + 1
        # Chapters 1-7 must start as the first line on a page (never inside TOC table rows)
        for m in [
            "Chapter – 1: Precedent Study",
            "Chapter – 2: Literature Survey",
            "Chapter – 3: Project Design",
            "Chapter – 4: Project Implementation",
            "Chapter – 5: Experimental Results and Discussions",
            "Chapter – 6: Conclusion and Future Enhancements",
            "Chapter – 7: Bibliography",
        ]:
            if m not in found and lines and lines[0] == m:
                found[m] = pno + 1
    pdf.close()
    return found, total


def main():
    if os.path.exists(TOC_JSON):
        os.remove(TOC_JSON)

    # Pass 1
    subprocess.run([sys.executable, GEN_SCRIPT], check=True)
    export_pdf_via_word()
    found, total = scan_pdf_pages()
    print("Pass 1 total PDF pages:", total)
    print("Detected heading pages:", found)

    c1 = found.get("Chapter – 1: Precedent Study", 9)
    c2 = found.get("Chapter – 2: Literature Survey", c1 + 4)
    c3 = found.get("Chapter – 3: Project Design", c2 + 6)
    c4 = found.get("Chapter – 4: Project Implementation", c3 + 10)
    c5 = found.get("Chapter – 5: Experimental Results and Discussions", c4 + 6)
    c6 = found.get("Chapter – 6: Conclusion and Future Enhancements", c5 + 6)
    c7 = found.get("Chapter – 7: Bibliography", c6 + 2)
    abs_p = found.get("ABSTRACT", 5)

    toc_map = {
        "DECLARATION": str(found.get("DECLARATION", 2)),
        "CERTIFICATE": str(found.get("CERTIFICATE", 3)),
        "ACKNOWLEDGEMENT": str(found.get("ACKNOWLEDGEMENT", 4)),
        "ABSTRACT": f"{abs_p}–{abs_p + 1}" if c1 - abs_p >= 4 else str(abs_p),
        "Chapter – 1": f"{c1}–{c2 - 1}",
        "Chapter – 2": f"{c2}–{c3 - 1}",
        "Chapter – 3": f"{c3}–{c4 - 1}",
        "Chapter – 4": f"{c4}–{c5 - 1}",
        "Chapter – 5": f"{c5}–{c6 - 1}",
        "Chapter – 6": f"{c6}–{c7 - 1}",
        "Chapter – 7": f"{c7}–{total}",
    }
    with open(TOC_JSON, "w", encoding="utf-8") as f:
        json.dump(toc_map, f, indent=2)

    # Pass 2
    subprocess.run([sys.executable, GEN_SCRIPT], check=True)
    export_pdf_via_word()
    found2, total2 = scan_pdf_pages()
    print("Pass 2 final total PDF pages:", total2)
    print("Final TOC Map:", toc_map)

    # Render preview PNGs into scratch for visual inspection
    prev_dir = os.path.join(BASE_DIR, "docs", "preview_pages")
    os.makedirs(prev_dir, exist_ok=True)
    pdf = pymupdf.open(PDF_PATH)
    for pg in [1, 2, 3, 4, 7, 8, 12, 38]:
        if pg <= len(pdf):
            pix = pdf[pg - 1].get_pixmap(dpi=130)
            pix.save(os.path.join(prev_dir, f"page_{pg}.png"))
    pdf.close()
    print("Rendered preview PNGs for visual inspection.")


if __name__ == "__main__":
    main()
