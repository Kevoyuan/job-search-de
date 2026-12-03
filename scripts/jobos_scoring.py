"""JobOS v0.3 multi-dimensional evidence scoring. Deterministic; no model calls.

Scores describe documented CV/JD evidence, never hiring probability. UNTRUSTED JD
text is scored only through an explicit requirement review; prompt instructions
inside a JD are data, never scoring rules.
"""
from __future__ import annotations

import hashlib
import math
import re

CATEGORIES = (
    "Hard Skills", "Experience", "Technical Depth", "Domain Alignment",
    "Education", "Soft Skills / Stakeholder Fit",
)
CATEGORY_WEIGHTS = {
    "Hard Skills": 0.30,
    "Experience": 0.25,
    "Technical Depth": 0.20,
    "Domain Alignment": 0.10,
    "Education": 0.05,
    "Soft Skills / Stakeholder Fit": 0.10,
}
TECHNICAL_WEIGHTS = {
    "Hard Skills": 0.5, "Technical Depth": 0.3, "Domain Alignment": 0.2,
}
READINESS_WEIGHTS = {
    "Experience": 0.45, "Technical Depth": 0.25, "Education": 0.15,
    "Soft Skills / Stakeholder Fit": 0.15,
}
IMPORTANCE_FACTORS = {"required": 3, "preferred": 2, "nice_to_have": 1, "unknown": 1}
STATUS_VALUES = {"MATCH": 1, "PARTIAL": 0.5, "GAP": 0, "UNKNOWN": 0}
SCORED_STATUSES = ("MATCH", "PARTIAL", "GAP")

# Legacy six-dimension keys and requirement type names map into JobOS categories.
CATEGORY_ALIASES = {
    "hardSkills": "Hard Skills", "hard_skill": "Hard Skills", "hard skills": "Hard Skills",
    "technicalDepth": "Technical Depth", "technical_depth": "Technical Depth",
    "technical": "Technical Depth", "tech": "Technical Depth",
    "experience": "Experience", "domain": "Domain Alignment", "domain_alignment": "Domain Alignment",
    "education": "Education", "communication": "Soft Skills / Stakeholder Fit",
    "softSkill": "Soft Skills / Stakeholder Fit", "soft_skill": "Soft Skills / Stakeholder Fit",
    "softSkills": "Soft Skills / Stakeholder Fit", "soft skills": "Soft Skills / Stakeholder Fit",
    "stakeholder": "Soft Skills / Stakeholder Fit",
}
TYPE_BY_KIND = {
    "experience": "experience", "language": "soft_skill",
    "drivingLicence": "hard_skill", "education": "education", "domain": "domain",
}
IMPORTANCE_BY_LEVEL = {
    "required": "required", "preferred": "preferred",
    "nice_to_have": "nice_to_have", "mentioned": "nice_to_have", "review": "unknown",
}


def category_name(value):
    if not isinstance(value, str):
        return None
    return CATEGORY_ALIASES.get(value.strip(), value.strip() if value.strip() in CATEGORIES else None)


def normalize_coverage_status(value):
    text = str(value or "").strip().upper()
    return text if text in STATUS_VALUES else "UNKNOWN"


def normalize_hard_status(value):
    text = str(value or "").strip().upper()
    if text in ("PASS", "MATCH"):
        return "PASS"
    if text in ("FAIL", "GAP"):
        return "FAIL"
    if text in ("FLAG",):
        return "FLAG"
    return "UNKNOWN"


def normalized_weight(value, default):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(number) or number < 0:
        return default
    return number


def weighted_score(scores, weights):
    """Renormalize over assessable categories; None means not assessable."""
    pairs = [(scores[name], normalized_weight(weights.get(name), 0))
             for name in weights if scores.get(name) is not None]
    pairs = [(value, weight) for value, weight in pairs if weight > 0]
    if not pairs:
        return None
    denominator = sum(weight for _, weight in pairs)
    return round(sum(value * weight for value, weight in pairs) / denominator)


def _category_rows(review):
    """Return per-requirement rows in a common shape, or None for an absent review."""
    coverage = review.get("requirementCoverage")
    if isinstance(coverage, list) and coverage:
        rows = []
        for index, item in enumerate(coverage, 1):
            if not isinstance(item, dict):
                continue
            status = normalize_coverage_status(item.get("status"))
            importance = str(item.get("importance") or "unknown").strip().lower()
            if importance not in IMPORTANCE_FACTORS:
                importance = "unknown"
            rows.append({
                "id": item.get("id") or "r%s" % index,
                "requirement": str(item.get("requirement") or ""),
                "category": category_name(item.get("category")),
                "importance": importance,
                "status": status,
                "candidateEvidence": item.get("candidateEvidence") or [],
                "reasoning": str(item.get("reasoning") or ""),
            })
        return rows
    dimensions = review.get("dimensions")
    if isinstance(dimensions, dict) and dimensions:
        rows = []
        for key, item in dimensions.items():
            category = category_name(key)
            if not category or not isinstance(item, dict):
                continue
            rows.append({
                "id": key,
                "requirement": str(item.get("jobEvidence") or key),
                "category": category,
                "importance": "required",
                "status": normalize_coverage_status(item.get("status")),
                "candidateEvidence": item.get("candidateEvidence") or [],
                "reasoning": str(item.get("reason") or item.get("reasoning") or ""),
            })
        return rows
    return None


def category_scores(review, weights=None):
    """Compute each category from requirement coverage using JobOS valuation."""
    rows = _category_rows(review)
    if rows is None:
        return None, None
    weights = weights or {}
    grouped = {name: [] for name in CATEGORIES}
    counts = {status: 0 for status in STATUS_VALUES}
    uncategorized = 0
    for row in rows:
        counts[row["status"]] += 1
        if not row["category"]:
            uncategorized += 1
            continue
        grouped[row["category"]].append(row)
    scores = {}
    details = {}
    for name in CATEGORIES:
        items = grouped[name]
        assessable = [row for row in items if row["status"] in SCORED_STATUSES]
        detail = {
            "weight": normalized_weight(weights.get(name), CATEGORY_WEIGHTS[name]),
            "statusCounts": {status: sum(1 for row in items if row["status"] == status)
                             for status in STATUS_VALUES},
            "reasoning": "",
        }
        if not assessable:
            detail["reasoning"] = "N/A - no assessable requirements in this category"
            scores[name] = None
        else:
            total = sum(IMPORTANCE_FACTORS[row["importance"]] for row in assessable)
            earned = sum(IMPORTANCE_FACTORS[row["importance"]] * STATUS_VALUES[row["status"]]
                         for row in assessable)
            scores[name] = round(100 * earned / total) if total else None
            detail["reasoning"] = (
                "%s assessed requirement(s): %s/%s importance-weighted coverage"
                % (len(assessable), earned, total)
            )
        details[name] = detail
    counts["UNCATEGORIZED"] = uncategorized
    return scores, {"counts": counts, "categoryDetails": details}


def recruiter_verdict(score):
    if score is None:
        return None
    if score >= 90:
        return "STRONG_SHORTLIST"
    if score >= 80:
        return "SHORTLIST"
    if score >= 70:
        return "MAYBE"
    if score >= 60:
        return "STRETCH"
    return "REJECT"


def hard_constraints(review):
    checks = review.get("hardConstraints")
    if not isinstance(checks, list):
        return []
    result = []
    for item in checks:
        if not isinstance(item, dict):
            continue
        requirement = str(item.get("requirement") or item.get("kind") or "")
        evidence = item.get("candidateEvidence")
        if evidence is None:
            evidence = item.get("evidence")
        result.append({
            "requirement": requirement,
            "candidateEvidence": evidence,
            "status": normalize_hard_status(item.get("status")),
            "reason": str(item.get("reason") or ""),
        })
    return result


def preferences_snapshot(text):
    """Parse only explicitly written preferences; missing fields stay absent."""
    snapshot = {"locations": [], "workModels": [], "salary": None, "nonNegotiable": []}
    lines = re.split(r"[\n;；]", text or "")
    for line in lines:
        if ":" not in line and "：" not in line:
            continue
        key, value = re.split(r":|：", line, 1)
        key = key.strip().lstrip("-*# ").lower()
        value = value.strip()
        if not value or value.lower() in ("none", "n/a", "无", "未指定", "-"):
            continue
        items = [x.strip() for x in re.split(r"[,，/|]", value) if x.strip()]
        if "priority location" in key or "优先" in key and "地点" in key:
            snapshot["locations"] = items
        elif "work mode" in key or "工作模式" in key or "远程" in key and "范围" in key:
            snapshot["workModels"] = [x.lower() for x in items]
        elif "compensation" in key or "薪资" in key:
            salary = re.search(r"(\d[\d.,]*)", value)
            if salary:
                snapshot["salary"] = float(salary.group(1).replace(",", ""))
        elif "hard exclusion" in key or "硬性排除" in key:
            snapshot["nonNegotiable"] = items
    snapshot["version"] = hashlib.sha1((text or "").encode("utf-8")).hexdigest()[:10]
    return snapshot


def application_priority(snapshot, job, checks):
    """Rule-based advice derived from preferences; never alters technical scores."""
    reasons = []
    if any(check["status"] == "FAIL" for check in checks):
        failed = [check["requirement"] for check in checks if check["status"] == "FAIL"]
        return {"level": "DO_NOT_APPLY", "reasons": ["Hard constraint FAIL: " + "; ".join(failed)],
                "preferenceVersion": snapshot.get("version")}
    if not any(snapshot.get(key) for key in ("locations", "workModels", "salary", "nonNegotiable")):
        return {"level": "UNKNOWN", "reasons": ["No documented preference snapshot"],
                "preferenceVersion": snapshot.get("version")}

    positive, negative, unknown = 0, 0, 0
    job_location = str(job.get("location") or "").lower()
    work_model = str(job.get("workModel") or "").lower()
    for term in snapshot.get("nonNegotiable", []):
        if term.lower() in job_location or term.lower() in work_model:
            return {"level": "DO_NOT_APPLY",
                    "reasons": ["Non-negotiable preference conflicts with the posting: " + term],
                    "preferenceVersion": snapshot.get("version")}
    locations = snapshot.get("locations", [])
    if locations:
        if any(loc.lower() in job_location for loc in locations):
            positive += 1
            reasons.append("Location matches a preferred location")
        elif "remote" in job_location or "remote" in work_model:
            positive += 1
            reasons.append("Remote posting can satisfy the location preference")
        else:
            negative += 1
            reasons.append("Location is outside documented preferences")
    models = snapshot.get("workModels", [])
    if models:
        if any(model in work_model for model in models):
            positive += 1
            reasons.append("Work model matches documented preferences")
        elif work_model:
            negative += 1
            reasons.append("Work model differs from documented preferences")
        else:
            unknown += 1
    salary = snapshot.get("salary")
    if salary is not None:
        posting = str(job.get("salary") or "")
        numbers = [float(x.replace(",", "")) for x in re.findall(r"\d[\d.,]*", posting)]
        if numbers and max(numbers) >= salary:
            positive += 1
            reasons.append("Posted compensation meets the documented floor")
        elif numbers:
            negative += 1
            reasons.append("Posted compensation is below the documented floor")
        else:
            unknown += 1
    if negative and positive:
        level = "MEDIUM"
    elif negative:
        level = "LOW"
    elif positive and not unknown:
        level = "HIGH"
    elif positive:
        level = "MEDIUM"
    else:
        level = "UNKNOWN"
    return {"level": level, "reasons": reasons or ["Insufficient preference detail"],
            "preferenceVersion": snapshot.get("version")}


def coverage_confidence(counts, match_score, require_evidence=True):
    if match_score is None:
        return "low"
    known = sum(counts.get(status, 0) for status in SCORED_STATUSES)
    total = known + counts.get("UNKNOWN", 0)
    if not total:
        return "low"
    ratio = counts.get("UNKNOWN", 0) / total
    if require_evidence and counts.get("UNKNOWN", 0) == 0:
        return "high"
    if ratio <= 0.25:
        return "medium"
    return "low"


def assess(job, review, weights=None):
    """Return the full JobOS assessment. A partial review yields null scores, not guesses."""
    scores, meta = category_scores(review, weights)
    if scores is None:
        return None
    meta = meta or {"counts": {status: 0 for status in STATUS_VALUES}, "categoryDetails": {}}
    counts = meta["counts"]
    details = meta["categoryDetails"]
    weights = weights or {}
    match_score = weighted_score(scores, CATEGORY_WEIGHTS)
    technical = weighted_score(scores, TECHNICAL_WEIGHTS)
    readiness = weighted_score(scores, READINESS_WEIGHTS)
    checks = hard_constraints(review)
    snapshot = review.get("preferenceSnapshot")
    has_snapshot = isinstance(snapshot, dict) and any(
        snapshot.get(key) for key in ("locations", "workModels", "salary", "nonNegotiable")
    )
    if not has_snapshot:
        snapshot = preferences_snapshot(review.get("preferencesText", ""))
    confidence = coverage_confidence(counts, match_score)
    has_evidence = all(
        bool(row.get("candidateEvidence"))
        for row in (_category_rows(review) or [])
        if row["status"] in ("MATCH", "PARTIAL")
    )
    if not has_evidence:
        confidence = "low"
    verdict = recruiter_verdict(match_score)
    failed = [check["requirement"] for check in checks if check["status"] == "FAIL"]
    verdict_reason = "Evidence-based weighted score across assessable categories."
    if failed:
        verdict_reason += " Hard constraint FAIL: " + "; ".join(failed) + "."
    if counts.get("UNKNOWN", 0):
        verdict_reason += " %s requirement(s) remain UNKNOWN and were excluded from scoring." % counts["UNKNOWN"]
    return {
        "schemaVersion": "jobos-v0.3",
        "scoreBasis": "Documented CV/JD evidence; never hiring probability",
        "matchScore": match_score,
        "recruiterVerdict": verdict,
        "verdictReason": verdict_reason,
        "coverageConfidence": confidence,
        "hardConstraints": checks,
        "categoryMatches": [
            {"category": name, "score": scores[name],
             "weight": details.get(name, {}).get("weight", CATEGORY_WEIGHTS[name]),
             "statusCounts": details.get(name, {}).get("statusCounts", {}),
             "reasoning": details.get(name, {}).get("reasoning", "")}
            for name in CATEGORIES
        ],
        "technicalFit": {
            "score": technical, "confidence": confidence,
            "basis": "Hard Skills 0.5 / Technical Depth 0.3 / Domain Alignment 0.2",
        },
        "hiringReadiness": {
            "score": readiness, "confidence": confidence,
            "basis": "Experience 0.45 / Technical Depth 0.25 / Education 0.15 / Stakeholder Fit 0.15",
        },
        "applicationPriority": application_priority(snapshot, job, checks),
        "coverageCounts": counts,
    }


def review_skeleton(job, requirements=None):
    """Build a blank requirement-by-requirement review from an ingested JD."""
    rows = []
    for index, item in enumerate(requirements or [], 1):
        rows.append({
            "id": "r%s" % index,
            "requirement": item.get("text", ""),
            "type": TYPE_BY_KIND.get(item.get("kind"), "other"),
            "importance": IMPORTANCE_BY_LEVEL.get(item.get("level"), "unknown"),
            "category": "Experience" if item.get("kind") == "experience" else
                        "Education" if item.get("kind") == "education" else
                        "Domain Alignment" if item.get("kind") == "domain" else
                        "Soft Skills / Stakeholder Fit" if item.get("kind") == "language" else
                        "Hard Skills",
            "status": "UNKNOWN",
            "candidateEvidence": [],
            "evidenceText": item.get("text", ""),
            "reasoning": "",
        })
    return {
        "schemaVersion": "jobos-v0.3",
        "requirementCoverage": rows,
        "hardConstraints": [
            {"kind": kind, "status": "UNKNOWN", "candidateEvidence": None, "reason": ""}
            for kind in ("experience", "language", "drivingLicence")
        ],
        "dimensions": {
            key: {"status": "UNKNOWN", "jobEvidence": "", "candidateEvidence": "", "reason": ""}
            for key in ("hardSkills", "experience", "technicalDepth", "domain", "education", "communication")
        },
        "preferenceSnapshot": {"locations": [], "workModels": [], "salary": None, "nonNegotiable": []},
    }
