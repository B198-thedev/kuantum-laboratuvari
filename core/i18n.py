"""Lightweight bilingual (EN / TR) helpers for Kuantum Laboratuvarı."""

from __future__ import annotations

LANG_EN = "en"
LANG_TR = "tr"


def tr(lang: str, en_text: str, tr_text: str) -> str:
    """Return English text when lang == 'en', otherwise Turkish text."""
    return en_text if lang == LANG_EN else tr_text
