
from collections import Counter

from backend.app.services.document_loader import load_all_pdfs


def main():
    documents = load_all_pdfs()

    total_tables = 0
    pages_with_tables = 0
    pages_with_text = 0

    for document in documents:
        tables = document.get("tables", [])
        content = document.get("content", "")

        total_tables += len(tables)

        if tables:
            pages_with_tables += 1

        if content.strip():
            pages_with_text += 1

    print("\n========== EXTRACTION AUDIT ==========")

    print("Total pages:", len(documents))
    print("Pages with ordinary text:", pages_with_text)
    print("Pages containing tables:", pages_with_tables)
    print("Total extracted tables:", total_tables)

    source_counts = Counter(
        document["metadata"]["source"]
        for document in documents
    )

    print("\nPages per PDF:")

    for source, count in source_counts.items():
        print(f"{source}: {count}")

    # Inspect the first page of sample_1.pdf.
    sample = next(
        (
            document for document in documents
            if document["metadata"]["source"] == "sample_1.pdf"
            and document["metadata"]["page"] == 1
        ),
        None,
    )

    if sample:
        print("\n========== SAMPLE PAGE 1 ==========")

        print("\nOrdinary text:")
        print(sample["content"][:2000])

        print("\nExtracted tables:")

        for index, table in enumerate(sample["tables"], start=1):
            print(f"\n--- TABLE {index} ---")
            print(table)

    assert len(documents) == 152
    assert pages_with_text > 0
    assert total_tables > 0

    print("\nExtraction checks passed.")


if __name__ == "__main__":
    main()
