"""
ATS score calculation + missing keyword detection.
Pure rule-based / regex approach — no external AI API needed.
"""
import re

STOPWORDS = {
    'a', 'an', 'the', 'and', 'or', 'but', 'is', 'are', 'was', 'were', 'be',
    'been', 'being', 'to', 'of', 'in', 'on', 'at', 'for', 'with', 'by',
    'from', 'as', 'this', 'that', 'these', 'those', 'it', 'its', 'we',
    'you', 'your', 'our', 'will', 'shall', 'can', 'could', 'should',
    'would', 'may', 'might', 'must', 'have', 'has', 'had', 'do', 'does',
    'did', 'not', 'no', 'so', 'if', 'than', 'then', 'also', 'into',
    'about', 'over', 'after', 'before', 'such', 'their', 'they', 'who',
    'what', 'which', 'all', 'any', 'each', 'other', 'more', 'most',
    'some', 'including', 'etc', 'role', 'job', 'work', 'team', 'years',
    'year', 'experience', 'strong', 'good', 'ability', 'skills'
}

# Common ATS formatting red flags
FORMATTING_RISKS = [
    (r'\.(jpg|jpeg|png|gif)', 'Image files detected — ATS systems cannot read text inside images'),
]

# A baseline list of common professional/technical keywords used as a fallback
# signal when no job description is provided.
COMMON_RESUME_SECTIONS = [
    'experience', 'education', 'skills', 'summary', 'projects',
    'certifications', 'achievements', 'objective'
]


def _clean_words(text):
    words = re.findall(r"[A-Za-z][A-Za-z+#./-]{1,}", text.lower())
    return [w.strip('.,/-') for w in words if w.strip('.,/-') not in STOPWORDS and len(w.strip('.,/-')) > 1]


def _extract_keywords(text, top_n=40):
    """Extract candidate keywords using frequency + simple noun-ish heuristics."""
    words = _clean_words(text)
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1

    # Also capture multi-word technical terms (e.g. "machine learning")
    bigrams = re.findall(r"\b([A-Za-z][A-Za-z+#.-]+)\s+([A-Za-z][A-Za-z+#.-]+)\b", text.lower())
    bigram_phrases = {}
    for a, b in bigrams:
        if a in STOPWORDS or b in STOPWORDS:
            continue
        phrase = f"{a} {b}"
        bigram_phrases[phrase] = bigram_phrases.get(phrase, 0) + 1

    combined = {**freq, **bigram_phrases}
    sorted_keywords = sorted(combined.items(), key=lambda x: -x[1])
    return [kw for kw, _ in sorted_keywords[:top_n]]


def calculate_ats_score(resume_text, job_description=""):
    """
    Returns (overall_score 0-100, breakdown dict).
    Score is a weighted combination of:
      - keyword match with job description (if provided)
      - presence of standard resume sections
      - formatting risk checks
      - resume length sanity check
    """
    breakdown = {}
    resume_lower = resume_text.lower()

    # 1. Section presence (20 points)
    sections_found = [s for s in COMMON_RESUME_SECTIONS if s in resume_lower]
    section_score = round((len(sections_found) / len(COMMON_RESUME_SECTIONS)) * 20)
    breakdown['section_score'] = {
        'score': section_score,
        'max': 20,
        'found_sections': sections_found
    }

    # 2. Keyword match against job description (50 points) — only if JD provided
    if job_description.strip():
        jd_keywords = set(_extract_keywords(job_description, top_n=30))
        resume_words = set(_clean_words(resume_text))
        matched = [kw for kw in jd_keywords if all(w in resume_words for w in kw.split())]
        match_ratio = len(matched) / len(jd_keywords) if jd_keywords else 0
        keyword_score = round(match_ratio * 50)
    else:
        # No JD given — fall back to a neutral score
        keyword_score = 30
        jd_keywords = set()
        matched = []

    breakdown['keyword_score'] = {
        'score': keyword_score,
        'max': 50,
        'matched_count': len(matched),
        'total_keywords': len(jd_keywords)
    }

    # 3. Formatting risk check (15 points)
    formatting_penalty = 0
    risks_found = []
    for pattern, message in FORMATTING_RISKS:
        if re.search(pattern, resume_lower):
            formatting_penalty += 5
            risks_found.append(message)
    formatting_score = max(15 - formatting_penalty, 0)
    breakdown['formatting_score'] = {
        'score': formatting_score,
        'max': 15,
        'risks': risks_found
    }

    # 4. Length sanity check (15 points) — ideal resume: 300-800 words
    word_count = len(resume_text.split())
    if 300 <= word_count <= 800:
        length_score = 15
    elif 150 <= word_count < 300 or 800 < word_count <= 1100:
        length_score = 10
    else:
        length_score = 5
    breakdown['length_score'] = {
        'score': length_score,
        'max': 15,
        'word_count': word_count
    }

    total = section_score + keyword_score + formatting_score + length_score
    return min(total, 100), breakdown


def find_missing_keywords(resume_text, job_description=""):
    if not job_description.strip():
        return []

    jd_keywords = _extract_keywords(job_description, top_n=30)
    resume_words = set(_clean_words(resume_text))

    missing = []
    for kw in jd_keywords:
        kw_parts = kw.split()
        if not all(part in resume_words for part in kw_parts):
            missing.append(kw)

    return missing[:20]
