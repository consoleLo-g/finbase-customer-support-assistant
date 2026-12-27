
import re

CURRENCY_MARKER_PATTERN = re.compile(
    r"(?<![A-Za-z])(?:■|n|I)\s*(?=\d)"
)

def normalize_currency(text: str) -> str:
    """
    Interpret standalone corrupted currency markers as INR.

    Does not replace letters that are part of ordinary words.
    """

    if not text:
        return ""

    return CURRENCY_MARKER_PATTERN.sub("INR ", text)


def clean_text(text: str) -> str:
    """
    Clean extracted PDF text without changing its meaning.

    Preserves:
    - Headings
    - Section numbers
    - FAQ IDs
    - Financial values
    - Policy references
    - Table row boundaries
    """

    if not text:
        return ""

    # Normalize different line-ending formats
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Replace non-breaking spaces with regular spaces
    text = text.replace("\u00a0", " ")

    # Remove invisible zero-width characters
    text = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", text)

    # Remove soft hyphens
    text = text.replace("\u00ad", "")

    # Process each line separately
    lines = []

    for line in text.split("\n"):
        # Normalize spaces and tabs within a line
        line = re.sub(r"[ \t]+", " ", line)

        # Remove spaces at the beginning and end
        line = line.strip()

        lines.append(line)

    # Remove excessive consecutive blank lines
    cleaned_text = "\n".join(lines)
    cleaned_text = re.sub(r"\n{3,}", "\n\n", cleaned_text)

    return cleaned_text.strip()


# def preprocess_document(document: dict) -> dict:
#     """
#     Preprocess one page-level document while preserving metadata.
#     """

#     processed = document.copy()

#     processed["content"] = clean_text(
#         document.get("content", "")
#     )

#     processed["tables"] = [
#         clean_text(table)
#         for table in document.get("tables", [])
#         if table and clean_text(table)
#     ]

#     return processed

def preprocess_document(document: dict) -> dict:
    processed = document.copy()

    raw_content = document.get("content", "")

    # Preserve original extracted text
    processed["raw_content"] = raw_content

    # Clean extracted text
    cleaned_content = clean_text(raw_content)

    # Apply disclosed INR interpretation
    processed["content"] = normalize_currency(cleaned_content)

    processed["tables"] = [
        normalize_currency(clean_text(table))
        for table in document.get("tables", [])
        if table and clean_text(table)
    ]

    processed["metadata"] = {
        **document.get("metadata", {}),
        "currency": "INR",
        "currency_interpretation": "assumed_due_to_unreadable_source_symbol"
    }

    return processed


def preprocess_documents(documents: list) -> list:
    """
    Preprocess all extracted PDF pages.
    """

    processed_documents = []

    for document in documents:
        processed = preprocess_document(document)

        # Ignore pages with no usable content
        if processed["content"] or processed["tables"]:
            processed_documents.append(processed)

    return processed_documents
