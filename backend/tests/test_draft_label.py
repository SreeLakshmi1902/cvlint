from evaluation.draft_label import draft_requirement

def test_unsupported_verdicts_become_missing_but_are_recorded():
    draft = draft_requirement({"name": "AWS", "importance": "must_have", "verdict": "unverified",
                               "verdict_evidence": [], "verdict_reason": "No valid evidence."})
    assert draft["verdict"] == "missing"
    assert draft["note"].startswith("DRAFT (cvlint said unverified)")
    assert "min_years" not in draft