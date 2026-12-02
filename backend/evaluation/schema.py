from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field

DATA_DIR = Path(__file__).parent / "data"
LABELS_DIR = DATA_DIR / "labels"
JOBS_DIR = DATA_DIR / "jobs"

class LabelledRequirement(BaseModel):
    name: str
    aliases: list[str] = Field(default_factory=list)
    importance: Literal["must_have", "nice_to_have"]
    min_years: float | None = None
    verdict: Literal["met", "partial", "missing"]
    evidence: list[str] = Field(default_factory=list)
    note: str = ""

class JobLabel(BaseModel):
    id: str
    job_title: str
    source: str
    job_file: str
    resume_file: str
    requirements: list[LabelledRequirement]

def load_labels() -> list[JobLabel]:
    return [JobLabel.model_validate_json(path.read_text(encoding="utf-8"))
            for path in sorted(LABELS_DIR.glob("*.json"))]