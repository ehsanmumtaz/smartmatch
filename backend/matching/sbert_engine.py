"""
SmartMatch SBERT Matching Engine
=================================
Core AI module implementing:

1. Context-Based Dynamic Weights (Supervisor's Algorithm)
   - Instead of role classification → lookup table
   - We directly measure how much the job description
     semantically aligns with each resume section type
   - Softmax of similarities = weights
   - Fully context-driven, no hardcoded numbers

2. Composite Resume Embedding
   - Weighted combination of skills + experience + education vectors

3. Blended Match Score
   - 40% semantic cosine similarity
   - 60% skill coverage (how many required skills user has)

4. SHAP Explainability
   - Per required-skill contribution score
   - Positive = user has it, Negative = user missing it
   - Natural language explanation generation
"""

import hashlib
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity as sklearn_cosine

# ─────────────────────────────────────────────────────────────
# LOAD SBERT MODEL — once at module level
# Runs when Django starts, not on every request
# Model: all-MiniLM-L6-v2
#   - 22M parameters, 6-layer transformer
#   - 384-dimensional output vectors
#   - Best balance of speed and accuracy for sentence similarity
# ─────────────────────────────────────────────────────────────
print("⏳ Loading SBERT model (all-MiniLM-L6-v2)...")
sbert_model = SentenceTransformer('all-MiniLM-L6-v2')
print("✅ SBERT model loaded successfully.")


# ─────────────────────────────────────────────────────────────
# SECTION PROTOTYPE TEXTS
# These describe what each resume section TYPE sounds like.
# We compare the job description against these to determine
# how much weight to give each section.
#
# Key insight: A job posting that says "10+ years required,
# led teams of 20" semantically resembles the experience
# prototype more than the skills prototype → higher exp weight
# ─────────────────────────────────────────────────────────────
_SECTION_PROTOTYPES = {
    'skills': (
        "technical skills programming languages frameworks libraries "
        "tools technologies proficiencies expertise stack tooling "
        "software proficient knowledge experience with familiar "
        "technologies used technical requirements must know"
    ),
    'experience': (
        "years of experience work experience professional background "
        "worked led managed built delivered implemented developed "
        "designed senior professional role responsibilities achievements "
        "employment history career positions held industry experience "
        "job history worked at company organization team"
    ),
    'education': (
        "education degree bachelor master phd qualification academic "
        "certified graduate university college diploma coursework "
        "graduation cgpa gpa computer science engineering academic "
        "background educational requirements degree required preferred"
    ),
}

# Pre-encode section prototypes at startup
# These never change so we compute once and reuse
print("⏳ Computing section prototype embeddings...")
_PROTOTYPE_EMBEDDINGS = {
    section: sbert_model.encode(text, convert_to_numpy=True)
    for section, text in _SECTION_PROTOTYPES.items()
}
print("✅ Section prototype embeddings ready.")

# ── Per-process caches (review item T8) ──────────────────────
# Skill names and job descriptions repeat across requests, so their
# embeddings / context weights are computed once and reused.
_SKILL_EMB_CACHE = {}      # skill name -> 384-dim vector
_WEIGHTS_CACHE = {}        # sha1(job description) -> weights dict

# ── Seniority fit (experience level of resume vs job) ────────
# Factors chosen on the 10 development seekers of the extended
# evaluation (never on the 20 test seekers).
_LEVEL_RANK = {'junior': 0, 'entry': 0, 'mid': 1, 'senior': 2, 'lead': 3}
SENIORITY_UNDER_ONE = 0.70   # job is one level above the candidate
SENIORITY_OVER_ONE = 0.90    # job is one level below the candidate
SENIORITY_FAR = 0.60         # two or more levels apart


def compute_seniority_factor(candidate_level, job_level):
    """Return (factor, relation) for the resume level vs the job level.
    Unknown levels give factor 1.0 (no adjustment)."""
    c = _LEVEL_RANK.get((candidate_level or '').lower())
    j = _LEVEL_RANK.get((job_level or '').lower())
    if c is None or j is None:
        return 1.0, 'unknown'
    d = j - c
    if d == 0:
        return 1.0, 'match'
    if d == 1:
        return SENIORITY_UNDER_ONE, 'under'
    if d == -1:
        return SENIORITY_OVER_ONE, 'over'
    return SENIORITY_FAR, ('far_under' if d > 0 else 'far_over')


def encode_skills_cached(skills: list) -> np.ndarray:
    """Encode skill names, reusing cached vectors (one batch for new names)."""
    if not skills:
        return np.zeros((0, 384))
    missing = [s for s in dict.fromkeys(skills) if s not in _SKILL_EMB_CACHE]
    if missing:
        for name, vec in zip(missing, encode_texts_batch(missing)):
            _SKILL_EMB_CACHE[name] = vec
    return np.vstack([_SKILL_EMB_CACHE[s] for s in skills])


# ─────────────────────────────────────────────────────────────
# CORE FUNCTIONS
# ─────────────────────────────────────────────────────────────

def encode_text(text: str) -> np.ndarray:
    """
    Encode a single text string into a 384-dimensional vector.

    Args:
        text: Any text string

    Returns:
        numpy array of shape (384,)
        Returns zero vector if text is empty
    """
    if not text or len(text.strip()) < 3:
        return np.zeros(384)
    return sbert_model.encode(text.strip(), convert_to_numpy=True)


def encode_texts_batch(texts: list) -> np.ndarray:
    """
    Encode a list of texts efficiently in a single batch.
    Much faster than calling encode_text() in a loop.

    Args:
        texts: List of text strings

    Returns:
        numpy array of shape (len(texts), 384)
    """
    if not texts:
        return np.zeros((0, 384))
    # Filter empty strings, keep track of indices
    cleaned = [t.strip() if t else '' for t in texts]
    return sbert_model.encode(cleaned, convert_to_numpy=True)


def cosine_sim(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """
    Compute cosine similarity between two vectors.
    Returns value in range [-1, 1] (usually 0 to 1 for text).
    """
    if np.all(vec_a == 0) or np.all(vec_b == 0):
        return 0.0
    return float(
        sklearn_cosine(
            vec_a.reshape(1, -1),
            vec_b.reshape(1, -1),
        )[0][0]
    )


# ─────────────────────────────────────────────────────────────
# CONTEXT-BASED DYNAMIC WEIGHTS (Supervisor's Algorithm)
# ─────────────────────────────────────────────────────────────

def compute_context_weights(job_description: str) -> dict:
    """
    Compute dynamic section weights based on job description content.

    Algorithm:
    1. Encode the job description with SBERT → 384-dim vector
    2. Compute cosine similarity with each section prototype
       - skills_sim:     how much the JD sounds like a skills-focused text
       - experience_sim: how much the JD emphasizes experience
       - education_sim:  how much the JD emphasizes academic credentials
    3. Apply softmax to normalize similarities into weights
       - Softmax ensures weights sum to exactly 1.0
       - Exponential function amplifies differences

    Why this is better than fixed weights:
    - A senior role with "8+ years required" → experience weight rises naturally
    - A role listing 15 specific technologies → skills weight rises naturally
    - An academic/research role → education weight rises naturally
    - No need to classify into predefined role categories
    - Works correctly for edge cases and unusual job descriptions

    Args:
        job_description: Full job description text

    Returns:
        dict with keys: skills, experience, education (summing to 1.0)
        Also includes 'raw_similarities' for transparency/debugging
    """
    if not job_description or len(job_description.strip()) < 20:
        # Default weights for empty/very short descriptions
        return {
            'skills':     0.50,
            'experience': 0.30,
            'education':  0.20,
            'method':     'default_fallback',
        }

    key = hashlib.sha1(job_description.strip().encode('utf-8')).hexdigest()
    cached = _WEIGHTS_CACHE.get(key)
    if cached is None:
        cached = _weights_from_embedding(encode_text(job_description))
        _WEIGHTS_CACHE[key] = cached
    return dict(cached)


def _weights_from_embedding(jd_embed: np.ndarray) -> dict:
    """Softmax of the job description's similarity to the three prototypes."""
    raw_similarities = {}
    for section, proto_embed in _PROTOTYPE_EMBEDDINGS.items():
        # Clip to [0, 1] — cosine can be slightly negative for unrelated texts
        raw_similarities[section] = max(0.0, cosine_sim(jd_embed, proto_embed))
    values = np.array([
        raw_similarities['skills'],
        raw_similarities['experience'],
        raw_similarities['education'],
    ])
    exp_values = np.exp(values)  # temperature 1.0 (standard softmax)
    softmax_weights = exp_values / np.sum(exp_values)
    return {
        'skills':              float(softmax_weights[0]),
        'experience':          float(softmax_weights[1]),
        'education':           float(softmax_weights[2]),
        'raw_similarities':    raw_similarities,
        'method':              'context_based_softmax',
    }


def warm_context_weights(descriptions: list) -> None:
    """Compute context weights for many job descriptions in one SBERT batch."""
    todo = {}
    for d in descriptions:
        if d and len(d.strip()) >= 20:
            k = hashlib.sha1(d.strip().encode('utf-8')).hexdigest()
            if k not in _WEIGHTS_CACHE:
                todo[k] = d.strip()
    if todo:
        for k, emb in zip(todo, encode_texts_batch(list(todo.values()))):
            _WEIGHTS_CACHE[k] = _weights_from_embedding(emb)


# ─────────────────────────────────────────────────────────────
# COMPOSITE RESUME EMBEDDING
# ─────────────────────────────────────────────────────────────

def compute_composite_embedding(
    skills_text: str,
    experience_text: str,
    education_text: str,
    weights: dict,
) -> np.ndarray:
    """
    Create a weighted composite embedding representing the full resume.

    Formula:
        composite = w_skills * skills_embed
                  + w_exp    * exp_embed
                  + w_edu    * edu_embed

    This single 384-dim vector represents the resume with appropriate
    emphasis based on what the job posting cares about.

    Args:
        skills_text:     Text from skills section of resume
        experience_text: Text from experience section
        education_text:  Text from education section
        weights:         Dict from compute_context_weights()

    Returns:
        numpy array of shape (384,)
    """
    skills_embed = encode_text(skills_text or '')
    exp_embed    = encode_text(experience_text or '')
    edu_embed    = encode_text(education_text or '')

    w_skills = weights.get('skills', 0.50)
    w_exp    = weights.get('experience', 0.30)
    w_edu    = weights.get('education', 0.20)

    composite = (
        w_skills * skills_embed +
        w_exp    * exp_embed +
        w_edu    * edu_embed
    )

    return composite


# ─────────────────────────────────────────────────────────────
# JOB EMBEDDING
# ─────────────────────────────────────────────────────────────

def compute_job_embedding(job) -> np.ndarray:
    """
    Compute SBERT embedding for a job listing.

    Strategy: Repeat required_skills 3 times so they dominate
    the embedding. Skills are the most important signal for
    matching, so we give them extra weight in the job vector.

    Args:
        job: JobListing model instance

    Returns:
        numpy array of shape (384,)
    """
    skills_text = ' '.join(job.required_skills) if job.required_skills else ''

    # Repeat skills 3x so SBERT pays more attention to them
    job_text = (
        f"{job.title} "
        f"{skills_text} {skills_text} {skills_text} "
        f"{job.description[:500]}"   # First 500 chars of description
    )

    return encode_text(job_text)


def get_or_compute_job_embedding(job) -> np.ndarray:
    """
    Return cached job embedding or compute and cache it.

    Caching strategy:
    - Embedding stored as JSON list in job.embedding field
    - Status tracked in job.embedding_status
    - Invalidated when job is edited (Phase 3 sets status to 'pending')
    """
    if job.embedding and job.embedding_status == 'completed':
        return np.array(job.embedding)

    # Compute fresh embedding
    job.embedding_status = 'computing'
    job.save(update_fields=['embedding_status'])

    try:
        embedding = compute_job_embedding(job)
        job.embedding        = embedding.tolist()  # numpy → JSON-serializable list
        job.embedding_status = 'completed'
        job.save(update_fields=['embedding', 'embedding_status'])
        return embedding
    except Exception as e:
        job.embedding_status = 'failed'
        job.save(update_fields=['embedding_status'])
        raise e


# ─────────────────────────────────────────────────────────────
# SKILL COVERAGE SCORE
# ─────────────────────────────────────────────────────────────

def compute_skill_coverage(user_skills: list, job_skills: list) -> float:
    """
    Compute what fraction of required job skills the user has.

    Method: Semantic matching (not exact string matching)
    - For each required job skill, compute similarity against all user skills
    - If max similarity >= 0.70, consider it covered
    - Coverage = matched_count / total_required

    Why semantic (not exact):
    - "PostgreSQL" and "MySQL" are both databases — similarity ~0.75
    - "Machine Learning" and "Deep Learning" overlap — similarity ~0.82
    - "React" and "React.js" match perfectly — similarity ~0.99

    Args:
        user_skills: List of canonical skill names from user's resume
        job_skills:  List of required skills from job posting

    Returns:
        float in [0.0, 1.0]
        0.0 = no skills match
        1.0 = all required skills covered
    """
    if not job_skills:
        return 1.0  # No requirements = perfect coverage
    if not user_skills:
        return 0.0  # No user skills = zero coverage

    # Encode all skills (cached across requests)
    user_embeds = encode_skills_cached(user_skills)  # shape: (n_user, 384)
    job_embeds  = encode_skills_cached(job_skills)   # shape: (n_job, 384)

    matched = 0
    for job_embed in job_embeds:
        # Compare this job skill against ALL user skills at once
        sims = sklearn_cosine(
            job_embed.reshape(1, -1),
            user_embeds,
        )[0]  # shape: (n_user,)

        max_sim = float(np.max(sims))

        # Threshold: 0.70 similarity = "covered"
        if max_sim >= 0.70:
            matched += 1

    return matched / len(job_skills)


# ─────────────────────────────────────────────────────────────
# BLENDED MATCH SCORE
# ─────────────────────────────────────────────────────────────

def compute_blended_score(
    semantic_score: float,
    skill_coverage: float,
    seniority_factor: float = 1.0,
) -> float:
    """
    Final match score blending semantic and skill coverage.

    Formula:
        score = 0.40 * semantic_score + 0.60 * skill_coverage * 100

    Why this blend:
    - Pure semantic (cosine similarity) is noisy for short texts
    - Pure skill matching misses semantic relationships
    - 60% skill coverage anchors the score to actual skill matches
    - 40% semantic captures resume-job compatibility beyond skills

    Args:
        semantic_score: cosine similarity * 100 (0-100)
        skill_coverage: fraction of required skills covered (0.0-1.0)

    Returns:
        float in [0.0, 100.0]
    """
    blended = (0.40 * semantic_score) + (0.60 * skill_coverage * 100)
    return round(min(blended, 100.0) * seniority_factor, 2)


# ─────────────────────────────────────────────────────────────
# SHAP EXPLAINABILITY
# ─────────────────────────────────────────────────────────────

def compute_shap_explanations(
    user_skills: list,
    job_skills: list,
    match_score: float,
) -> tuple[list, str]:
    """
    Compute SHAP-style per-skill contribution scores.

    Method: For each REQUIRED job skill:
    - Find the most similar skill in the user's profile
    - If similarity >= 0.70: positive contribution (user has it)
    - If similarity < 0.70: negative contribution (user is missing it)
    - Contribution magnitude based on similarity * 0.20

    Only required job skills are shown — not all user skills.
    This is the correct framing: "Job needs X, do you have it?"

    Args:
        user_skills: Canonical skill names from user's resume
        job_skills:  Required skills from job posting
        match_score: Final blended score (for explanation text)

    Returns:
        (shap_values, explanation_text)

        shap_values: list of dicts [{skill, value, similarity, has_skill}]
        explanation_text: "Your 87% score is driven by Python (+0.20)..."
    """
    if not job_skills:
        return [], f"Match score: {round(match_score)}%."

    if not user_skills:
        return [], (
            f"Your {round(match_score)}% score is based on overall "
            f"profile similarity. Upload your resume for skill-level insights."
        )

    # Encode all skills (cached across requests)
    user_embeds = encode_skills_cached(user_skills)  # (n_user, 384)
    job_embeds  = encode_skills_cached(job_skills)   # (n_job, 384)

    shap_values = []

    for i, job_skill in enumerate(job_skills):
        job_embed = job_embeds[i]

        # Find best matching user skill
        sims = sklearn_cosine(
            job_embed.reshape(1, -1),
            user_embeds,
        )[0]

        max_sim     = float(np.max(sims))
        best_idx    = int(np.argmax(sims))
        best_match  = user_skills[best_idx]

        has_skill = max_sim >= 0.70

        if has_skill:
            # Positive: user covers this requirement
            contribution = round(max_sim * 0.20, 3)
        else:
            # Negative: user is missing this requirement
            contribution = round((max_sim - 0.80) * 0.20, 3)

        shap_values.append({
            'skill':       job_skill,
            'value':       contribution,
            'similarity':  round(max_sim, 3),
            'has_skill':   has_skill,
            'matched_with': best_match if has_skill else None,
        })

    # Sort: positive contributions first (descending), then negatives
    shap_values.sort(key=lambda x: x['value'], reverse=True)

    # ── Natural Language Explanation ──────
    positives = [s for s in shap_values if s['value'] > 0][:3]
    negatives = [s for s in shap_values if s['value'] <= 0][:3]

    parts = []

    if positives:
        pos_str = ', '.join(
            f"{s['skill']} (+{s['value']})"
            for s in positives
        )
        parts.append(
            f"Your {round(match_score)}% score is driven by {pos_str}"
        )
    else:
        parts.append(f"Your match score is {round(match_score)}%")

    if negatives:
        neg_str = ', '.join(s['skill'] for s in negatives)
        parts.append(f"key gaps include {neg_str}")

    explanation = '. '.join(parts) + '.'

    return shap_values[:10], explanation


# ─────────────────────────────────────────────────────────────
# FULL MATCH PIPELINE
# ─────────────────────────────────────────────────────────────

def run_full_match(resume_profile, job) -> dict:
    """
    Complete matching pipeline for one resume-job pair.

    Steps:
    1. Get user skills from resume profile
    2. Get job embedding (cached or compute fresh)
    3. Compute context-based dynamic weights from job description
    4. Build composite resume embedding using those weights
    5. Cosine similarity → semantic score
    6. Skill coverage score
    7. Blended final score
    8. SHAP explanations

    Args:
        resume_profile: ResumeProfile model instance
        job:            JobListing model instance

    Returns:
        dict with all match data
    """
    # Step 1: Get user skills
    user_skills = list(
        resume_profile.skills.values_list('canonical_name', flat=True)
    )

    # Step 2: Job embedding (cached)
    job_embedding = get_or_compute_job_embedding(job)

    # Step 3: Context-based dynamic weights
    weights = compute_context_weights(job.description)

    # Step 4: Composite resume embedding
    composite = compute_composite_embedding(
        skills_text=resume_profile.skills_text or ' '.join(user_skills),
        experience_text=resume_profile.experience_text or '',
        education_text=resume_profile.education_text or '',
        weights=weights,
    )

    # Step 5: Semantic score
    raw_similarity  = cosine_sim(composite, job_embedding)
    semantic_score  = raw_similarity * 100

    # Step 6: Skill coverage
    job_skills     = job.required_skills if job.required_skills else []
    skill_coverage = compute_skill_coverage(user_skills, job_skills)

    # Step 7: Blended score, adjusted for seniority fit
    factor, relation = compute_seniority_factor(
        getattr(resume_profile, 'experience_level', None),
        getattr(job, 'experience_level', None),
    )
    final_score = compute_blended_score(semantic_score, skill_coverage, factor)

    # Step 8: SHAP
    shap_values, explanation = compute_shap_explanations(
        user_skills,
        job_skills,
        final_score,
    )
    _add_points(shap_values, len(job_skills), factor)
    explanation += _seniority_note(relation, factor, resume_profile, job)

    return _result_dict(final_score, semantic_score, skill_coverage, weights,
                        factor, relation, shap_values, explanation, user_skills, job_skills)


def _score_color(score):
    return 'green' if score >= 70 else ('amber' if score >= 40 else 'red')


def _add_points(shap_values, n_required, factor):
    """Exact score points per required skill (Shapley value of the coverage term)."""
    if not n_required:
        return
    per_skill = 60.0 / n_required * factor
    for sv in shap_values:
        sv['points'] = round(per_skill, 1) if sv.get('has_skill') else 0.0
        sv['potential_points'] = 0.0 if sv.get('has_skill') else round(per_skill, 1)


_LEVEL_LABEL = {'junior': 'junior', 'entry': 'entry', 'mid': 'mid-level', 'senior': 'senior', 'lead': 'lead'}


def _seniority_note(relation, factor, resume_profile, job):
    if factor >= 1.0:
        return ''
    cl = _LEVEL_LABEL.get(getattr(resume_profile, 'experience_level', ''), 'your')
    jl = _LEVEL_LABEL.get(getattr(job, 'experience_level', ''), 'a different')
    why = 'asks for more experience than' if relation in ('under', 'far_under') else 'is more junior than'
    return (f" This {jl} job {why} your resume suggests ({cl} level), "
            f"so the score is reduced by {round((1 - factor) * 100)}%.")


def _result_dict(final_score, semantic_score, skill_coverage, weights, factor, relation,
                 shap_values, explanation, user_skills, job_skills):
    return {
        'match_score':    final_score,
        'semantic_score': round(semantic_score, 2),
        'skill_coverage': round(skill_coverage * 100, 2),
        'score_color':    _score_color(final_score),
        'weights_used':   {
            'skills':     round(weights['skills'], 3),
            'experience': round(weights['experience'], 3),
            'education':  round(weights['education'], 3),
            'method':     weights.get('method', 'context_based_softmax'),
            'seniority_factor': factor,
            'seniority_relation': relation,
        },
        'shap_values':   shap_values,
        'explanation':   explanation,
        'user_skills':   user_skills,
        'job_skills':    job_skills,
    }


# ─────────────────────────────────────────────────────────────
# BATCH RANKING (review item T8)
# ─────────────────────────────────────────────────────────────

def rank_jobs_for_profile(resume_profile, jobs, explain_top: int = 20) -> list:
    """
    Score many jobs for one resume in a single pass.

    Same scores as run_full_match(), but the resume sections and the
    user's skills are encoded once, job descriptions and skill names are
    encoded in batches (and cached), and SHAP explanations are built
    only for the best `explain_top` jobs.

    Returns a list of result dicts (with 'job' added), best first.
    """
    if not jobs:
        return []
    user_skills = list(resume_profile.skills.values_list('canonical_name', flat=True))
    sec_skills = encode_text(resume_profile.skills_text or ' '.join(user_skills))
    sec_exp = encode_text(resume_profile.experience_text or '')
    sec_edu = encode_text(resume_profile.education_text or '')

    warm_context_weights([j.description for j in jobs])
    encode_skills_cached(list(user_skills) + [s for j in jobs for s in (j.required_skills or [])])
    user_embeds = encode_skills_cached(user_skills)
    level = getattr(resume_profile, 'experience_level', None)

    out = []
    for job in jobs:
        try:
            job_embedding = get_or_compute_job_embedding(job)
            weights = compute_context_weights(job.description)
            composite = (weights.get('skills', 0.50) * sec_skills
                         + weights.get('experience', 0.30) * sec_exp
                         + weights.get('education', 0.20) * sec_edu)
            semantic_score = cosine_sim(composite, job_embedding) * 100
            job_skills = job.required_skills if job.required_skills else []
            if not job_skills:
                coverage = 1.0
            elif not user_skills:
                coverage = 0.0
            else:
                sims = sklearn_cosine(encode_skills_cached(job_skills), user_embeds)
                coverage = float(np.sum(sims.max(axis=1) >= 0.70)) / len(job_skills)
            factor, relation = compute_seniority_factor(level, job.experience_level)
            score = compute_blended_score(semantic_score, coverage, factor)
            r = _result_dict(score, semantic_score, coverage, weights, factor, relation,
                             [], None, user_skills, job_skills)
            r['job'] = job
            out.append(r)
        except Exception as e:
            print(f"Match error for job {job.pk}: {e}")

    out.sort(key=lambda r: r['match_score'], reverse=True)
    for r in out[:explain_top]:
        add_explanation(r, resume_profile)
    return out


def add_explanation(result: dict, resume_profile) -> dict:
    """Fill shap_values and explanation for one result from rank_jobs_for_profile()."""
    job = result['job']
    shap_values, explanation = compute_shap_explanations(
        result['user_skills'], result['job_skills'], result['match_score'])
    factor = result['weights_used'].get('seniority_factor', 1.0)
    _add_points(shap_values, len(result['job_skills']), factor)
    result['shap_values'] = shap_values
    result['explanation'] = explanation + _seniority_note(
        result['weights_used'].get('seniority_relation'), factor, resume_profile, job)
    return result
