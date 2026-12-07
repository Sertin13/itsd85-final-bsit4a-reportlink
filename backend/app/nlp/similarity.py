"""Deterministic TF-IDF ranking for synthetic duplicate-detection inputs."""

from dataclasses import dataclass
from math import isfinite
from typing import Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MAX_CANDIDATES = 5
UNRESOLVED_STATUSES = frozenset({"pending", "in_progress"})


@dataclass(frozen=True)
class ReportText:
    title: str
    description: str


@dataclass(frozen=True)
class SimilarityCandidate(ReportText):
    report_id: int
    location_id: int
    status: str


@dataclass(frozen=True)
class SimilarityResult:
    report_id: int
    similarity: float


def _document(report: ReportText) -> str:
    return f"{report.title.strip()} {report.description.strip()}".strip()


def rank_candidates(
    query: ReportText,
    candidates: Sequence[SimilarityCandidate],
    *,
    location_id: int,
    threshold: float,
    limit: int = MAX_CANDIDATES,
) -> list[SimilarityResult]:
    """Return threshold-qualified same-location unresolved candidates by TF-IDF cosine score.

    Scikit-learn's default text preprocessing is retained: lowercase word analysis and its
    standard token pattern. The numeric threshold is required because no approved default exists.
    """
    if isinstance(threshold, bool) or not isfinite(threshold) or not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be a finite number between 0 and 1")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")

    eligible = [
        item
        for item in candidates
        if (
            item.location_id == location_id
            and item.status in UNRESOLVED_STATUSES
            and _document(item)
        )
    ]
    query_text = _document(query)
    if not query_text or not eligible:
        return []

    documents = [_document(item) for item in eligible]
    vectorizer = TfidfVectorizer()
    try:
        vectors = vectorizer.fit_transform([query_text, *documents])
    except ValueError as exc:
        if "empty vocabulary" in str(exc).lower():
            return []
        raise

    scores = cosine_similarity(vectors[0:1], vectors[1:]).ravel()
    results = [
        SimilarityResult(
            report_id=candidate.report_id,
            similarity=min(1.0, max(0.0, float(score))),
        )
        for candidate, score in zip(eligible, scores, strict=True)
        if float(score) >= threshold
    ]
    results.sort(key=lambda result: (-result.similarity, result.report_id))
    return results[: min(limit, MAX_CANDIDATES)]
