"""
Fallback rule-based suggestions generator. Used automatically when no
ANTHROPIC_API_KEY is set, or if the Claude API call fails for any reason.
"""

ACTION_VERBS = [
    'Led', 'Built', 'Designed', 'Implemented', 'Optimized', 'Launched',
    'Reduced', 'Increased', 'Streamlined', 'Automated', 'Delivered'
]


def generate_rule_based_suggestions(resume_text, missing_keywords, grammar_issues, score_breakdown):
    suggestions = []

    # Keyword-based suggestions
    if missing_keywords:
        top_missing = missing_keywords[:8]
        suggestions.append({
            'category': 'Keywords',
            'priority': 'High',
            'suggestion': (
                f"Your resume is missing {len(missing_keywords)} important keyword(s) "
                f"from the job description, including: {', '.join(top_missing)}. "
                "Naturally incorporate these into your experience/skills sections "
                "where they genuinely apply."
            )
        })

    # Section-based suggestions
    section_info = score_breakdown.get('section_score', {})
    missing_sections = [
        s for s in ['summary', 'skills', 'experience', 'education', 'projects', 'certifications']
        if s not in section_info.get('found_sections', [])
    ]
    if missing_sections:
        suggestions.append({
            'category': 'Structure',
            'priority': 'Medium',
            'suggestion': (
                f"Consider adding these standard sections if relevant: {', '.join(missing_sections)}. "
                "ATS systems and recruiters expect clearly labeled sections."
            )
        })

    # Length suggestions
    length_info = score_breakdown.get('length_score', {})
    word_count = length_info.get('word_count', 0)
    if word_count < 300:
        suggestions.append({
            'category': 'Length',
            'priority': 'Medium',
            'suggestion': (
                f"Your resume is quite short ({word_count} words). Add more detail to your "
                "experience bullet points — quantify achievements with numbers, metrics, or outcomes."
            )
        })
    elif word_count > 1000:
        suggestions.append({
            'category': 'Length',
            'priority': 'Medium',
            'suggestion': (
                f"Your resume is long ({word_count} words). Trim to the most relevant/recent "
                "experience — aim for roughly 400-700 words (1 page for <10 yrs experience)."
            )
        })

    # Formatting suggestions
    formatting_info = score_breakdown.get('formatting_score', {})
    if formatting_info.get('risks'):
        for risk in formatting_info['risks']:
            suggestions.append({
                'category': 'Formatting',
                'priority': 'High',
                'suggestion': risk + ". Use plain text instead."
            })

    # Grammar-derived suggestions
    if grammar_issues:
        suggestions.append({
            'category': 'Writing Quality',
            'priority': 'Medium',
            'suggestion': (
                f"Found {len(grammar_issues)} writing issue(s) — see the Grammar Issues section below. "
                f"Try opening bullet points with strong action verbs like: {', '.join(ACTION_VERBS[:5])}."
            )
        })

    # Always include a quantification tip — one of the highest-impact resume improvements
    suggestions.append({
        'category': 'Impact',
        'priority': 'Low',
        'suggestion': (
            "Quantify your achievements wherever possible (e.g. \"Reduced page load time by 40%\" "
            "instead of \"Improved page load time\"). Numbers make accomplishments concrete and credible."
        )
    })

    return suggestions
