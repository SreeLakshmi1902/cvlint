from app.chunker import create_bullet_chunks
from app.critique_agent import generate_critique
from app.evidence import collect_evidence, retrieve_evidence
from app.guardrails import apply_verdict_guardrails
from app.parser import build_sections, extract_skill_list
from app.requirement_extractor import extract_requirements, verify_quotes, merge_or_alternatives, drop_non_requirement_sections, merge_adjacent_alternatives
from app.scoring import verdict_score
from app.skill_matcher import match_requirements
from app.verdict_agent import generate_verdicts
from timing import StepTimer

class NoResumeContentError(Exception):
    """The resume produced no readable content (for example, a scanned PDF)."""

def analyze(lines: list[dict], job_desc: str, timer: StepTimer | None = None) -> dict:
    timer = timer or StepTimer()

    with timer.step("build_sections"):
        sections = build_sections(lines)
    with timer.step("create_bullet_chunks"):
        chunks = create_bullet_chunks(sections)
    if not chunks:
        raise NoResumeContentError("No resume content could be found in this file.")

    with timer.step("extract_skill_list"):
        resume_skills = extract_skill_list(sections)
    resume_text = " ".join(chunk["search_text"] for chunk in chunks)
    with timer.step("extract_requirements"):
        job = extract_requirements(job_desc)
    with timer.step("verify_quotes"):
        requirements = merge_or_alternatives(verify_quotes(job, job_desc))
        requirements = merge_adjacent_alternatives(requirements, job_desc)
        requirements, filtered_out = drop_non_requirement_sections(requirements, job_desc)
    with timer.step("match_requirements"):
        match_result = match_requirements(requirements, resume_skills, resume_text)
    with timer.step("retrieve_evidence"):
        requirements = retrieve_evidence(match_result["requirements"], chunks, skip_sections=("summary",))
        evidence = collect_evidence(requirements, chunks)
    with timer.step("generate_verdicts"):
        requirements = generate_verdicts(requirements, evidence)
        requirements = apply_verdict_guardrails(requirements, {chunk["id"] for chunk in evidence})
    with timer.step("score"):
        score = verdict_score(requirements)
    with timer.step("generate_critique"):
        critique = generate_critique(job.job_title, requirements, score)

    return {
        "job_title": job.job_title,
        "score": score["score"],
        "verdict_counts": score["counts"],
        "technical_coverage": match_result["technical_coverage"],
        "matched_skills": match_result["matched"],
        "missing_skills": match_result["missing"],
        "needs_review": match_result["needs_review"],
        "requirements": requirements,
        "evidence": [{key: chunk[key] for key in ("id", "section", "context", "text")} for chunk in evidence],
        "filtered_out": [r["name"] for r in filtered_out],
        "llm_critique": critique,
        "timings": timer.summary(),
    }