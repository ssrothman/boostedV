"""Imported for its side effect: puts analysis/studies and analysis/plotting on sys.path for the script tests."""
import os
import sys

ANALYSIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('plotting', 'studies'):
    if os.path.join(ANALYSIS, d) not in sys.path:
        sys.path.insert(0, os.path.join(ANALYSIS, d))
