import re
import spacy
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from pypdf import PdfReader

from .skill_taxonomy import (
    SKILL_TAXONOMY,
    SECTION_HEADINGS,
    SKIP_SECTION_HEADINGS,
    EDUCATION_KEYWORDS,
    EXPERIENCE_LEVEL_PATTERNS,
)

# ─────────────────────────────────────────
# Load models ONCE at module level
# ─────────────────────────────────────────
try:
    nlp = spacy.load('en_core_web_sm')
    print("✅ SpaCy model loaded")
except OSError:
    nlp = None
    print("❌ SpaCy model not found — run: python -m spacy download en_core_web_sm")

try:
    _stop_words = set(stopwords.words('english'))
except LookupError:
    _stop_words = set()
    print("❌ NLTK stopwords not found — run nltk.download('stopwords')")


# ─────────────────────────────────────────
# STEP 1: Extract text from PDF
# ─────────────────────────────────────────

def extract_text_from_pdf(file_path: str) -> tuple[str, bool]:
    """
    Extract text using PyMuPDF with visual reading order (sort=True).
    Falls back to pypdf if fitz is unavailable.
    """
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(file_path)
        pages_text = []
        for page in doc:
            # sort=True = top-to-bottom, left-to-right visual order
            text = page.get_text("text", sort=True)
            if text:
                pages_text.append(text)
        doc.close()
        full_text = '\n'.join(pages_text)
        if len(full_text.strip()) < 50:
            return '', False
        return full_text, True

    except ImportError:
        # Fallback to pypdf
        pass
    except Exception as e:
        print(f"PyMuPDF error: {e}")

    # pypdf fallback
    try:
        reader = PdfReader(file_path)
        pages_text = [page.extract_text() or '' for page in reader.pages]
        full_text = '\n'.join(pages_text)
        if len(full_text.strip()) < 50:
            return '', False
        return full_text, True
    except Exception as e:
        print(f"PDF extraction error: {e}")
        return '', False


# ─────────────────────────────────────────
# STEP 2: Preprocess text
# ─────────────────────────────────────────

def preprocess_text(text: str) -> tuple[str, list]:
    if not text:
        return '', []

    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    # Remove URLs — prevents false skill extraction from certificate links
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'www\.\S+',      ' ', text)
    # Remove email addresses from raw text
    text = re.sub(r'\S+@\S+\.\S+', ' ', text)
    text = text.strip()

    try:
        tokens = word_tokenize(text.lower())
    except Exception:
        tokens = text.lower().split()

    cleaned_tokens = [
        t for t in tokens
        if t.isalnum() and t not in _stop_words
    ]

    return text, cleaned_tokens


# ─────────────────────────────────────────
# Helper: strip URLs from a text block
# Used when processing section text before skill extraction
# ─────────────────────────────────────────

def _strip_urls(text: str) -> str:
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'www\.\S+',     ' ', text)
    return text


# ─────────────────────────────────────────
# STEP 3: Segment resume into sections
# ─────────────────────────────────────────

def segment_sections(text: str) -> dict:
    """
    Split resume text into logical sections.

    SKIP sections (hobbies, references, languages) are detected
    but their content is NOT stored — prevents hobby/personal
    interest mentions from being extracted as skills.

    For example:
      "Blockchain Technology" in Hobbies → NOT extracted as skill
      Certificate URLs with https://  → stripped before extraction
    """
    sections = {
        'skills':         '',
        'experience':     '',
        'education':      '',
        'projects':       '',
        'summary':        '',
        'certifications': '',
        'general':        '',
    }

    lines = text.split('\n')
    current_section = 'general'
    # When True, lines are discarded (hobbies, references, etc.)
    in_skip_section = False

    for line in lines:
        line_stripped = line.strip()
        if not line_stripped:
            continue

        line_lower = line_stripped.lower()

        # ── Check skip sections first ─────────────────────────
        # Hobbies, references, language skills are intentionally
        # ignored so personal interests don't appear as skills
        skip_detected = False
        for keywords in SKIP_SECTION_HEADINGS.values():
            for kw in keywords:
                if (
                    line_lower == kw
                    or line_lower.startswith(kw + ':')
                    or line_lower.startswith(kw + ' ')
                    or (len(line_stripped) < 50 and kw in line_lower)
                ):
                    skip_detected = True
                    break
            if skip_detected:
                break

        if skip_detected:
            in_skip_section = True
            continue

        # ── Check regular sections ────────────────────────────
        detected = None
        for section_name, keywords in SECTION_HEADINGS.items():
            for kw in keywords:
                if (
                    line_lower == kw
                    or line_lower.startswith(kw + ':')
                    or line_lower.startswith(kw + ' ')
                    or (len(line_stripped) < 50 and kw in line_lower)
                ):
                    detected = section_name
                    break
            if detected:
                break

        # Also detect ALL-CAPS short lines
        if not detected and line_stripped.isupper() and len(line_stripped) < 40:
            for section_name, keywords in SECTION_HEADINGS.items():
                for kw in keywords:
                    if kw in line_lower:
                        detected = section_name
                        break
                if detected:
                    break

            # Check CAPS skip sections too
            if not detected:
                for keywords in SKIP_SECTION_HEADINGS.values():
                    for kw in keywords:
                        if kw in line_lower:
                            detected = '__skip__'
                            break
                    if detected:
                        break

        if detected == '__skip__':
            in_skip_section = True
            continue
        elif detected:
            in_skip_section = False
            current_section = detected
        elif not in_skip_section:
            # Strip URLs from every line before storing in section
            clean_line = _strip_urls(line_stripped)
            sections[current_section] += clean_line + ' '

    return sections


# ─────────────────────────────────────────
# STEP 4: Extract skills
# ─────────────────────────────────────────

def extract_skills_from_text(text: str, section: str = 'general') -> list:
    if not text:
        return []

    found_skills = {}
    # Strip URLs again as an extra safety net
    text_lower = _strip_urls(text).lower()

    sorted_taxonomy = sorted(
        SKILL_TAXONOMY.items(),
        key=lambda x: len(x[0]),
        reverse=True,
    )

    for keyword, canonical in sorted_taxonomy:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, text_lower):
            # Blank out the matched words so a shorter keyword inside them
            # ("spring" in "spring boot", "js" in "node.js") is not counted again
            text_lower = re.sub(pattern, lambda m: ' ' * len(m.group()), text_lower)
            if canonical not in found_skills:
                found_skills[canonical] = {
                    'skill_name':     keyword,
                    'canonical_name': canonical,
                    'confidence':     1.0,
                    'source_section': section,
                }

    return list(found_skills.values())


def merge_skills(skills_by_section: dict) -> list:
    priority = ['skills', 'projects', 'experience', 'education', 'certifications', 'general']
    merged   = {}

    for section in priority:
        for skill in skills_by_section.get(section, []):
            name = skill['canonical_name']
            if name not in merged:
                confidence = 1.0 if section == 'skills' else 0.85
                merged[name] = {**skill, 'confidence': confidence}

    return list(merged.values())


# ─────────────────────────────────────────
# STEP 5: Infer experience level
# ─────────────────────────────────────────

def infer_experience_level(experience_text: str, full_text: str) -> str:
    combined = (experience_text + ' ' + full_text).lower()

    year_patterns = re.findall(
        r'(?<![\d.])(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?(?:experience|exp)',
        combined,
    )

    if year_patterns:
        max_years = max(float(y) for y in year_patterns)
        if max_years >= 5:
            return 'senior'
        elif max_years >= 2:
            return 'mid'
        else:
            return 'junior'

    for level, keywords in EXPERIENCE_LEVEL_PATTERNS.items():
        for kw in keywords:
            if kw in combined:
                return level

    return 'junior'


# ─────────────────────────────────────────
# STEP 6: Infer education degree
# ─────────────────────────────────────────

def infer_education_degree(education_text: str) -> str | None:
    if not education_text:
        return None

    text_lower = education_text.lower()

    priority_order = [
        'phd', 'ph.d', 'ph.d.', 'doctorate', 'doctor of',
        'masters', 'master of', 'msc', 'm.sc', 'm.sc.', 'mba',
        'bachelors', 'bachelor of', 'bsc', 'b.sc', 'bscs', 'bsit',
        'bsee', 'be', 'b.e', 'bs', 'undergraduate',
        'associate', 'diploma', 'certificate',
    ]

    for keyword in priority_order:
        if keyword in text_lower:
            return EDUCATION_KEYWORDS.get(keyword)

    return None


# ─────────────────────────────────────────
# MAIN PIPELINE FUNCTION
# ─────────────────────────────────────────

def run_nlp_pipeline(file_path: str) -> dict:
    result = {
        'success':          False,
        'raw_text':         '',
        'sections':         {},
        'skills':           [],
        'experience_level': 'unknown',
        'education_degree': None,
        'total_skills':     0,
        'error':            None,
    }

    # ── Step 1: Extract PDF text ──────────
    raw_text, extractable = extract_text_from_pdf(file_path)

    if not extractable:
        result['error'] = (
            'Could not extract text from this PDF. '
            'Please use a text-based PDF (not a scanned image). '
            'Try exporting your resume as PDF from Microsoft Word or Google Docs.'
        )
        return result

    result['raw_text'] = raw_text

    # ── Step 2: Preprocess ────────────────
    cleaned_text, tokens = preprocess_text(raw_text)

    # ── Step 3: Segment sections ──────────
    # segment_sections strips URLs and skips hobbies/references
    sections = segment_sections(raw_text)
    result['sections'] = sections

    # ── Step 4: Extract skills per section ─
    skills_by_section = {}
    for section_name, section_text in sections.items():
        if section_text.strip():
            skills_by_section[section_name] = extract_skills_from_text(
                section_text,
                section_name,
            )

    # Scan cleaned full text as general fallback
    skills_by_section['general'] = extract_skills_from_text(
        cleaned_text, 'general'
    )

    # ── Step 5: Merge and deduplicate ─────
    all_skills = merge_skills(skills_by_section)
    result['skills']       = all_skills
    result['total_skills'] = len(all_skills)

    # ── Step 6: Infer experience level ────
    result['experience_level'] = infer_experience_level(
        sections.get('experience', ''),
        raw_text,
    )

    # ── Step 7: Infer education degree ────
    result['education_degree'] = infer_education_degree(
        sections.get('education', ''),
    )

    result['success'] = True
    return result