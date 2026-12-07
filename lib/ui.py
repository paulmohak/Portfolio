"""Shared page building blocks, so every page has the same header, cards and spacing."""
from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"
NAME = "Mohak Paul"
LINKEDIN = "https://www.linkedin.com/in/mohak-paul-9a3299293/"
GITHUB = "https://github.com/paulmohak"
EMAIL = "mailto:paulmohak.work@gmail.com"


@lru_cache(maxsize=1)
def _photo_uri() -> str | None:
    """assets/profile.jpg (or .png / .webp) as a data URI, or None if no photo is added yet."""
    for ext, mime in (("jpg", "jpeg"), ("jpeg", "jpeg"), ("png", "png"), ("webp", "webp")):
        p = ASSETS / f"profile.{ext}"
        if p.exists():
            return f"data:image/{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
    return None


def avatar(size: int, ring: bool = True) -> str:
    """Round profile photo with a gradient ring; falls back to initials."""
    uri = _photo_uri()
    inner = (f'<img src="{uri}" alt="{NAME}">' if uri
             else f'<span class="initials" style="font-size:{size * 0.36:.0f}px">MP</span>')
    return (f'<span class="avatar{" ring" if ring else ""}" style="width:{size}px;height:{size}px">'
            f"{inner}</span>")


def profile_chip() -> str:
    """Small photo + name pill, linked to LinkedIn. Sits at the top right of project pages."""
    return (f'<a class="chip" href="{LINKEDIN}" target="_blank" rel="noopener">{avatar(34, ring=False)}'
            f'<span><b>{NAME}</b><small>Data Analyst</small></span></a>')


def page_header(eyebrow: str, title: str, lede: str, actions: list[tuple[str, str]] | None = None):
    """Eyebrow + profile chip row, gradient title, lede paragraph, optional link buttons."""
    st.markdown(f'<div class="topbar"><span class="eyebrow">{escape(eyebrow)}</span>{profile_chip()}</div>',
                unsafe_allow_html=True)
    st.markdown(f'<h1 class="page-title">{escape(title)}</h1>', unsafe_allow_html=True)
    st.markdown(f'<p class="lede">{lede}</p>', unsafe_allow_html=True)
    if actions:
        st.markdown('<div class="actions">' + "".join(
            f'<a class="btn" href="{url}" target="_blank" rel="noopener">{escape(label)}'
            f'<span class="arr">↗</span></a>' for label, url in actions) + "</div>",
            unsafe_allow_html=True)


def section(title: str, subtitle: str | None = None):
    sub = f'<p class="section-sub">{escape(subtitle)}</p>' if subtitle else ""
    st.markdown(f'<div class="section"><h2>{escape(title)}</h2>{sub}</div>', unsafe_allow_html=True)


def tags(items: list[str]) -> str:
    return "".join(f'<span class="tag">{escape(t)}</span>' for t in items)


def project_card(key: str, page: str, kicker: str, title: str, blurb: str, tag_list: list[str],
                 stats: list[tuple[str, str, str]], cta: str):
    """A whole-card link to a project page.

    stats: (label, value, note) - note may start with "good:" / "bad:" to colour it.
    The card is a bordered container whose page link is stretched over the whole card (CSS),
    so clicking anywhere navigates without reloading the app.
    """
    tiles = []
    for label, value, note in stats:
        cls = "neutral"
        if note.startswith(("good:", "bad:")):
            cls, note = note.split(":", 1)
        tiles.append(f'<div class="mini"><span class="mini-label">{escape(label)}</span>'
                     f'<span class="mini-value">{escape(value)}</span>'
                     f'<span class="mini-note {cls}">{escape(note.strip())}</span></div>')
    with st.container(border=True, key=f"pcard-{key}"):
        st.markdown(
            f'<div class="pcard-kicker">{escape(kicker)}</div>'
            f'<h3 class="pcard-title">{escape(title)}</h3>'
            f'<div class="pcard-tags">{tags(tag_list)}</div>'
            f'<p class="pcard-blurb">{escape(blurb)}</p>'
            f'<div class="mini-row">{"".join(tiles)}</div>',
            unsafe_allow_html=True)
        st.page_link(page, label=cta, icon=":material/arrow_forward:")
