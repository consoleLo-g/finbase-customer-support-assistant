
from backend.app.services.rag_service import answer_question


# Each test question targets one of the six FinBase PDF documents.
TEST_CASES = [
    {
        "name": "Fixed Deposits & Wealth Products",
        "question": (
            "What are the interest rates for FinBase fixed "
            "deposits for regular and senior citizens?"
        ),
        "expected_source": "sample_1.pdf",
    },
    {
        "name": "Payments, UPI & Refund Settlement",
        "question": (
            "What are the rules for failed UPI payments "
            "and refund settlement timelines?"
        ),
        "expected_source": "sample_2.pdf",
    },
    {
        "name": "Credit Cards",
        "question": (
            "What are the annual membership fees and "
            "other charges for FinBase credit cards?"
        ),
        "expected_source": "sample_3.pdf",
    },
    {
        "name": "Savings Accounts & Banking Operations",
        "question": (
            "What interest rates does FinBase offer on "
            "savings account balance slabs?"
        ),
        "expected_source": "sample_4.pdf",
    },
    {
        "name": "Personal Loans",
        "question": (
            "What are the available personal loan amounts "
            "and permitted repayment tenures?"
        ),
        "expected_source": "sample_5.pdf",
    },
    {
        "name": "KYC, Compliance & Security",
        "question": (
            "What documents and verification steps are "
            "required for FinBase customer KYC?"
        ),
        "expected_source": "sample_6.pdf",
    },
]


def test_all_pdf_documents():
    print("\n========== FINBASE RAG EVALUATION ==========")

    passed = 0
    failed = 0

    for index, test_case in enumerate(TEST_CASES, start=1):
        print(f"\n{'=' * 60}")
        print(f"TEST {index}: {test_case['name']}")
        print(f"{'=' * 60}")

        question = test_case["question"]
        expected_source = test_case["expected_source"]

        print("Question:", question)

        try:
            result = answer_question(question)

            print("Answer:", result["answer"])
            print("Abstained:", result["abstained"])
            print("Retrieved chunks:", result["retrieved_chunks"])

            print("\nSources:")
            for source in result["sources"]:
                print(
                    f"- {source['source']} | "
                    f"Page: {source['page']} | "
                    f"Section: {source['section']}"
                )

            # Basic response validation.
            assert result["success"] is True, (
                "RAG request was unsuccessful."
            )

            assert result["abstained"] is False, (
                "The assistant abstained despite the expected "
                "document being available."
            )

            assert result["answer"], "Answer is empty."

            assert result["retrieved_chunks"] > 0, (
                "No evidence chunks were retrieved."
            )

            # Verify that the expected PDF appears in the citations.
            cited_sources = {
                source["source"]
                for source in result["sources"]
            }

            assert expected_source in cited_sources, (
                f"Expected {expected_source} in citations, "
                f"but received {cited_sources}."
            )

            # Additional checks for the Fixed Deposit rate table.
            if expected_source == "sample_1.pdf":
                expected_values = [
                    "5.50%",
                    "6.00%",
                    "6.25%",
                    "6.75%",
                    "7.50%",
                    "8.00%",
                    "7.25%",
                    "7.75%",
                    "7.00%",
                ]

                for value in expected_values:
                    assert value in result["answer"], (
                        f"Expected FD rate {value} was missing."
                    )

            print("\nResult: PASSED")
            passed += 1

        except Exception as error:
            print("\nResult: FAILED")
            print("Reason:", error)
            failed += 1

    print("\n" + "=" * 60)
    print("FINAL EVALUATION SUMMARY")
    print("=" * 60)
    print("Total tests:", len(TEST_CASES))
    print("Passed:", passed)
    print("Failed:", failed)

    assert failed == 0, (
        f"{failed} out of {len(TEST_CASES)} RAG tests failed."
    )

    print("\nAll RAG document coverage tests passed!")


if __name__ == "__main__":
    test_all_pdf_documents()
