"""Seniority-fit factor (added after the extended evaluation)."""
import pytest
from matching.sbert_engine import compute_seniority_factor, compute_blended_score


@pytest.mark.parametrize('cand,job,factor', [
    ('junior', 'entry', 1.0), ('mid', 'mid', 1.0), ('junior', 'mid', 0.7), ('senior', 'mid', 0.9),
    ('junior', 'senior', 0.6), ('senior', 'entry', 0.6), ('unknown', 'mid', 1.0), (None, 'lead', 1.0),
])
def test_factor(cand, job, factor):
    assert compute_seniority_factor(cand, job)[0] == factor


def test_factor_scales_blended_score():
    assert compute_blended_score(50.0, 1.0, 0.7) == pytest.approx(56.0)
