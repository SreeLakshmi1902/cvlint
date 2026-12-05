import argparse
import json
from app.chunker import create_bullet_chunks
from app.parser import build_sections
from app.pipeline import analyze
from evaluation.run_eval import read_resume
from pathlib import Path
from evaluation.schema import JOBS_DIR, LABELS_DIR

DRAFTS_DIR = LABELS_DIR / "drafts"
LABEL_VERDICTS = ("met", "partial", "missing")

def draft_requirement(requirement: dict) -> dict:
    verdict = requirement["verdict"] if requirement["verdict"] in LABEL_VERDICTS else "missing"
    draft = {
        "name": requirement["name"],
        "aliases": [],
        "importance": requirement["importance"],
        "verdict": verdict,
        "evidence": requirement["verdict_evidence"],
        "note": f"DRAFT (cvlint said {requirement['verdict']}): {requirement['verdict_reason']}",
    }
    if requirement.get("min_years"):
        draft["min_years"] = requirement["min_years"]
    return draft

def main() -> None:
    parser = argparse.ArgumentParser(description="Draft a label from cvlint's output, for correction by hand.")
    parser.add_argument("job_file", help="File name in evaluation/data/jobs, e.g. 02_umbrella_club_agentic_engineer.txt")
    parser.add_argument("--resume-dir", required=True)
    parser.add_argument("--resume-file", default="Resume-Deloitte.pdf")
    args = parser.parse_args()

    label_id = args.job_file.removesuffix(".txt")
    output = DRAFTS_DIR / f"{label_id}.json"
    if output.exists():
        raise SystemExit(f"{output} already exists; delete it first if you want a new draft.")

    lines = read_resume(Path(args.resume_dir) / args.resume_file)
    result = analyze(lines, (JOBS_DIR / args.job_file).read_text(encoding="utf-8"))

    label = {
        "id": label_id,
        "job_title": result["job_title"],
        "source": "TODO: company, site, date (drafted by cvlint, corrected by hand)",
        "job_file": args.job_file,
        "resume_file": args.resume_file,
        "requirements": [draft_requirement(r) for r in result["requirements"]],
    }
    DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(label, indent=2), encoding="utf-8")
    print(f"Saved draft: {output}\n\nResume bullets (for evidence IDs):")
    for chunk in create_bullet_chunks(build_sections(lines)):
        print(f"  {chunk['id']:<14} {chunk['text'][:90]}")

if __name__ == "__main__":
    main()