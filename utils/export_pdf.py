from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from textwrap import wrap
from pathlib import Path

def export_pdf(text: str, out_path: Path, title: str = "Meeting Summary"):
    c = canvas.Canvas(str(out_path), pagesize=letter)
    width, height = letter
    y = height - 72
    c.setTitle(title)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(72, y, title)
    y -= 24
    c.setFont("Helvetica", 10)
    for para in text.split("\n\n"):
        lines = wrap(para, 95)
        for line in lines:
            if y < 72:
                c.showPage()
                y = height - 72
                c.setFont("Helvetica", 10)
            c.drawString(72, y, line)
            y -= 12
        y -= 8
    c.save()
    return out_path
