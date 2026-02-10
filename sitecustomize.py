import os
import sys

# Ensure src/ is on sys.path so `python -m data.prepare_vcdb` works without PYTHONPATH.
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
