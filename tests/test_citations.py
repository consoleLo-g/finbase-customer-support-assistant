
from backend.app.services.llm_service import (
    extract_used_sources,
)


def test_valid_citations_are_preserved():
    sources = {
        "S1": {"source": "sample_1.pdf"},
        "S2": {"source": "sample_2.pdf"},
    }

    answer = (
        "The regular rate is 5.50% [S1]. "
        "The senior rate is 6.00% [S1, S2]."
    )

    cleaned_answer, cited_sources = extract_used_sources(
        answer,
        sources,
    )

    assert "[S1]" in cleaned_answer
    assert "[S1, S2]" in cleaned_answer
    assert len(cited_sources) == 2


def test_invalid_citations_are_removed():
    sources = {
        "S1": {"source": "sample_1.pdf"},
    }

    answer = (
        "The rate is 5.50% [S1]. "
        "Unsupported information [S99]."
    )

    cleaned_answer, cited_sources = extract_used_sources(
        answer,
        sources,
    )

    assert "[S1]" in cleaned_answer
    assert "[S99]" not in cleaned_answer
    assert len(cited_sources) == 1


def test_grouped_citations_are_validated():
    sources = {
        "S1": {"source": "sample_1.pdf"},
        "S2": {"source": "sample_2.pdf"},
    }

    answer = "The policy applies [S1, S2, S99]."

    cleaned_answer, cited_sources = extract_used_sources(
        answer,
        sources,
    )

    assert "[S1, S2]" in cleaned_answer
    assert "[S99]" not in cleaned_answer
    assert len(cited_sources) == 2


if __name__ == "__main__":
    test_valid_citations_are_preserved()
    test_invalid_citations_are_removed()
    test_grouped_citations_are_validated()

    print("All citation validation tests passed.")
