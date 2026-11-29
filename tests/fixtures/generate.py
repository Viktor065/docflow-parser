from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).parent / "sample_bank_doc.pdf"


def main() -> None:
    if OUT.exists():
        return
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=14)
    pdf.cell(0, 10, "Bank document (sample)", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, "Account: 40817810099910004312", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, "Date: 15.03.2024", new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(OUT))


if __name__ == "__main__":
    main()
