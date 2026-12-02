"""
utils/helper_functions.py
-------------------------
Small helpers shared by the whole project:

* Reading the Google API key (replaces Google Colab's `userdata.get('genai')`)
* Reading the model names
* Tiny formatting helpers used by the Streamlit UI

Where the API key is looked for (first match wins):
    1. Environment variable        (e.g. set in your terminal)
    2. A local `.env` file          (local development in VS Code)
    3. Streamlit secrets            (Streamlit Community Cloud deployment)

The key is NEVER written in the source code.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load the `.env` file that sits in the project root (if it exists).
# If the file does not exist this does nothing, so it is safe on Streamlit Cloud.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# Names accepted for the API key. "genai" was the Colab secret name in the notebook.
API_KEY_NAMES = ("GOOGLE_API_KEY", "GENAI_API_KEY", "genai")

# Defaults taken from the notebook (Step 3). They can be overridden with
# the GEMINI_MODEL / GEMINI_EMBEDDING_MODEL settings without touching the code.
DEFAULT_MODEL = "gemini-3.6-flash"
DEFAULT_EMBEDDING_MODEL = "gemini-embedding-001"


class MissingAPIKeyError(Exception):
    """Raised when no Google API key could be found."""


# ---------------------------------------------------------------------------
# Settings / API key
# ---------------------------------------------------------------------------
def _read_streamlit_secret(name):
    """Return a value from Streamlit secrets, or None if it is not available.

    `st.secrets` raises an error when no secrets file exists (normal during
    local development), so every failure is treated as "not found".
    """
    try:
        import streamlit as st

        value = st.secrets.get(name)
        return str(value).strip() if value else None
    except Exception:
        return None


def get_setting(names, default=None):
    """Look for a setting in environment variables first, then Streamlit secrets."""
    if isinstance(names, str):
        names = (names,)

    for name in names:
        value = os.getenv(name)
        if value and value.strip():
            return value.strip()

    for name in names:
        value = _read_streamlit_secret(name)
        if value:
            return value

    return default


def get_google_api_key():
    """Return the Google API key or raise MissingAPIKeyError with a clear message."""
    key = get_setting(API_KEY_NAMES)
    if not key:
        raise MissingAPIKeyError(
            "Google API key not found. For local use, copy `.env.example` to `.env` "
            "and set GOOGLE_API_KEY. On Streamlit Cloud, add GOOGLE_API_KEY under "
            "App settings -> Secrets."
        )
    return key


def has_api_key():
    """True if an API key is configured (used by the sidebar status)."""
    return get_setting(API_KEY_NAMES) is not None


def get_model_name():
    return get_setting("GEMINI_MODEL", DEFAULT_MODEL)


def get_embedding_model_name():
    return get_setting("GEMINI_EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL)


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------
def clamp_score(value):
    """Convert the model's match_score to a float between 0 and 100."""
    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(100.0, score))


def escape_markdown(text):
    """Escape characters that Streamlit would otherwise treat as formatting.

    A "$" in text such as "salary $5" can be rendered as LaTeX math by Streamlit.
    """
    return str(text).replace("$", "\\$")
