"""Conservative, deterministic opportunity extraction from captured feed entries.

This module only recognizes strong title-level signals. It never fetches links,
infers issuer/eligibility/funding, or upgrades discovery evidence to official.
"""
from __future__ import annotations

import re
from typing import Any, Iterable, Mapping


_RULES = (
    ("call_for_papers", re.compile(r"\b(call\s+for\s+papers?|cfp|special\s+issue)\b", re.I)),
    ("scholarship", re.compile(r"\b(scholarships?|studentship|tuition\s+award)\b", re.I)),
    ("fellowship", re.compile(r"\b(fellowships?)\b", re.I)),
    ("research_position", re.compile(r"\b(research\s+(position|assistantship|assistant\s+position)|doctoral\s+position|phd\s+position|postdoctoral\s+(position|fellow))\b", re.I)),
    ("internship", re.compile(r"\b(internships?|research\s+internships?)\b", re.I)),
    ("training", re.compile(r"\b(training\s+(program|programme|course)|summer\s+school|short\s+course|workshop\s+training)\b", re.I)),
    ("award", re.compile(r"\b(awards?|prizes?)\b", re.I)),
    ("grant", re.compile(r"\b(grants?)\b", re.I)),
    ("funding_call", re.compile(r"\b(funding\s+(call|opportunity)|call\s+for\s+(proposals|applications)|research\s+funding)\b", re.I)),
    ("professional_program", re.compile(r"\b(professional\s+(development|program|programme)|leadership\s+program|exchange\s+program)\b", re.I)),
)

_DATE = re.compile(r"\b(20\d{2}-[01]\d-[0-3]\d)\b")


def classify_opportunity_title(title: str) -> str | None:
    """Return one approved subtype only for a strong explicit title signal."""
    normalized = " ".join(str(title or "").split())
    if not normalized:
        return None
    for subtype, pattern in _RULES:
        if pattern.search(normalized):
            return subtype
    return None


def extract_opportunity_candidate(entry: Any) -> dict[str, Any] | None:
    """Extract conservative candidate facts from one parsed RSS/Atom entry."""
    if isinstance(entry, Mapping):
        title = entry.get("title")
        url = entry.get("url") or entry.get("link")
        summary = entry.get("summary") or entry.get("description")
        published = entry.get("published_text") or entry.get("published")
    else:
        title = getattr(entry, "title", None)
        url = getattr(entry, "url", None)
        summary = getattr(entry, "summary", None)
        published = getattr(entry, "published_text", None)

    title = " ".join(str(title or "").split())
    subtype = classify_opportunity_title(title)
    if subtype is None:
        return None

    candidate: dict[str, Any] = {
        "title": title,
        "subtype": subtype,
        "lifecycle_state": "discovered",
        "language": None,
        "eligibility": {},
        "funding": {},
        "facts": {
            "discovery.summary": str(summary)[:12000] if summary else None,
            "discovery.published_text": str(published)[:256] if published else None,
            "discovery.extraction_rule": "strong_title_keyword_v1",
        },
    }
    if isinstance(url, str) and url.startswith(("https://", "http://")):
        candidate["canonical_url"] = url
    if summary:
        dates = _DATE.findall(str(summary))
        if dates:
            candidate["facts"]["discovery.date_mentions"] = sorted(set(dates))
    return candidate


def extract_opportunity_candidates(entries: Iterable[Any], *, limit: int = 100) -> list[dict[str, Any]]:
    """Return at most limit distinct candidate entries in feed order."""
    if not 1 <= limit <= 500:
        raise ValueError("limit must be between 1 and 500")
    result = []
    seen = set()
    for entry in entries:
        candidate = extract_opportunity_candidate(entry)
        if candidate is None:
            continue
        identity = (candidate["title"].casefold(), candidate.get("canonical_url", ""))
        if identity in seen:
            continue
        seen.add(identity)
        result.append(candidate)
        if len(result) >= limit:
            break
    return result
