"""Resolve website chat settings from the process environment.

Credentials, provider addresses, and model names stay outside this repository.
"""
import os


def website_config():
    url = os.environ.get("SCMR_LLM_BASE_URL", "").strip()
    model = os.environ.get("SCMR_LLM_MODEL", "").strip()
    key = os.environ.get("SCMR_LLM_API_KEY", "").strip()
    if not url or not model or not key:
        raise ValueError("Website AI chat is not configured")
    return url, key, model
