from importlib import import_module

import pytest


@pytest.fixture
def similarity():
    try:
        return import_module("app.nlp.similarity")
    except ImportError as exc:
        pytest.fail(f"The NLP similarity component is not implemented: {exc}")


def _candidate(similarity, report_id, title, description, *, location_id=1, status="pending"):
    return similarity.SimilarityCandidate(
        report_id=report_id,
        title=title,
        description=description,
        location_id=location_id,
        status=status,
    )


def test_identical_text_scores_one_and_is_returned(similarity):
    query = similarity.ReportText("Broken classroom fan", "The ceiling fan is not working.")

    results = similarity.rank_candidates(
        query,
        [_candidate(similarity, 3, query.title, query.description)],
        location_id=1,
        threshold=0.5,
    )

    assert [(item.report_id, item.similarity) for item in results] == [(3, 1.0)]


def test_empty_query_and_empty_candidates_return_no_results(similarity):
    query = similarity.ReportText(" ", "\t")

    assert (
        similarity.rank_candidates(
            query,
            [_candidate(similarity, 1, "Broken fan", "Fan stopped")],
            location_id=1,
            threshold=0.1,
        )
        == []
    )
    assert (
        similarity.rank_candidates(
            similarity.ReportText("Broken fan", "Fan stopped"),
            [],
            location_id=1,
            threshold=0.1,
        )
        == []
    )


def test_empty_candidate_text_is_not_suggested_at_zero_threshold(similarity):
    results = similarity.rank_candidates(
        similarity.ReportText("Broken ceiling fan", "The fan is not working."),
        [_candidate(similarity, 1, " ", "\t")],
        location_id=1,
        threshold=0.0,
    )

    assert results == []


def test_only_same_location_unresolved_candidates_are_ranked(similarity):
    query = similarity.ReportText("Broken classroom fan", "The ceiling fan is not working.")
    candidates = [
        _candidate(similarity, 1, query.title, query.description),
        _candidate(similarity, 2, query.title, query.description, status="resolved"),
        _candidate(similarity, 3, query.title, query.description, location_id=2),
        _candidate(similarity, 4, query.title, query.description, status="in_progress"),
    ]

    results = similarity.rank_candidates(query, candidates, location_id=1, threshold=0.5)

    assert [item.report_id for item in results] == [1, 4]


def test_results_use_threshold_then_deterministic_score_and_id_order(similarity):
    query = similarity.ReportText("ceiling fan broken", "fan does not work")
    candidates = [
        _candidate(similarity, 4, "unrelated plumbing", "sink leaks badly"),
        _candidate(similarity, 3, "ceiling fan", "fan does not work"),
        _candidate(similarity, 2, "ceiling fan", "fan does not work"),
    ]

    results = similarity.rank_candidates(query, candidates, location_id=1, threshold=0.4)

    assert [item.report_id for item in results] == [2, 3]
    assert all(0.0 <= item.similarity <= 1.0 for item in results)


def test_result_limit_cannot_exceed_documented_maximum(similarity):
    query = similarity.ReportText("fan broken", "fan not working")
    candidates = [
        _candidate(similarity, index, f"fan broken {index}", "fan not working")
        for index in range(1, 8)
    ]

    results = similarity.rank_candidates(query, candidates, location_id=1, threshold=0.0, limit=7)

    assert len(results) == 5


@pytest.mark.parametrize("threshold", [-0.1, 1.1, float("nan")])
def test_invalid_threshold_is_rejected(similarity, threshold):
    with pytest.raises(ValueError):
        similarity.rank_candidates(
            similarity.ReportText("Broken fan", "Fan stopped"),
            [],
            location_id=1,
            threshold=threshold,
        )
