"""
Make humanizer_lint importable from this tests folder regardless of where
pytest is invoked from.
"""

import sys
from pathlib import Path

_SKILL_DIR = Path(__file__).resolve().parent.parent
if str(_SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(_SKILL_DIR))
