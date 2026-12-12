"""Deterministic opportunity normalization, validation and identity helpers.

This module is deliberately source-agnostic. It never fetches URLs, activates
sources, writes to PostgreSQL, or publishes notifications. Callers must pass
already captured candidate data and retain the returned evidence references.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from hashlib import sha256
import json
import re
import unicodedata
from typing import Any, Iterable, Mapping
from urllib.parse import urlsplit, urlunsplit


ALLOWED_SUBTYPES = {
    "scholarship", "grant", "fellowship", "research_position", "internship",
    "training", "award", "call_for_papers", "funding_call", "professional_program",
}
LIFECYCLE_STATES = {
    "discovered", "verification_pending", "upcoming", "open", "closing_soon",
    "closed", "withdrawn", "on_hold", "superseded",
}
FUNDING_COMPONENTS = {
    "tuition", "living_stipend", "accommodation", "health_insurance",
    "travel", "research_costs", "dependants_support", "other",
}
MATERIAL_UPDATE_FIELDS = {
    "lifecycle_state", "deadline", "opening_date", "funding", "eligibility",
    "application_url", "host_institution", "location", "duration",
}


@dataclass(frozen=True)
class Evidence:
    source_id: str
    url: str
    role: str = "discovery"
    observed_at: str | None = None
    official: bool = False
    evidence_ref: str | None = None


@dataclass
class Opportunity:
    title: str
    normalized_title: str
    issuer: str | None
    host_institution: str | None
    subtype: str | None
    cycle: str | None
    lifecycle_state: str
    verification_state: str
    opening_date: str | None
    deadline: str | None
    deadline_timezone: str | None
    application_url: str | None
    eligibility: dict[str, Any]
    funding: dict[str, dict[str, Any]]
    location: str | None
    duration: str | None
    language: str | None
    facts: dict[str, Any]
    evidence: list[Evidence] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    canonical_key: str = ""


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    field: str
    message: str
    severity: str = "error"


@dataclass
class ValidationResult:
    valid: bool
    deliverable: bool
    issues: list[ValidationIssue]
    normalized: Opportunity


def _clean(value: Any) -> str | None:
    if value is None:
        return None
    value = unicodedata.normalize("NFKC", str(value))
    value = re.sub(r"\s+", " ", value).strip()
    return value or None


def _iso_date(value: Any, field_name: str, issues: list[ValidationIssue]) -> str | None:
    value = _clean(value)
    if not value:
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        issues.append(ValidationIssue("invalid_date", field_name, "Date must use YYYY-MM-DD."))
        return None


def _canonical_url(value: Any) -> str | None:
    value = _clean(value)
    if not value:
        return None
    try:
        parts = urlsplit(value)
        if parts.scheme.lower() not in {"http", "https"} or not parts.hostname:
            return None
        host = parts.hostname.encode("idna").decode("ascii").lower()
        port = parts.port
        netloc = host if port is None or (parts.scheme.lower(), port) in {("http", 80), ("https", 443)} else f"{host}:{port}"
        path = re.sub(r"/{2,}", "/", parts.path or "/")
        if path != "/":
            path = path.rstrip("/")
        # Query parameters are retained because they may identify a specific call.
        return urlunsplit((parts.scheme.lower(), netloc, path, parts.query, ""))
    except (ValueError, UnicodeError):
        return None


def _normal_title(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).casefold()
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^\w]+", " ", value, flags=re.UNICODE).strip()


def _as_mapping(value: Any) -> dict[str, Any]:
    return dict(value) if isinstance(value, Mapping) else {}


def normalize_opportunity(raw: Mapping[str, Any], evidence: Iterable[Mapping[str, Any] | Evidence] = ()) -> Opportunity:
    """Normalize untrusted extracted fields without guessing missing facts."""
    title = _clean(raw.get("title") or raw.get("original_title")) or ""
    normalized_title = _normal_title(title)
    issuer = _clean(raw.get("issuer") or raw.get("provider"))
    host = _clean(raw.get("host_institution") or raw.get("host"))
    subtype = _clean(raw.get("subtype") or raw.get("opportunity_subtype"))
    if subtype:
        subtype = subtype.casefold().replace(" ", "_")
    lifecycle = (_clean(raw.get("lifecycle_state") or "discovered") or "discovered").casefold()
    if lifecycle not in LIFECYCLE_STATES:
        lifecycle = "discovered"

    dates_issues: list[ValidationIssue] = []
    opening = _iso_date(raw.get("opening_date"), "opening_date", dates_issues)
    deadline = _iso_date(raw.get("deadline") or raw.get("closing_date"), "deadline", dates_issues)

    funding_raw = _as_mapping(raw.get("funding"))
    funding: dict[str, dict[str, Any]] = {}
    for key, value in funding_raw.items():
        key = str(key).casefold().strip()
        if key not in FUNDING_COMPONENTS:
            continue
        if isinstance(value, Mapping):
            component = dict(value)
            status = _clean(component.get("status")) or "unknown"
            if status not in {"provided", "not_provided", "unknown", "conditional"}:
                status = "unknown"
            amount = component.get("amount")
            currency = _clean(component.get("currency"))
            funding[key] = {
                "status": status,
                "amount": amount if isinstance(amount, (int, float)) and not isinstance(amount, bool) else None,
                "currency": currency,
                "details": _clean(component.get("details")),
                "evidence_ref": _clean(component.get("evidence_ref")),
            }
        elif isinstance(value, bool):
            funding[key] = {"status": "provided" if value else "not_provided", "amount": None, "currency": None, "details": None, "evidence_ref": None}
        else:
            funding[key] = {"status": "unknown", "amount": None, "currency": None, "details": _clean(value), "evidence_ref": None}
    for component in FUNDING_COMPONENTS:
        funding.setdefault(component, {"status": "unknown", "amount": None, "currency": None, "details": None, "evidence_ref": None})

    evidence_rows: list[Evidence] = []
    for item in evidence:
        if isinstance(item, Evidence):
            row = item
        else:
            row = Evidence(
                source_id=_clean(item.get("source_id")) or "unknown",
                url=_canonical_url(item.get("url")) or "",
                role=_clean(item.get("role")) or "discovery",
                observed_at=_clean(item.get("observed_at")),
                official=bool(item.get("official", False)),
                evidence_ref=_clean(item.get("evidence_ref")),
            )
        if row.url and row.role in {"discovery", "primary", "supporting", "contradictory", "update"}:
            evidence_rows.append(row)

    canonical_url = _canonical_url(raw.get("canonical_url") or raw.get("official_url") or raw.get("url"))
    application_url = _canonical_url(raw.get("application_url"))
    cycle = _clean(raw.get("cycle") or raw.get("academic_year") or raw.get("cohort"))
    identity_material = {
        "url": canonical_url,
        "issuer": (issuer or "").casefold(),
        "title": normalized_title,
        "cycle": (cycle or "").casefold(),
    }
    # Prefer stable canonical URL; otherwise require issuer + title + cycle.
    if canonical_url:
        identity_material = {"url": canonical_url, "cycle": (cycle or "").casefold()}
    canonical_key = sha256(json.dumps(identity_material, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

    warnings = [issue.message for issue in dates_issues]
    if not issuer:
        warnings.append("Issuing organization is unknown.")
    if not evidence_rows:
        warnings.append("No usable source evidence was supplied.")
    if not any(row.official and row.role == "primary" for row in evidence_rows):
        warnings.append("No official primary-source evidence is present.")
    if any(v["status"] == "unknown" for v in funding.values()):
        warnings.append("One or more funding components are unknown; do not infer full funding.")

    return Opportunity(
        title=title,
        normalized_title=normalized_title,
        issuer=issuer,
        host_institution=host,
        subtype=subtype,
        cycle=cycle,
        lifecycle_state=lifecycle,
        verification_state="unverified",
        opening_date=opening,
        deadline=deadline,
        deadline_timezone=_clean(raw.get("deadline_timezone")),
        application_url=application_url,
        eligibility=_as_mapping(raw.get("eligibility")),
        funding=funding,
        location=_clean(raw.get("location")),
        duration=_clean(raw.get("duration")),
        language=_clean(raw.get("language")),
        facts=_as_mapping(raw.get("facts")),
        evidence=evidence_rows,
        warnings=warnings,
        canonical_key=canonical_key,
    )


def validate_opportunity(opportunity: Opportunity, *, today: date | None = None) -> ValidationResult:
    """Apply deterministic quality gates; never upgrades evidence by inference."""
    today = today or datetime.now(timezone.utc).date()
    issues: list[ValidationIssue] = []
    if not opportunity.title:
        issues.append(ValidationIssue("missing_title", "title", "Opportunity title is required."))
    if not opportunity.normalized_title:
        issues.append(ValidationIssue("missing_normalized_title", "normalized_title", "Normalized title is required."))
    if opportunity.subtype not in ALLOWED_SUBTYPES:
        issues.append(ValidationIssue("invalid_subtype", "subtype", "Subtype must match the approved opportunity taxonomy."))
    if not opportunity.issuer:
        issues.append(ValidationIssue("missing_issuer", "issuer", "Issuing organization is not yet identified; human verification is required.", "warning"))
    if not opportunity.evidence:
        issues.append(ValidationIssue("missing_evidence", "evidence", "At least one source evidence record is required."))
    if opportunity.deadline and opportunity.opening_date and opportunity.deadline < opportunity.opening_date:
        issues.append(ValidationIssue("date_order", "deadline", "Deadline cannot precede the opening date."))
    if opportunity.application_url is None:
        issues.append(ValidationIssue("missing_application_url", "application_url", "A valid official application URL is required for delivery.", "warning"))
    primary = [e for e in opportunity.evidence if e.role == "primary" and e.official]
    if not primary:
        issues.append(ValidationIssue("no_official_primary", "evidence", "Official primary-source evidence is required for verified delivery.", "warning"))
    contradictory = [e for e in opportunity.evidence if e.role == "contradictory"]
    if contradictory:
        issues.append(ValidationIssue("conflicting_evidence", "evidence", "Contradictory evidence requires human review.", "warning"))
    if not opportunity.eligibility:
        issues.append(ValidationIssue("eligibility_unknown", "eligibility", "Eligibility is not documented.", "warning"))
    if opportunity.deadline is None:
        issues.append(ValidationIssue("deadline_unknown", "deadline", "Deadline is unknown; do not present as an open actionable call.", "warning"))
    if opportunity.deadline and date.fromisoformat(opportunity.deadline) < today:
        opportunity.lifecycle_state = "closed"
    if opportunity.lifecycle_state == "open" and opportunity.deadline is None:
        issues.append(ValidationIssue("open_without_deadline", "lifecycle_state", "An open opportunity must have a verified deadline or explicit no-deadline policy.", "warning"))
    if any(v["status"] == "unknown" for v in opportunity.funding.values()):
        issues.append(ValidationIssue("funding_incomplete", "funding", "Funding coverage is incomplete; unknown components must remain visible.", "warning"))

    errors = [i for i in issues if i.severity == "error"]
    warnings = [i for i in issues if i.severity == "warning"]
    deliverable = not errors and not warnings and bool(primary) and not contradictory
    opportunity.verification_state = "human_review_required" if contradictory else ("verification_pending" if not deliverable else "eligible_for_verified_review")
    return ValidationResult(valid=not errors, deliverable=deliverable, issues=issues, normalized=opportunity)


def duplicate_groups(opportunities: Iterable[Opportunity]) -> dict[str, list[Opportunity]]:
    """Group same-cycle opportunities by canonical identity; never merge records."""
    groups: dict[str, list[Opportunity]] = {}
    for opportunity in opportunities:
        groups.setdefault(opportunity.canonical_key, []).append(opportunity)
    return {key: rows for key, rows in groups.items() if len(rows) > 1}


def material_changes(previous: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, tuple[Any, Any]]:
    """Return only changed fields that justify a user-facing update."""
    changes: dict[str, tuple[Any, Any]] = {}
    for key in MATERIAL_UPDATE_FIELDS:
        old = previous.get(key)
        new = current.get(key)
        if old != new:
            changes[key] = (old, new)
    return changes


def funding_summary(opportunity: Opportunity) -> dict[str, Any]:
    """Summarize known/unknown funding without ever inferring 'fully funded'."""
    counts = {status: 0 for status in ("provided", "not_provided", "unknown", "conditional")}
    for value in opportunity.funding.values():
        counts[value["status"]] += 1
    fully_documented = counts["unknown"] == 0 and counts["conditional"] == 0
    return {
        "components": opportunity.funding,
        "counts": counts,
        "coverage_assessment": "documented_components_only" if fully_documented else "incomplete_or_conditional",
        "label": "fully_funded" if fully_documented and counts["provided"] == len(FUNDING_COMPONENTS) else "not_established",
    }
