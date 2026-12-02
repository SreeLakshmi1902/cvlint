import pytest

from app.pipeline import NoResumeContentError, analyze

def test_empty_resume_raises_before_calling_any_llm():
    with pytest.raises(NoResumeContentError):
        analyze([], "Any job description")