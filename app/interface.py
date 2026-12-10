"""Shared presentation for the six Streamlit views."""

from html import escape
from pathlib import Path

import streamlit as st


def apply_style() -> None:
    st.html(Path(__file__).with_name("interface.css"))


def page_header(title: str, subtitle: str, *, overview: bool = False) -> None:
    style = "cover" if overview else "masthead"
    st.html(
        f'<header class="ad-header {style}">'
        f'<p class="ad-context">Indian vehicle market <span>/</span> 2021–2025</p>'
        f'<h1>{escape(title)}</h1><p class="ad-summary">{escape(subtitle)}</p>'
        '</header>'
    )


def brand() -> None:
    st.html(
        '<div class="ad-brand"><span class="ad-mark" aria-hidden="true">≋</span>'
        '<span>AutoDemand <b>AI</b></span></div>'
    )
