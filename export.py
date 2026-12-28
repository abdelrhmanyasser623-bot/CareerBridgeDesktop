"""CareerBridge Desktop - export helpers (CSV for Excel, PDF via reportlab)."""
import csv
from datetime import date
from xml.sax.saxutils import escape


def write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel opens Arabic correctly
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _styles():
    from reportlab.lib.styles import getSampleStyleSheet
    st = getSampleStyleSheet()
    cell = st["BodyText"]
    cell.fontSize, cell.leading = 8, 10
    return st, cell


def _table(headers, rows, cell, width):
    from reportlab.lib import colors
    from reportlab.platypus import Paragraph, Table, TableStyle
    data = [[Paragraph(f"<b><font color='white'>{escape(str(h))}</font></b>", cell) for h in headers]]
    data += [[Paragraph(escape(str(v)), cell) for v in r] for r in rows]
    tb = Table(data, colWidths=[width / len(headers)] * len(headers), repeatRows=1)
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#7c3aed")),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
                            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return tb


def write_pdf(path, title, headers, rows):
    """Table PDF. Built-in PDF fonts are Latin-only, so Arabic text is not supported in PDF."""
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Spacer, Paragraph
    st, cell = _styles()
    doc = SimpleDocTemplate(path, pagesize=landscape(A4), leftMargin=30, rightMargin=30, topMargin=30, bottomMargin=30)
    doc.build([Paragraph(f"CareerBridge - {escape(title)}", st["Title"]),
               Paragraph(f"Generated {date.today().isoformat()}", cell), Spacer(1, 10),
               _table(headers, rows, cell, doc.width)])


def write_report_pdf(path, sections):
    """sections: {title: [(label, value, fraction), ...]}"""
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Spacer, Paragraph
    st, cell = _styles()
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    story = [Paragraph("CareerBridge - Reports", st["Title"]), Paragraph(f"Generated {date.today().isoformat()}", cell)]
    for title, rows in sections.items():
        story += [Spacer(1, 14), Paragraph(escape(title), st["Heading2"]),
                  _table(["Item", "Value"], [(l, v) for l, v, _ in rows], cell, doc.width)]
    doc.build(story)
