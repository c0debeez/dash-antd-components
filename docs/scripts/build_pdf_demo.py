"""Append an AcroForm page to the bundled PDF demo.

Run with: uv run --no-project --with pypdf --with reportlab python docs/scripts/build_pdf_demo.py
"""

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

PDF_PATH = Path(__file__).resolve().parents[1] / "src/assets/documents/demo.pdf"
ORIGINAL_PAGES = 4


def form_page() -> BytesIO:
    output = BytesIO()
    page = canvas.Canvas(output, pagesize=A4, invariant=1)
    page.setTitle("PDFViewer form controls demo")
    page.setFont("Helvetica-Bold", 21)
    page.drawString(56, 755, "Interactive form controls")
    page.setFont("Helvetica", 11)
    page.drawString(56, 724, "Enable the form button in the viewer toolbar to fill these fields.")
    page.drawString(56, 706, "Text and annotation layers can be toggled independently.")

    page.setFont("Helvetica-Bold", 11)
    page.drawString(56, 660, "Full name")
    page.acroForm.textfield(
        name="full_name",
        tooltip="Full name",
        x=56,
        y=620,
        width=300,
        height=28,
        borderColor=colors.HexColor("#9CA3AF"),
        fillColor=colors.white,
    )
    page.drawString(56, 584, "Email")
    page.acroForm.textfield(
        name="email",
        tooltip="Email",
        x=56,
        y=544,
        width=300,
        height=28,
        borderColor=colors.HexColor("#9CA3AF"),
        fillColor=colors.white,
    )
    page.acroForm.checkbox(
        name="subscribe",
        tooltip="Subscribe to updates",
        x=56,
        y=494,
        size=16,
        buttonStyle="check",
        borderColor=colors.HexColor("#9CA3AF"),
        fillColor=colors.white,
        fieldFlags="",
    )
    page.setFont("Helvetica", 11)
    page.drawString(82, 498, "Subscribe to updates")
    page.save()
    output.seek(0)
    return output


def main() -> None:
    original = PdfReader(BytesIO(PDF_PATH.read_bytes()))
    if len(original.pages) < ORIGINAL_PAGES:
        raise ValueError("Bundled demo PDF has fewer than four source pages")
    writer = PdfWriter()
    writer.append(original, pages=(0, ORIGINAL_PAGES), import_outline=False)
    writer.append(PdfReader(form_page()), import_outline=False)
    with PDF_PATH.open("wb") as output:
        writer.write(output)


if __name__ == "__main__":
    main()
