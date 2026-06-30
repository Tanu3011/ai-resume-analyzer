"""
Grammar / writing-quality checks.

By default this uses lightweight regex/rule-based checks (zero external
dependencies). If you install `language_tool_python` (requires Java),
it will automatically be used instead for much more thorough grammar
checking — see the try/except below.
"""
import re

try:
    import language_tool_python
    _tool = language_tool_python.LanguageTool('en-US')
    USE_LANGUAGE_TOOL = True
except Exception:
    _tool = None
    USE_LANGUAGE_TOOL = False

WEAK_PHRASES = [
    'responsible for', 'duties included', 'worked on', 'helped with',
    'team player', 'hard worker', 'detail oriented', 'go-getter',
    'think outside the box', 'self-starter'
]

PASSIVE_PATTERN = re.compile(
    r'\b(was|were|is|are|been|being)\s+\w+ed\b', re.IGNORECASE
)

PERSONAL_PRONOUNS = re.compile(r'\b(I|me|my|mine)\b')


def check_grammar(text):
    if USE_LANGUAGE_TOOL:
        return _check_with_language_tool(text)
    return _check_with_rules(text)


def _check_with_language_tool(text):
    matches = _tool.check(text)
    issues = []
    for m in matches[:25]:  # cap to avoid overwhelming output
        issues.append({
            'message': m.message,
            'context': m.context,
            'suggestions': m.replacements[:3]
        })
    return issues


def _check_with_rules(text):
    issues = []
    sentences = re.split(r'(?<=[.!?])\s+', text)

    # Weak/cliché phrases
    lower_text = text.lower()
    for phrase in WEAK_PHRASES:
        if phrase in lower_text:
            issues.append({
                'message': f'Weak/overused phrase found: "{phrase}". Replace with a specific, quantified achievement.',
                'context': phrase,
                'suggestions': []
            })

    # Passive voice
    passive_matches = PASSIVE_PATTERN.findall(text)
    if len(passive_matches) > 3:
        issues.append({
            'message': f'Detected {len(passive_matches)} instances of passive voice. Prefer active voice (e.g. "Led the project" instead of "The project was led by me").',
            'context': '',
            'suggestions': []
        })

    # First-person pronouns (resumes should avoid "I", "me", "my")
    pronoun_matches = PERSONAL_PRONOUNS.findall(text)
    if len(pronoun_matches) > 2:
        issues.append({
            'message': f'Found {len(pronoun_matches)} first-person pronouns (I/me/my). Resumes typically omit these — start bullet points directly with action verbs.',
            'context': '',
            'suggestions': []
        })

    # Repeated words at start of consecutive bullet/sentences
    starters = [s.strip().split(' ')[0].lower() for s in sentences if s.strip()]
    repeated_starters = {}
    for s in starters:
        repeated_starters[s] = repeated_starters.get(s, 0) + 1
    overused = [w for w, c in repeated_starters.items() if c >= 4 and len(w) > 2]
    if overused:
        issues.append({
            'message': f'These words start many sentences/bullets: {", ".join(overused)}. Vary your action verbs for stronger impact.',
            'context': '',
            'suggestions': []
        })

    # Long sentences (readability)
    long_sentences = [s for s in sentences if len(s.split()) > 35]
    if long_sentences:
        issues.append({
            'message': f'{len(long_sentences)} sentence(s) are over 35 words. Break these into shorter, punchier statements.',
            'context': long_sentences[0][:80] + '...',
            'suggestions': []
        })

    return issues
