"""
Smoke tests for humanizer_lint.lint().

Covers each banned-pattern check + a clean-text passing case.  Pure-Python,
no external calls.
"""

import sys
from pathlib import Path

# Belt-and-suspenders: ensure the parent skill dir is on sys.path even if the
# conftest didn't run (e.g. file invoked directly).
_SKILL_DIR = Path(__file__).resolve().parent.parent
if str(_SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(_SKILL_DIR))

from humanizer_lint import lint  # noqa: E402


# ---------------------------------------------------------------------------
# Em-dash
# ---------------------------------------------------------------------------

def test_em_dash_blocked():
    text = "He painted the car" + "—" + "by hand in forty minutes."
    passed, violations = lint(text)
    assert not passed
    assert any("em_dash" in v for v in violations), violations


# ---------------------------------------------------------------------------
# Curly quotes
# ---------------------------------------------------------------------------

def test_curly_quote_blocked():
    text = "He said “smart” quotes are everywhere."
    passed, violations = lint(text)
    assert not passed
    assert any("curly_quote" in v for v in violations), violations


# ---------------------------------------------------------------------------
# AI vocab
# ---------------------------------------------------------------------------

def test_ai_vocab_blocked():
    text = "The film is a rich tapestry of emotion that grips you."
    passed, violations = lint(text)
    assert not passed
    assert any("tapestry" in v for v in violations), violations


def test_ai_vocab_multiple_tokens():
    """Multiple AI words present → all flagged."""
    text = "The pivotal scene shows a vibrant tapestry of human emotion."
    passed, violations = lint(text)
    assert not passed
    vocab_violations = [v for v in violations if v.startswith("ai_vocab:")]
    assert len(vocab_violations) >= 3, vocab_violations


# ---------------------------------------------------------------------------
# Copula avoidance
# ---------------------------------------------------------------------------

def test_copula_avoidance_blocked():
    text = "This film stands as a triumph of practical effects work."
    passed, violations = lint(text)
    assert not passed
    assert any("copula_avoidance" in v and "stands as" in v for v in violations), \
        violations


# ---------------------------------------------------------------------------
# Superficial -ing tail
# ---------------------------------------------------------------------------

def test_superficial_ing_tail_blocked():
    text = "He finished the painting in under an hour, highlighting his skill."
    passed, violations = lint(text)
    assert not passed
    assert any("superficial_ing_tail" in v for v in violations), violations


# ---------------------------------------------------------------------------
# Negative parallelism
# ---------------------------------------------------------------------------

def test_negative_parallelism_blocked():
    text = "It is not just a movie, but an experience that stays with you."
    passed, violations = lint(text)
    assert not passed
    assert any("negative_parallelism" in v for v in violations), violations


def test_negative_parallelism_not_only_variant():
    text = "Not only did he paint it, but he did so in forty minutes flat."
    passed, violations = lint(text)
    assert not passed
    assert any("negative_parallelism" in v for v in violations), violations


# ---------------------------------------------------------------------------
# Sycophantic opener
# ---------------------------------------------------------------------------

def test_sycophantic_opener_blocked():
    text = "Great question! Here is the answer you were looking for."
    passed, violations = lint(text)
    assert not passed
    assert any("sycophantic_opener" in v for v in violations), violations


# ---------------------------------------------------------------------------
# Clean text passes
# ---------------------------------------------------------------------------

def test_clean_text_passes():
    """A clean, simple paragraph should produce zero violations."""
    text = "He painted the entire car by hand and finished in forty minutes."
    passed, violations = lint(text)
    assert passed, f"Expected pass but got violations: {violations}"
    assert violations == []


def test_empty_text_passes():
    """Empty input is a vacuous pass (caller handles length)."""
    passed, violations = lint("")
    assert passed
    assert violations == []
