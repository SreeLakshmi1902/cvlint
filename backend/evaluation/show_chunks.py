import sys
from pathlib import Path
from evaluation.run_eval import read_resume
from app.pipeline import build_sections, create_bullet_chunks

lines = read_resume(Path(sys.argv[1]))
sections = build_sections(lines)
chunks = create_bullet_chunks(sections)

for chunk in chunks:
    print(chunk["id"], "|", chunk["context"][:45], "|", chunk["text"][:45])