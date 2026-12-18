import argparse
import json
from datetime import datetime
from pathlib import Path
from app.parser import extract_docx_lines, extract_pdf_lines
from app.pipeline import analyze
from evaluation.metrics import score_job, summarize
from evaluation.schema import JOBS_DIR, load_labels

RESULTS_DIR = Path(__file__).parent / "results"
SUMMARY_KEYS = ("recall", "precision", "verdict_accuracy", "evidence_accuracy",
                "macro_recall", "macro_precision", "macro_verdict_accuracy")

def read_resume(path: Path) -> list[dict]:
    reader = extract_pdf_lines if path.suffix.lower() == ".pdf" else extract_docx_lines
    return reader(str(path))

def print_score(score: dict) -> None:
    print(f"{score['job']} run {score['run']}: paired {score['paired']}/{score['labelled']}, "
          f"extracted {score['extracted']}, verdicts {score['verdict_correct']}/{score['paired']}, "
          f"{score['seconds']}s")
    for error in score["verdict_errors"]:
        print(f"    verdict error: {error['requirement']} expected {error['expected']}, got {error['got']}")
    if score["missed"]:
        print(f"    missed: {', '.join(score['missed'])}")
    if score["extra"]:
        print(f"    extra: {', '.join(score['extra'])}")
    if score.get("filtered_out"):
        print(f"    filtered out: {', '.join(score['filtered_out'])}")
    for error in score.get("evidence_errors", []):
        print(f"    evidence error: {error['requirement']} cited {', '.join(error['cited']) or '-'}; "
              f"acceptable {', '.join(error['acceptable'])}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate cvlint against labelled jobs.")
    parser.add_argument("--resume-dir", required=True, help="Folder containing the resume files named in the labels")
    parser.add_argument("--runs", type=int, default=1, help="How many times to run each job")
    args = parser.parse_args()
    scores, failures = [], []
    for label in load_labels():
        lines = read_resume(Path(args.resume_dir) / label.resume_file)
        job_desc = (JOBS_DIR / label.job_file).read_text(encoding="utf-8")
        for run in range(1, args.runs + 1):
            try:
                result = analyze(lines, job_desc)
            except Exception as error:
                failures.append({"job": label.id, "run": run, "error": str(error)})
                print(f"{label.id} run {run}: FAILED ({error})")
                continue
            score = {**score_job(result, label), "run": run}
            scores.append(score)
            print_score(score)

    summary = summarize(scores) if scores else {}
    print("\nSUMMARY")
    for key in SUMMARY_KEYS:
        print(f"  {key:<24} {summary.get(key)}")
    print(f"  failures                 {len(failures)}")

    RESULTS_DIR.mkdir(exist_ok=True)
    output = RESULTS_DIR / f"eval_{datetime.now():%Y%m%d_%H%M%S}.json"
    output.write_text(json.dumps({"summary": summary, "jobs": scores, "failures": failures}, indent=2),
                      encoding="utf-8")
    print(f"\nSaved {output}")

if __name__ == "__main__":
    main()