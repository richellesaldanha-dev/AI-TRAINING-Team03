from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
)
from xml.sax.saxutils import escape


def markdown_to_pdf(markdown_path, pdf_path):
    markdown_path = Path(markdown_path)
    pdf_path = Path(pdf_path)

    if not markdown_path.exists():
        raise FileNotFoundError(f"Markdown file not found: {markdown_path}")

    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    content = markdown_path.read_text(encoding="utf-8")

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="DocumentTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=20,
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#24527A"),
        spaceBefore=12,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="BodyTextCustom",
        parent=styles["BodyText"],
        leading=16,
        spaceAfter=8,
    ))

    story = []

    for line in content.splitlines():
        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))

        elif line.startswith("# "):
            story.append(
                Paragraph(escape(line[2:]), styles["DocumentTitle"])
            )
            story.append(HRFlowable(width="100%", thickness=1))
            story.append(Spacer(1, 12))

        elif line.startswith("## "):
            story.append(
                Paragraph(escape(line[3:]), styles["SectionHeading"])
            )

        elif line.startswith("### "):
            story.append(
                Paragraph(escape(line[4:]), styles["Heading3"])
            )

        elif line.startswith("- ") or line.startswith("* "):
            story.append(
                Paragraph(
                    "&#8226; " + escape(line[2:]),
                    styles["BodyTextCustom"],
                )
            )

        elif len(line) > 2 and line[0].isdigit() and line[1:3] == ". ":
            story.append(
                Paragraph(escape(line), styles["BodyTextCustom"])
            )

        else:
            story.append(
                Paragraph(escape(line), styles["BodyTextCustom"])
            )

    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50,
    )

    document.build(story)

    print(f"PDF generated successfully: {pdf_path}")

if __name__ == "__main__":
    documents = [
        ("knowledge_base/business_overview.md",
         "knowledge_base/documents/Business_Overview.pdf"),

        ("knowledge_base/delivery_sla_policy.md",
         "knowledge_base/documents/Delivery_SLA_Policy.pdf"),

        ("knowledge_base/cancellation_policy.md",
         "knowledge_base/documents/Cancellation_Policy.pdf"),

        ("knowledge_base/merchant_guidelines.md",
         "knowledge_base/documents/Merchant_Performance_Guidelines.pdf"),

        ("knowledge_base/courier_guidelines.md",
         "knowledge_base/documents/Courier_Operations_Guidelines.pdf"),
    ]

    for markdown_file, pdf_file in documents:
        markdown_to_pdf(markdown_file, pdf_file)
