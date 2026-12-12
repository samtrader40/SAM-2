"""Strict RSS/Atom parser. XML is untrusted and never triggers link fetching."""
from dataclasses import dataclass
from datetime import datetime
from defusedxml import ElementTree


class FeedParseError(ValueError):
    pass


@dataclass(frozen=True)
class FeedEntry:
    title: str
    url: str | None
    published_text: str | None
    updated_text: str | None
    summary: str | None
    external_id: str | None


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _child_text(node, names: set[str], limit: int = 12000) -> str | None:
    for child in node:
        if _local(child.tag) in names:
            value = " ".join("".join(child.itertext()).split())
            return value[:limit] or None
    return None


def _entry_link(node) -> str | None:
    for child in node:
        if _local(child.tag) != "link":
            continue
        href = child.attrib.get("href")
        rel = child.attrib.get("rel", "alternate")
        value = href if href and rel == "alternate" else (child.text or "").strip()
        if value.startswith(("https://", "http://")) and len(value) <= 4096:
            return value
    return None


def parse_feed(payload: bytes, *, max_entries: int = 500, expected_format: str | None = None) -> list[FeedEntry]:
    if not isinstance(payload, bytes) or not payload or len(payload) > 10485760:
        raise FeedParseError("Feed payload is empty or exceeds parser limit")
    if not 1 <= max_entries <= 5000:
        raise ValueError("max_entries must be between 1 and 5000")
    try:
        root = ElementTree.fromstring(payload)
    except Exception as exc:
        raise FeedParseError("Feed XML is malformed or unsafe") from exc
    root_name = _local(root.tag)
    if expected_format == "rss" and root_name not in {"rss", "rdf"}:
        raise FeedParseError("Response does not match the configured RSS format")
    if expected_format == "atom" and root_name != "feed":
        raise FeedParseError("Response does not match the configured Atom format")
    if expected_format not in {None, "rss", "atom"}:
        raise ValueError("Unsupported feed format")
    nodes = list(root.iter())\n    if len(nodes) > 100000:\n        raise FeedParseError("Feed contains too many XML nodes")\n    entries = [node for node in nodes if _local(node.tag) in {"item", "entry"}]
    result = []
    for node in entries[:max_entries]:
        title = _child_text(node, {"title"}, 1000)
        if not title:
            continue
        result.append(FeedEntry(
            title=title,
            url=_entry_link(node),
            published_text=_child_text(node, {"pubdate", "published", "issued", "created"}, 256),
            updated_text=_child_text(node, {"updated", "modified"}, 256),
            summary=_child_text(node, {"summary", "description", "content", "encoded"}, 12000),
            external_id=_child_text(node, {"guid", "id"}, 2048),
        ))
    return result
