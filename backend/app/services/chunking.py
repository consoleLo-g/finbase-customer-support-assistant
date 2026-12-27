import hashlib
import re
from collections import defaultdict

from langchain_text_splitters import RecursiveCharacterTextSplitter


CHUNK_SIZE = 700
CHUNK_OVERLAP = 100

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", ". ", "; ", " ", ""],
    length_function=len,
    keep_separator=True,
)

SECTION_PATTERN = re.compile(
    r"^\s*Section\s+([A-Za-z0-9][A-Za-z0-9._-]*)\s*[:.\-]\s*(.+?)\s*$",
    re.IGNORECASE,
)

# Recognizes FAQ identifiers such as Q001, Q002, etc.
FAQ_START_PATTERN = re.compile(
    r"^\s*(Q\d{3,})\b",
    re.IGNORECASE,
)


def is_toc_link(line: str) -> bool:
    stripped = line.strip()

    return bool(
        re.match(r"^[•●▪\-*]\s*\[", stripped)
        or re.search(r"\]\(#section[-_]", stripped, re.IGNORECASE)
    )


def remove_table_of_contents(text: str) -> str:
    """Remove a recognizable TOC block without removing body sections."""

    lines = text.splitlines()
    result = []
    inside_toc = False

    for line in lines:
        stripped = line.strip()

        if re.search(
            r"\bTable of Contents\b",
            stripped,
            re.IGNORECASE,
        ):
            inside_toc = True
            continue

        if inside_toc:
            match = SECTION_PATTERN.match(stripped)

            if match and not is_toc_link(stripped):
                inside_toc = False
                result.append(line)

            continue

        result.append(line)

    return "\n".join(result).strip()


def generate_chunk_id(source, page, chunk_type, chunk_index, content):
    raw_id = f"{source}|{page}|{chunk_type}|{chunk_index}|{content}"
    return hashlib.sha256(raw_id.encode("utf-8")).hexdigest()


def split_table(table_text: str, max_size=CHUNK_SIZE) -> list[str]:
    """Split a table by rows and repeat its header in each chunk."""

    rows = [
        row.strip()
        for row in table_text.splitlines()
        if row.strip()
    ]

    if not rows:
        return []

    header = rows[0]

    if len(rows) == 1:
        return [header]

    table_chunks = []
    current_rows = [header]

    for row in rows[1:]:
        candidate = "\n".join(current_rows + [row])

        if len(candidate) <= max_size:
            current_rows.append(row)
        else:
            if len(current_rows) > 1:
                table_chunks.append("\n".join(current_rows))

            # Keep the original header with the next data row.
            current_rows = [header, row]

            # An individual row can exceed the limit.
            if len("\n".join(current_rows)) > max_size:
                table_chunks.append("\n".join(current_rows))
                current_rows = [header]

    if len(current_rows) > 1:
        table_chunks.append("\n".join(current_rows))

    return table_chunks


def build_chunk(
    content,
    document_metadata,
    chunk_type,
    chunk_index,
    section=None,
):
    metadata = document_metadata.copy()

    if section:
        metadata["section"] = section

    source = str(metadata.get("source", "unknown"))
    page = int(metadata.get("page", 0))

    chunk_id = generate_chunk_id(
        source,
        page,
        chunk_type,
        chunk_index,
        content,
    )

    metadata["chunk_type"] = chunk_type
    metadata["chunk_index"] = chunk_index

    return {
        "id": chunk_id,
        "content": content,
        "metadata": metadata,
    }


def split_text_by_section(text: str, current_section=None):
    """Split page text into blocks while tracking the active section."""

    lines = text.splitlines()
    sections = []
    active_section = current_section
    current_lines = []

    for line in lines:
        stripped = line.strip()
        match = SECTION_PATTERN.match(stripped)

        if match and not is_toc_link(stripped):
            if current_lines:
                content = "\n".join(current_lines).strip()

                if content:
                    sections.append((active_section, content))

            active_section = (
                f"Section {match.group(1)}: {match.group(2)}"
            )
            current_lines = [line]

        else:
            current_lines.append(line)

    if current_lines:
        content = "\n".join(current_lines).strip()

        if content:
            sections.append((active_section, content))

    return sections, active_section


def split_faq_entries(text: str):
    """
    Split FAQ text into individual entries using IDs such as Q001.

    Returns None when no FAQ identifiers are found.
    """

    lines = text.splitlines()
    entries = []
    current_lines = []
    found_faq = False

    for line in lines:
        if FAQ_START_PATTERN.match(line):
            found_faq = True

            if current_lines:
                entry = "\n".join(current_lines).strip()

                if entry:
                    entries.append(entry)

            current_lines = [line]

        else:
            current_lines.append(line)

    if current_lines:
        entry = "\n".join(current_lines).strip()

        if entry:
            entries.append(entry)

    return entries if found_faq else None


def split_content_block(content: str):
    """
    Keep FAQ entries together when they fit within the chunk limit.
    Split oversized entries as a fallback.
    """

    faq_entries = split_faq_entries(content)

    if faq_entries is None:
        return text_splitter.split_text(content)

    chunks = []

    for entry in faq_entries:
        if len(entry) <= CHUNK_SIZE:
            chunks.append(entry)
        else:
            chunks.extend(text_splitter.split_text(entry))

    return chunks


def get_table_section(
    table_info,
    section_headings,
    inherited_section,
):
    """
    Find the closest preceding section heading for a table.

    Table bbox format: [x0, y0, x1, y1].
    Heading y represents the top coordinate of the heading.
    """

    if not table_info or not table_info.get("bbox"):
        return inherited_section

    table_y = table_info["bbox"][1]

    preceding_headings = [
        heading
        for heading in section_headings
        if heading.get("y", float("inf")) <= table_y
    ]

    if not preceding_headings:
        return inherited_section

    closest_heading = max(
        preceding_headings,
        key=lambda heading: heading["y"],
    )

    return closest_heading.get("section", inherited_section)


def chunk_documents(documents):
    """Create section-aware text and table chunks from page documents."""

    all_chunks = []
    active_sections = defaultdict(lambda: None)

    for document in documents:
        metadata = document.get("metadata", {})
        source = metadata.get("source", "unknown")

        page_text = document.get("content", "").strip()
        page_text = remove_table_of_contents(page_text)

        initial_section = active_sections[source]

        section_blocks, final_section = split_text_by_section(
            page_text,
            initial_section,
        )

        # Create ordinary text chunks.
        text_chunk_index = 0

        for section, block in section_blocks:
            text_parts = split_content_block(block)

            for text_part in text_parts:
                text_part = text_part.strip()

                if not text_part:
                    continue

                all_chunks.append(
                    build_chunk(
                        text_part,
                        metadata,
                        "text",
                        text_chunk_index,
                        section,
                    )
                )

                text_chunk_index += 1

        # Retain the final section for the next page.
        active_sections[source] = final_section

        # Associate each table with its own preceding heading.
        tables = document.get("tables", [])
        table_metadata = document.get("table_metadata", [])
        section_headings = document.get("section_headings", [])

        table_chunk_index = 0

        for table_index, table in enumerate(tables):
            table_info = (
                table_metadata[table_index]
                if table_index < len(table_metadata)
                else None
            )

            table_section = get_table_section(
                table_info,
                section_headings,
                initial_section,
            )

            table_parts = split_table(table)

            for table_part in table_parts:
                if not table_part.strip():
                    continue

                all_chunks.append(
                    build_chunk(
                        table_part,
                        metadata,
                        "table",
                        table_chunk_index,
                        table_section,
                    )
                )

                table_chunk_index += 1

    return all_chunks
