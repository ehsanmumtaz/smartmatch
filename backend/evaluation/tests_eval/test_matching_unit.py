"""Unit tests for the matching engine (no database needed)."""
import pytest
from matching import sbert_engine as E

JD = ('We are hiring a senior backend engineer with eight years of experience leading teams, '
      'strong Python and Django skills and a degree in computer science.')


def test_context_weights_sum_to_one():
    w = E.compute_context_weights(JD)
    s = w['skills'] + w['experience'] + w['education']
    assert abs(s - 1.0) < 1e-6


def test_context_weights_bounded_by_softmax_range():
    w = E.compute_context_weights(JD)
    for k in ('skills', 'experience', 'education'):
        assert 0.15 <= w[k] <= 0.58


def test_short_description_uses_defaults():
    w = E.compute_context_weights('short')
    assert (round(w['skills'], 2), round(w['experience'], 2), round(w['education'], 2)) == (0.50, 0.30, 0.20)


def test_coverage_edge_cases():
    assert E.compute_skill_coverage(['Python'], []) == 1.0
    assert E.compute_skill_coverage([], ['Python']) == 0.0
    assert E.compute_skill_coverage(['Python', 'Django'], ['Python', 'Django']) == 1.0


def test_coverage_partial():
    cov = E.compute_skill_coverage(['Python', 'Django'], ['Python', 'Kubernetes'])
    assert cov == pytest.approx(0.5)


def test_blended_score_formula_and_cap():
    assert E.compute_blended_score(50.0, 1.0) == pytest.approx(80.0)
    assert E.compute_blended_score(100.0, 1.0) == pytest.approx(100.0)
    assert E.compute_blended_score(0.0, 0.0) == pytest.approx(0.0)
