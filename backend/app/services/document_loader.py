from pathlib import Path
import re

import pymupdf


DATA_DIRECTORY = Path(__file__).resolve().parents[2] / "data"

CATEGORY_MAP = {
    "sample_1.pdf": "fixed_deposits_and_wealth",
    "sample_2.pdf": "payments_upi_and_refunds",
    "sample_3.pdf": "credit_cards",
    "sample_4.pdf": "savings_accounts_and_banking",
    "sample_5.pdf": "personal_loans",
    "sample_6.pdf": "kyc_compliance_and_security",
}

SECTION_HEADING_PATTERN = re.compile(
    r"^\s*Section\s+([A-Za-z0-9][A-Za-z0-9._-]*)\s*[:.\-]\s*(.+?)\s*$",
    re.IGNORECASE,
)


def extract_tables_with_regions(page):
    """Extract table text and retain each table's page coordinates."""

    tables = []
    table_metadata = []

    if not hasattr(page, "find_tables"):
        return tables, table_metadata

    try:
        table_finder = page.find_tables()

        for table_index, table in enumerate(table_finder.tables):
            rows = table.extract()

            if not rows:
                continue

            formatted_rows = [
                " | ".join(
                    str(cell).strip() if cell is not None else ""
                    for cell in row
                )
                for row in rows
            ]

            formatted_table = "\n".join(formatted_rows).strip()

            if not formatted_table:
                continue

            bbox = [float(value) for value in table.bbox]

            tables.append(formatted_table)
            table_metadata.append({
                "table_index": table_index,
                "bbox": bbox,
                "column_count": max(
                    (len(row) for row in rows),
                    default=0,
                ),
            })

    except Exception as error:
        print(f"Table extraction warning: {error}")

    return tables, table_metadata


def line_overlaps_table(line_bbox, table_regions):
    """Check whether a text line belongs to a detected table."""

    line_rect = pymupdf.Rect(line_bbox)

    if line_rect.is_empty:
        return False

    line_area = line_rect.get_area()

    if line_area <= 0:
        return False

    center = line_rect.tl + (line_rect.br - line_rect.tl) * 0.5

    for table_rect in table_regions:
        if table_rect.contains(center):
            return True

        intersection = line_rect & table_rect

        if intersection.is_empty:
            continue

        if intersection.get_area() / line_area >= 0.50:
            return True

    return False


def extract_page_text_and_headings(page, table_regions):
    """
    Extract ordinary text and record section-heading positions.

    Heading positions allow tables to be associated with the
    closest preceding section on the same page.
    """

    page_data = page.get_text("dict", sort=True)

    extracted_lines = []
    section_headings = []
    removed_lines = 0

    for block in page_data.get("blocks", []):
        if block.get("type") != 0:
            continue

        for line in block.get("lines", []):
            line_bbox = line.get("bbox")

            if not line_bbox:
                continue

            if line_overlaps_table(line_bbox, table_regions):
                removed_lines += 1
                continue

            line_text = "".join(
                span.get("text", "")
                for span in line.get("spans", [])
            ).strip()

            if not line_text:
                continue

            extracted_lines.append(line_text)

            match = SECTION_HEADING_PATTERN.match(line_text)

            if match:
                section_headings.append({
                    "section": (
                        f"Section {match.group(1)}: {match.group(2)}"
                    ),
                    "y": float(line_bbox[1]),
                })

    return (
        "\n".join(extracted_lines).strip(),
        section_headings,
        removed_lines,
    )


def load_pdf(pdf_path: Path):
    """Extract page-wise text, tables, and positional metadata."""

    documents = []
    pdf = pymupdf.open(pdf_path)

    try:
        for page_index, page in enumerate(pdf):
            tables, table_metadata = extract_tables_with_regions(page)

            table_regions = [
                pymupdf.Rect(item["bbox"])
                for item in table_metadata
            ]

            if hasattr(page, "find_tables"):
                (
                    page_text,
                    section_headings,
                    removed_lines,
                ) = extract_page_text_and_headings(
                    page,
                    table_regions,
                )
            else:
                page_text = page.get_text("text", sort=True).strip()
                section_headings = []
                removed_lines = 0

            if removed_lines:
                print(
                    f"  Page {page_index + 1}: "
                    f"excluded {removed_lines} table text lines"
                )

            if not page_text and not tables:
                continue

            documents.append({
                "content": page_text,
                "tables": tables,
                "table_metadata": table_metadata,
                "section_headings": section_headings,
                "metadata": {
                    "source": pdf_path.name,
                    "page": page_index + 1,
                    "category": CATEGORY_MAP.get(
                        pdf_path.name,
                        "general",
                    ),
                },
            })

    finally:
        pdf.close()

    return documents


def load_all_pdfs():
    """Load every PDF present in the data directory."""

    all_documents = []
    pdf_files = sorted(DATA_DIRECTORY.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {DATA_DIRECTORY}"
        )

    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")

        documents = load_pdf(pdf_path)
        all_documents.extend(documents)

        print(
            f"Extracted {len(documents)} pages "
            f"from {pdf_path.name}"
        )

    return all_documents
