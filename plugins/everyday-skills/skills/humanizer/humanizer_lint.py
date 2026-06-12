"""
humanizer_lint.py — Programmatic AI-writing-pattern lint for prose drafts.

Pure-Python, no IO, no LLM calls. Returns (passed, violations).

This is the executable companion to the existing humanizer skill SKILL.md.
Skill is the editorial reference (Wikipedia 'Signs of AI writing'); this
module is the regex/heuristic gate that fires inside the pipeline.

Exposed surface:
    lint(text: str) -> tuple[bool, list[str]]

Violation strings are short identifiers, e.g.:
    'em_dash: contains em-dash'
    'curly_quote: “'
    'ai_vocab: tapestry'
    'copula_avoidance: stands as'
    'superficial_ing_tail: ending "highlighting Y"'
    'negative_parallelism: "not just X, but Y"'
    'sycophantic_opener: starts with "Great question"'

Memory anchors:
    feedback_humanizer_scope.md
"""

from __future__ import annotations

import re


# ---------------------------------------------------------------------------
# Em-dash + curly quotes (simple substring scans)
# ---------------------------------------------------------------------------
_EM_DASH = "—"

_CURLY_QUOTES = {
    "‘": "left-single",
    "’": "right-single",
    "“": "left-double",
    "”": "right-double",
}


# ---------------------------------------------------------------------------
# AI vocab tokens (case-insensitive whole-word match)
#
# Notes on weakened patterns (see Decisions in spec doc):
#   - "underscore" is included only as a verb; verb-only POS detection would
#     need spacy, so we match the bare word and accept that nominal usage
#     ("underscore character") will flag.  Card paragraphs almost never need
#     the noun, so false-positive rate is acceptable.
#   - "landscape" is flagged unconditionally per the spec's documented
#     simplification ("a simpler safe rule is: flag any 'landscape' use").
#     Concrete geographic uses ("Texan landscape") will also flag, but again
#     short card paragraphs rarely include that.
# ---------------------------------------------------------------------------
_AI_VOCAB: list[str] = [
    "testament",
    "pivotal",
    "vibrant",
    "tapestry",
    "underscore",
    "underscores",
    "underscoring",
    "underscored",
    "intricate",
    "nestled",
    "breathtaking",
    "showcase",
    "showcases",
    "showcasing",
    "foster",
    "fosters",
    "fostering",
    "fostered",
    "garner",
    "garners",
    "garnering",
    "garnered",
    "myriad",
    "delve",
    "delves",
    "delving",
    "delved",
    "realm",
    "realms",
    "landscape",
    "landscapes",
]


# ---------------------------------------------------------------------------
# Copula avoidance — exact phrase matches (case-insensitive)
# ---------------------------------------------------------------------------
_COPULA_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("stands as",  re.compile(r"\bstands as\b", re.IGNORECASE)),
    ("serves as",  re.compile(r"\bserves as\b", re.IGNORECASE)),
    ("marks the",  re.compile(r"\bmarks the\b", re.IGNORECASE)),
    ("sits as",    re.compile(r"\bsits as\b", re.IGNORECASE)),
]


# ---------------------------------------------------------------------------
# Superficial -ing tails
#
# Matches paragraphs ending with one of the deny-list -ing verbs followed by
# at most a few words, then a final period.  Anchored to end-of-paragraph so
# mid-sentence -ing verbs ("ensuring everyone arrives safely is hard.") don't
# trigger.
# ---------------------------------------------------------------------------
_ING_DENY_LIST: list[str] = [
    "highlighting",
    "ensuring",
    "reflecting",
    "marking",
    "creating",
    "showcasing",
    "cementing",
    "solidifying",
    "underscoring",
    "emphasizing",
    "symbolizing",
    "contributing",
    "fostering",
    "cultivating",
    "encompassing",
]
_SUPERFICIAL_ING_TAIL = re.compile(
    r",\s+(" + "|".join(_ING_DENY_LIST) + r")\b[^.]*\.\s*$",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Negative parallelism — "not just X, but Y" / "not only X, but Y"
#
# Single sentence scoped (no '.' between).  Allows arbitrary text between
# "not just" and "but".
# ---------------------------------------------------------------------------
_NEGATIVE_PARALLELISM = re.compile(
    r"\bnot\s+(just|only|merely|simply)\b[^.]*?\bbut\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Sycophantic openers — match at start of text only
# ---------------------------------------------------------------------------
_SYCOPHANTIC_OPENER = re.compile(
    r"^\s*(Great question|Of course|Certainly|Absolutely|What a\b)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def lint(text: str) -> tuple[bool, list[str]]:
    """
    Lint a paragraph for AI-writing tells.

    Parameters
    ----------
    text:
        The paragraph / reply / draft text to lint.

    Returns
    -------
    (passed, violations)
        passed     — True iff violations is empty.
        violations — list of short violation strings; empty on clean pass.

    Pure function — no IO, no LLM calls, deterministic.  Safe to use from any
    callsite including tests that must not make external calls.
    """
    violations: list[str] = []

    if not text:
        # Empty input is a vacuous pass; the caller will catch zero-length
        # via paragraph_lint's word-band check.
        return (True, violations)

    # --- Em-dash --------------------------------------------------------------
    if _EM_DASH in text:
        violations.append("em_dash: contains em-dash")

    # --- Curly quotes ---------------------------------------------------------
    for ch, label in _CURLY_QUOTES.items():
        if ch in text:
            violations.append(f"curly_quote: {label}")

    # --- AI vocab (whole-word, case-insensitive) ------------------------------
    # Compile once per call rather than at module import to keep the surface
    # introspectable for tests.
    seen_vocab: set[str] = set()
    for token in _AI_VOCAB:
        pattern = re.compile(r"\b" + re.escape(token) + r"\b", re.IGNORECASE)
        if pattern.search(text):
            # Collapse the inflection family to the lemma for the violation
            # label so callers see "ai_vocab: foster" not "ai_vocab: fostering"
            # when both could trip on the same draft.
            lemma = _lemma(token)
            if lemma in seen_vocab:
                continue
            seen_vocab.add(lemma)
            violations.append(f"ai_vocab: {lemma}")

    # --- Copula avoidance -----------------------------------------------------
    for label, pattern in _COPULA_PATTERNS:
        if pattern.search(text):
            violations.append(f"copula_avoidance: {label}")

    # --- Superficial -ing tail (paragraph-final only) -------------------------
    if _SUPERFICIAL_ING_TAIL.search(text):
        m = _SUPERFICIAL_ING_TAIL.search(text)
        verb = m.group(1).lower() if m else "?"
        violations.append(f'superficial_ing_tail: ending "{verb}"')

    # --- Negative parallelism -------------------------------------------------
    if _NEGATIVE_PARALLELISM.search(text):
        violations.append('negative_parallelism: "not just/only X, but Y"')

    # --- Sycophantic opener ---------------------------------------------------
    m = _SYCOPHANTIC_OPENER.match(text)
    if m:
        violations.append(f'sycophantic_opener: starts with "{m.group(1)}"')

    return (len(violations) == 0, violations)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Manual lemma map so violations collapse inflections into a single entry.
_LEMMA_MAP: dict[str, str] = {
    "underscore": "underscore", "underscores": "underscore",
    "underscoring": "underscore", "underscored": "underscore",
    "showcase": "showcase", "showcases": "showcase",
    "showcasing": "showcase",
    "foster": "foster", "fosters": "foster",
    "fostering": "foster", "fostered": "foster",
    "garner": "garner", "garners": "garner",
    "garnering": "garner", "garnered": "garner",
    "delve": "delve", "delves": "delve",
    "delving": "delve", "delved": "delve",
    "realm": "realm", "realms": "realm",
    "landscape": "landscape", "landscapes": "landscape",
}


def _lemma(token: str) -> str:
    """Collapse known inflections to a single lemma label."""
    return _LEMMA_MAP.get(token.lower(), token.lower())
