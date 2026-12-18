from evaluation.matching import pair_requirements
from evaluation.schema import JobLabel

SUPPORTED = ("met", "partial")

def ratio(part: int, whole: int) -> float | None:
    return round(part / whole, 3) if whole else None

def macro(job_scores: list[dict], part: str, whole: str) -> float | None:
    values = [ratio(s[part], s[whole]) for s in job_scores]
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 3) if values else None

def score_job(result: dict, label: JobLabel) -> dict:
    extracted = result["requirements"]
    matched = pair_requirements(extracted, label.requirements)
    pairs = matched["pairs"]

    verdict_errors = [
        {"requirement": lr.name, "expected": lr.verdict, "got": er["verdict"]}
        for lr, er in pairs if er["verdict"] != lr.verdict
    ]
    evidence_checks = [(lr, er) for lr, er in pairs
                       if lr.verdict in SUPPORTED and er["verdict"] in SUPPORTED]
    evidence_errors = [
        {"requirement": lr.name, "acceptable": lr.evidence, "cited": er["verdict_evidence"]}
        for lr, er in evidence_checks if not set(er["verdict_evidence"]) & set(lr.evidence)
    ]
    evidence_correct = len(evidence_checks) - len(evidence_errors)

    return {
        "job": label.id,
        "labelled": len(label.requirements),
        "extracted": len(extracted),
        "paired": len(pairs),
        "verdict_correct": len(pairs) - len(verdict_errors),
        "evidence_checked": len(evidence_checks),
        "evidence_correct": evidence_correct,
        "missed": [r.name for r in matched["missed"]],
        "extra": [r["name"] for r in matched["extra"]],
        "verdict_errors": verdict_errors,
        "unsafe_recommendations_removed": len(result["llm_critique"].get("recommendation_notes", [])),
        "seconds": result["timings"]["total_seconds"],
        "filtered_out": result.get("filtered_out", []),
        "evidence_errors": evidence_errors,
    }

def summarize(job_scores: list[dict]) -> dict:
    total = {key: sum(s[key] for s in job_scores)
             for key in ("labelled", "extracted", "paired", "verdict_correct",
                         "evidence_checked", "evidence_correct", "unsafe_recommendations_removed")}
    return {
        **total,
        "recall": ratio(total["paired"], total["labelled"]),
        "precision": ratio(total["paired"], total["extracted"]),
        "verdict_accuracy": ratio(total["verdict_correct"], total["paired"]),
        "evidence_accuracy": ratio(total["evidence_correct"], total["evidence_checked"]),
        "macro_recall": macro(job_scores, "paired", "labelled"),
        "macro_precision": macro(job_scores, "paired", "extracted"),
        "macro_verdict_accuracy": macro(job_scores, "verdict_correct", "paired"),
    }