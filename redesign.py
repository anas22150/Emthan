#!/usr/bin/env python3
"""Create a clean Anas Mohamed Farouk branded answer-key PDF."""
from pathlib import Path
import re
import fitz
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.utils import ImageReader
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "document(4).pdf"
LOGO = ROOT / "file_00000000520082108e8a9ada2ea8b36e.png"
OUTPUT = ROOT / "output" / "Anas_Mohamed_Farouk_Answer_Key.pdf"
WATERMARK = ROOT / "output" / "anas-watermark.png"

NAVY = colors.HexColor("#172B4D")
BLUE = colors.HexColor("#7896D8")
PALE = colors.HexColor("#EAF0FA")
INK = colors.HexColor("#243247")
ORANGE = colors.HexColor("#E97845")
MUTED = colors.HexColor("#718096")

def prepare_watermark():
    im = Image.open(LOGO).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            brightness = (r + g + b) / 3
            # Remove the dark background; keep the actual logo and banner faintly visible.
            alpha = int(max(0, min(105, (brightness - 20) * 0.42)))
            px[x, y] = (r, g, b, alpha)
    im.thumbnail((1200, 720))
    im.save(WATERMARK)

def page_decoration(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(colors.HexColor("#F4F7FC"))
    canvas.rect(0, 0, width, height, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.roundRect(12*mm, 12*mm, width-24*mm, height-24*mm, 5*mm, stroke=0, fill=1)
    canvas.setFillColor(NAVY)
    canvas.roundRect(12*mm, height-30*mm, width-24*mm, 18*mm, 3*mm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 13)
    canvas.drawString(19*mm, height-23*mm, "ANAS MOHAMED FAROUK")
    canvas.setFillColor(colors.HexColor("#DCE6FA"))
    canvas.setFont("Helvetica", 7.5)
    canvas.drawRightString(width-19*mm, height-23*mm, "ENGLISH • ANSWER KEY")
    # Original user logo, softened and centered as a real image watermark.
    wm = ImageReader(str(WATERMARK))
    canvas.drawImage(wm, 27*mm, height/2-34*mm, width=156*mm, height=68*mm,
                     preserveAspectRatio=True, anchor="c", mask="auto")
    canvas.setStrokeColor(BLUE)
    canvas.setLineWidth(0.7)
    canvas.line(19*mm, 20*mm, width-19*mm, 20*mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(19*mm, 15*mm, "ANAS MOHAMED FAROUK • ORIGINAL DESIGN")
    canvas.setFillColor(NAVY)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawRightString(width-19*mm, 15*mm, f"PAGE {doc.page}")
    canvas.restoreState()

def is_noise(text):
    t = re.sub(r"\s+", " ", text).strip().upper()
    return (not t or "ALKAISAR" in t or "FIRST TERM" in t
            or "FINAL REVISION 2027" in t)

def main():
    if not SOURCE.exists():
        raise SystemExit("Missing document(4).pdf in repository root")
    if not LOGO.exists():
        raise SystemExit("Missing file_00000000520082108e8a9ada2ea8b36e.png in repository root")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prepare_watermark()

    styles = {
        "body": ParagraphStyle("Body", fontName="Helvetica", fontSize=11.2, leading=16.2,
                               textColor=INK, spaceAfter=5.5, leftIndent=2*mm,
                               wordWrap="LTR", splitLongWords=1),
        "heading": ParagraphStyle("Heading", fontName="Helvetica-Bold", fontSize=13,
                                  leading=17, textColor=NAVY, backColor=PALE,
                                  borderColor=BLUE, borderWidth=0.7, borderPadding=6,
                                  spaceBefore=10, spaceAfter=7, keepWithNext=True),
        "sub": ParagraphStyle("Sub", fontName="Helvetica-Bold", fontSize=11.5,
                              leading=15.5, textColor=ORANGE, spaceBefore=8, spaceAfter=5,
                              keepWithNext=True),
    }

    source = fitz.open(SOURCE)
    story = []
    for pno, page in enumerate(source, start=1):
        blocks = sorted((b for b in page.get_text("dict")["blocks"] if b.get("type") == 0),
                        key=lambda b: (b["bbox"][1], b["bbox"][0]))
        for block in blocks:
            # Keep the original line breaks. Combining every line in a block
            # into one paragraph was making unrelated text run together.
            for line in block.get("lines", []):
                text = "".join(span.get("text", "") for span in line.get("spans", []))
                text = re.sub(r"\\s+", " ", text).strip()
                if is_noise(text):
                    continue
                safe = escape(text)
                upper = text.upper()
                if (upper.startswith("UNIT ") or upper.startswith("Q") and "·" in text
                    or upper.startswith("WRITING") or upper.startswith("READING")
                    or upper.startswith("VOCABULARY") or upper.startswith("REWRITE")
                    or upper.startswith("CORRECT THE") or upper.startswith("COMPLETE THE")
                    or upper.startswith("THE SCHOOL GARDEN") or upper.startswith("AL-AZHAR")
                    or upper.startswith("HIGH ACHIEVERS")):
                    style = styles["heading"]
                elif len(text) < 75 and (text.isupper() or "QUESTION BANK" in upper):
                    style = styles["sub"]
                else:
                    style = styles["body"]
                story.append(Paragraph(safe, style))
        if pno < len(source):
            story.append(Spacer(1, 5*mm))


    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4,
        leftMargin=19*mm, rightMargin=19*mm, topMargin=37*mm, bottomMargin=27*mm,
        title="Anas Mohamed Farouk - English Answer Key",
        author="Anas Mohamed Farouk")
    doc.build(story, onFirstPage=page_decoration, onLaterPages=page_decoration)
    check = fitz.open(OUTPUT)
    print(f"Created {OUTPUT} ({len(check)} pages, {OUTPUT.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
