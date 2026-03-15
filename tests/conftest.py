"""Pytest configuration."""

import os
from pathlib import Path
import sys

# Keep tests deterministic and independent from external services.
os.environ.setdefault("WORKSPACE_REPOSITORY_BACKEND", "memory")
os.environ.setdefault("LLM_BACKEND", "disabled")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
