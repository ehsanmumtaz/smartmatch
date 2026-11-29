"""Resume parser tests: real PDF through the NLP pipeline, plus the extraction fixes."""
import os
from django.conf import settings
from resume_parser.nlp_pipeline import run_nlp_pipeline, extract_skills_from_text, infer_experience_level

KIT = os.path.join(settings.BASE_DIR, 'evaluation', 'kit_data')


def names(skills):
    return {s['canonical_name'] for s in skills}


def test_pipeline_parses_text_pdf():
    r = run_nlp_pipeline(os.path.join(KIT, 'data', 'resumes_pdf', 'EVAL-R01.pdf'))
    assert r['success'] is True
    assert {'Python', 'Django'} <= names(r['skills'])
    assert r['experience_level'] == 'junior'
    assert r['sections']


def test_pipeline_rejects_scanned_pdf():
    r = run_nlp_pipeline(os.path.join(KIT, 'test_files', 'scanned_resume.pdf'))
    assert r['success'] is False
    assert 'scanned' in r['error'].lower()


def test_no_double_counting_inside_longer_skills():
    found = names(extract_skills_from_text('Built services with Spring Boot, Node.js and Apache Spark.'))
    assert {'Spring Boot', 'Node.js', 'Apache Spark'} <= found
    assert not {'Spring', 'JavaScript', 'Apache'} & found


def test_new_taxonomy_entries():
    found = names(extract_skills_from_text('Manual testing, API testing, JMeter, firewalls, ETL, Maven and statistics.'))
    assert {'Manual Testing', 'API Testing', 'JMeter', 'Firewalls', 'ETL', 'Maven', 'Statistics'} <= found


def test_decimal_years_not_misread():
    assert infer_experience_level('', '1.5 years of experience in testing') == 'junior'
    assert infer_experience_level('', '6+ years of experience') == 'senior'
    assert infer_experience_level('', '3 years of experience') == 'mid'
