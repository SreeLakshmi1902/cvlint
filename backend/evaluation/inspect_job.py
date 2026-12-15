import argparse
from pathlib import Path
from app.pipeline import analyze
from evaluation.run_eval import read_resume
from evaluation.schema import JOBS_DIR

def main() -> None:
    parser = argparse.ArgumentParser(description="Show cvlint's requirements and verdicts for one job.")
    parser.add_argument("job_file")
    parser.add_argument("--resume-dir", required=True)
    parser.add_argument("--resume-file", default="Resume-Deloitte.pdf")
    args = parser.parse_args()
    lines = read_resume(Path(args.resume_dir) / args.resume_file)
    result = analyze(lines, (JOBS_DIR / args.job_file).read_text(encoding="utf-8"))

    for r in result["requirements"]:
        alternatives = f" (or {', '.join(r['alternatives'])})" if r.get("alternatives") else ""
        print(f"{r['name']}{alternatives} [{r['importance']}]")
        print(f"    quote ({'verified' if r['quote_verified'] else 'NOT verified'}): {r['source_quote']}")
        print(f"    keyword: {r['status']}   verdict: {r['verdict']}   evidence: {', '.join(r['verdict_evidence']) or '-'}")
        print(f"    candidates: {', '.join(r['candidate_ids'])}")
        print(f"    reason: {r['verdict_reason']}")
        for note in r.get("guardrail_notes", []):
            print(f"    guardrail: {note}")
    print(f"\nFiltered out: {', '.join(result['filtered_out']) or '-'}")

if __name__ == "__main__":
    main()