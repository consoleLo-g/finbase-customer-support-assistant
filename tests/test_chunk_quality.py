
import re
from collections import Counter, defaultdict

from backend.app.services.document_loader import load_all_pdfs
from backend.app.services.preprocessing import preprocess_documents
# from backend.app.services.chunking import chunk_documents

from backend.app.services.chunking import (
    chunk_documents,
    remove_table_of_contents,
)


MAX_CHUNK_SIZE = 700
MIN_REVIEW_LENGTH = 100

VALID_CHUNK_TYPES = {
    "policy",
    "faq",
    "table",
    "text",
}

# Financially significant numeric patterns:
# percentages, decimal values, and comma-separated amounts.
NUMBER_PATTERN = re.compile(
    r"(?<![A-Za-z])"
    r"(?:\d{1,3}(?:,\d{2,3})+|\d+)"
    r"(?:\.\d+)?"
    r"\s*%?"
)


def numeric_values(text):
    return {
        re.sub(r"\s+", "", value)
        for value in NUMBER_PATTERN.findall(text)
        if len(re.sub(r"\D", "", value)) >= 2
    }


def normalize_text(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def get_page_key(metadata):
    return (
        metadata.get("source"),
        metadata.get("page"),
    )


def audit_chunks(documents, chunks):
    issues = defaultdict(list)
    stats = Counter()

    chunks_by_page = defaultdict(list)

    # Group every chunk by its original PDF page.
    for chunk in chunks:
        metadata = chunk.get("metadata", {})
        chunks_by_page[get_page_key(metadata)].append(chunk)

    # --------------------------------------------------
    # 1. Structural validation of every chunk
    # --------------------------------------------------
    seen_ids = set()

    for chunk in chunks:
        chunk_id = chunk.get("id")
        content = chunk.get("content", "")
        metadata = chunk.get("metadata", {})

        source = metadata.get("source", "unknown")
        page = metadata.get("page", "unknown")
        location = f"{source}, page {page}, chunk {chunk_id}"

        if not content.strip():
            issues["empty_content"].append(location)

        if not chunk_id:
            issues["missing_id"].append(location)
        elif chunk_id in seen_ids:
            issues["duplicate_ids"].append(location)
        else:
            seen_ids.add(chunk_id)

        if not metadata.get("source"):
            issues["missing_source"].append(location)

        if not metadata.get("page"):
            issues["missing_page"].append(location)

        if len(content) > MAX_CHUNK_SIZE:
            issues["oversized_chunks"].append(
                f"{location}: {len(content)} characters"
            )

        if len(content.strip()) < MIN_REVIEW_LENGTH:
            issues["short_chunks"].append(
                f"{location}: {len(content.strip())} characters"
            )

        if not metadata.get("section"):
            issues["missing_section"].append(location)

        if metadata.get("chunk_type") not in VALID_CHUNK_TYPES:
            issues["invalid_chunk_type"].append(location)

        chunk_type = metadata.get("chunk_type")

        if chunk_type == "faq" and not re.match(
            r"^\s*Q\d{3,}\b",
            content,
            re.IGNORECASE,
        ):
            issues["invalid_faq_classification"].append(location)

        if chunk_type == "policy" and not re.match(
            r"^\s*Section\s+",
            metadata.get("section", ""),
            re.IGNORECASE,
        ):
            issues["invalid_policy_classification"].append(location)

    # --------------------------------------------------
    # 2. TOC contamination checks
    # --------------------------------------------------
    toc_patterns = [
        re.compile(r"\bTable of Contents\b", re.IGNORECASE),
        re.compile(r"\]\(#section[-_]", re.IGNORECASE),
    ]

    for chunk in chunks:
        content = chunk.get("content", "")
        metadata = chunk.get("metadata", {})

        for pattern in toc_patterns:
            if pattern.search(content):
                issues["possible_toc_content"].append(
                    f"{metadata.get('source')}, "
                    f"page {metadata.get('page')}, "
                    f"chunk {chunk.get('id')}"
                )
                break

    # --------------------------------------------------
    # 3. Exact duplicate content checks
    # --------------------------------------------------
    content_locations = defaultdict(list)

    for chunk in chunks:
        normalized = normalize_text(chunk.get("content", ""))

        if normalized:
            content_locations[normalized].append(chunk)

    for normalized, matching_chunks in content_locations.items():
        if len(matching_chunks) > 1:
            locations = [
                f"{c['metadata'].get('source')}:"
                f"{c['metadata'].get('page')}"
                for c in matching_chunks
            ]

            # issues["duplicate_content"].append(
            #     ", ".join(locations)
            # )

            preview = matching_chunks[0]["content"][:500]

            issues["duplicate_content"].append(
                f"Locations: {', '.join(locations)}\n"
                f"Content preview: {preview}"
            )

    # --------------------------------------------------
    # 4. Table validation and possible duplication
    # --------------------------------------------------
    for page_key, page_chunks in chunks_by_page.items():
        text_chunks = [
            c for c in page_chunks
            if c["metadata"].get("chunk_type") in {
                "policy",
                "faq",
                "text",
            }
        ]

        table_chunks = [
            c for c in page_chunks
            if c["metadata"].get("chunk_type") == "table"
        ]

        for table in table_chunks:
            content = table.get("content", "")
            rows = [
                row.strip()
                for row in content.splitlines()
                if row.strip()
            ]

            if not rows:
                issues["empty_tables"].append(str(page_key))
                continue

            # A table should retain a recognizable column header.
            if "|" not in rows[0]:
                issues["table_header_review"].append(
                    f"{page_key}: {rows[0][:120]}"
                )

            table_numbers = numeric_values(content)

            # Look for the same financial values in text chunks
            # from the same page.
            for text_chunk in text_chunks:
                text_numbers = numeric_values(
                    text_chunk.get("content", "")
                )

                if len(table_numbers) >= 3:
                    overlap = table_numbers.intersection(text_numbers)
                    ratio = len(overlap) / len(table_numbers)

                    if ratio >= 0.80:
                        issues["possible_table_duplication"].append(
                            f"{page_key}: table chunk "
                            f"{table['id']} overlaps text chunk "
                            f"{text_chunk['id']} "
                            f"({ratio:.0%} numeric overlap)"
                        )

    # --------------------------------------------------
    # 5. Numeric preservation by source page
    # --------------------------------------------------
    for document in documents:
        metadata = document.get("metadata", {})
        page_key = get_page_key(metadata)

        # original_text = document.get("content", "")

        # original_tables = "\n".join(
        #     document.get("tables", [])
        # )

        original_text = remove_table_of_contents(
            document.get("content", "")
        )

        original_tables = "\n".join(
            document.get("tables", [])
        )

        source_numbers = numeric_values(
            original_text + "\n" + original_tables
        )

        page_chunks = chunks_by_page.get(page_key, [])

        generated_text = "\n".join(
            chunk.get("content", "")
            for chunk in page_chunks
        )

        generated_numbers = numeric_values(generated_text)

        missing_numbers = source_numbers - generated_numbers

        if missing_numbers:
            issues["missing_numeric_values"].append(
                f"{page_key}: {sorted(missing_numbers)}"
            )

    # --------------------------------------------------
    # 6. Print audit summary
    # --------------------------------------------------
    print("\n========== CHUNK QUALITY AUDIT ==========")
    print("Source pages:", len(documents))
    print("Total chunks:", len(chunks))
    print("Chunks inspected:", sum(
        len(items) for items in chunks_by_page.values()
    ))

    print("\n========== ISSUE SUMMARY ==========")

    for issue_name, locations in issues.items():
        print(f"{issue_name}: {len(locations)}")

    print("\n========== REVIEW DETAILS ==========")

    for issue_name, locations in issues.items():
        if not locations:
            continue

        print(f"\n--- {issue_name.upper()} ---")

        for location in locations[:10]:
            print(location)

        if len(locations) > 10:
            print(f"... and {len(locations) - 10} more")

    # --------------------------------------------------
    # 7. Hard integrity assertions
    # --------------------------------------------------
    hard_failures = [
        "empty_content",
        "missing_id",
        "duplicate_ids",
        "missing_source",
        "missing_page",
        "oversized_chunks",
        "invalid_chunk_type",
    ]

    failures = {
        name: issues[name]
        for name in hard_failures
        if issues[name]
    }

    if failures:
        raise AssertionError(
            f"Hard chunk integrity failures: {failures}"
        )

    print("\nBasic structural integrity: PASSED")
    print("Review flags require manual investigation.")
    print("========== AUDIT COMPLETE ==========")


def main():
    documents = load_all_pdfs()
    processed_documents = preprocess_documents(documents)
    chunks = chunk_documents(processed_documents)

    audit_chunks(processed_documents, chunks)


if __name__ == "__main__":
    main()
