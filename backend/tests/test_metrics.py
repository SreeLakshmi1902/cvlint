from evaluation.metrics import score_job, summarize
from evaluation.schema import JobLabel, LabelledRequirement

LABEL = JobLabel(
    id="t", job_title="x", source="test", job_file="t.txt", resume_file="r.pdf",
    requirements=[
        LabelledRequirement(name="Python", importance="must_have", verdict="partial", evidence=["experience_1"]),
        LabelledRequirement(name="RAG", importance="must_have", verdict="missing"),
        LabelledRequirement(name="Docker", importance="nice_to_have", verdict="met", evidence=["experience_1"]),
    ],
)

RESULT = {
    "requirements": [
        {"name": "Python", "verdict": "met", "verdict_evidence": ["experience_1"]},
        {"name": "RAG", "verdict": "missing", "verdict_evidence": []},
        {"name": "Agile", "verdict": "met", "verdict_evidence": ["skills_6"]},
    ],
    "llm_critique": {"recommendation_notes": []},
    "timings": {"total_seconds": 9.5},
}

def fake_score(paired, labelled):
    return {"labelled": labelled, "extracted": labelled, "paired": paired,
            "verdict_correct": paired, "evidence_checked": 0, "evidence_correct": 0,
            "unsafe_recommendations_removed": 0}

def test_job_score_counts_pairs_errors_misses_and_extras():
    score = score_job(RESULT, LABEL)
    assert score["paired"] == 2
    assert score["missed"] == ["Docker"]
    assert score["extra"] == ["Agile"]
    assert score["verdict_errors"] == [{"requirement": "Python", "expected": "partial", "got": "met"}]
    assert score["evidence_checked"] == 1
    assert score["evidence_correct"] == 1

def test_summary_ratios():
    summary = summarize([score_job(RESULT, LABEL)])
    assert summary["recall"] == 0.667
    assert summary["precision"] == 0.667
    assert summary["verdict_accuracy"] == 0.5
    assert summary["evidence_accuracy"] == 1.0
    assert summary["macro_recall"] == summary["recall"]

def test_micro_and_macro_differ_when_job_sizes_differ():
    summary = summarize([fake_score(8, 8), fake_score(10, 20)])
    assert summary["recall"] == 0.643          # 18 / 28, every requirement counts equally
    assert summary["macro_recall"] == 0.75     # (1.0 + 0.5) / 2, every job counts equally