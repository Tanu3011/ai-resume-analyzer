"""
Generates improvement suggestions using the Claude API (Anthropic).
Falls back automatically to rule-based suggestions (rule_based_suggestions.py)
if no API key is configured or if the API call fails for any reason — so the
app never breaks.
"""
import os
import json
from rule_based_suggestions import generate_rule_based_suggestions

ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')

SYSTEM_PROMPT = """You are an expert resume reviewer and career coach. You will be \
given a resume's text, its ATS score breakdown, missing keywords versus a job \
description, and detected grammar/writing issues. Generate specific, actionable \
improvement suggestions.

Respond ONLY with a valid JSON array (no markdown, no preamble, no code fences). \
Each item must be an object with exactly these keys:
- "category": one of "Keywords", "Structure", "Length", "Formatting", "Writing Quality", "Impact"
- "priority": one of "High", "Medium", "Low"
- "suggestion": a specific, actionable suggestion (2-3 sentences max), referencing \
actual content from the resume where possible rather than generic advice.

Return 4-7 suggestions total, ordered by priority (High first). Be concrete — \
reference specific bullet points, missing skills, or phrasing from the resume \
rather than generic tips."""


def generate_suggestions(resume_text, missing_keywords, grammar_issues, score_breakdown):
    if not ANTHROPIC_API_KEY:
        return generate_rule_based_suggestions(
            resume_text, missing_keywords, grammar_issues, score_breakdown
        )

    try:
        return _generate_with_claude(
            resume_text, missing_keywords, grammar_issues, score_breakdown
        )
    except Exception as e:
        # Never let an API failure break the app — fall back gracefully
        print(f"[suggestions.py] Claude API call failed, using rule-based fallback: {e}")
        return generate_rule_based_suggestions(
            resume_text, missing_keywords, grammar_issues, score_breakdown
        )


def _generate_with_claude(resume_text, missing_keywords, grammar_issues, score_breakdown):
    import anthropic

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    # Trim resume text to keep prompt size reasonable
    trimmed_resume = resume_text[:6000]

    grammar_summary = [g['message'] for g in grammar_issues[:10]]

    user_content = f"""RESUME TEXT:
{trimmed_resume}

ATS SCORE BREAKDOWN:
{json.dumps(score_breakdown, indent=2)}

MISSING KEYWORDS (vs job description):
{', '.join(missing_keywords) if missing_keywords else 'None / no job description provided'}

DETECTED WRITING/GRAMMAR ISSUES:
{json.dumps(grammar_summary, indent=2) if grammar_summary else 'None found'}

Generate the suggestions JSON now."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}]
    )

    raw_text = "".join(
        block.text for block in response.content if block.type == "text"
    ).strip()

    # Strip accidental code fences just in case
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()

    suggestions = json.loads(raw_text)

    # Basic validation — ensure expected shape, else fall back
    if not isinstance(suggestions, list) or not all(
        isinstance(s, dict) and 'category' in s and 'priority' in s and 'suggestion' in s
        for s in suggestions
    ):
        raise ValueError("Unexpected response shape from Claude API")

    return suggestions
