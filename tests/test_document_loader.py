
from backend.app.services.document_loader import load_all_pdfs
from backend.app.services.preprocessing import preprocess_documents


# Stage 1: Extract PDF content
documents = load_all_pdfs()

print("\n========== EXTRACTION SUMMARY ==========")
print("Total extracted pages:", len(documents))


# Stage 2: Preprocess extracted content
processed_documents = preprocess_documents(documents)

print("\n========== PREPROCESSING SUMMARY ==========")
print("Total processed pages:", len(processed_documents))


# Inspect the first page
if processed_documents:
    first_document = processed_documents[0]

    print("\n========== FIRST PAGE METADATA ==========")
    print(first_document["metadata"])

    print("\n========== CLEANED TEXT PREVIEW ==========")
    print(first_document["content"][:2000])

    print("\n========== TABLE EXTRACTION ==========")
    print("Tables found:", len(first_document["tables"]))

    for index, table in enumerate(first_document["tables"][:2], start=1):
        print(f"\nTable {index}:")
        print(table[:1000])
