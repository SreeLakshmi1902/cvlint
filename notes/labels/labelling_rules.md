# Labelling rules

Rules for writing evaluation labels (answer keys). Apply to all postings.

## What to label

- Label only requirements sections ("What you'll need", "What you bring", "Essential", "Highly regarded", "Your toolkit", etc.), not duties or responsibilities.
- Culture/values sections (e.g. "How you work") are not labelled.
- Requirements that cannot be judged from a resume (willingness to travel, availability, attitude to relocation) are not labelled; mention them in the label's note.
- Eligibility conditions (right to work, citizenship) are labelled only if they appear in a requirements section; otherwise mention them in the note.

## Rows

- One row per requirement bullet.
- A bullet that clearly combines two different skills (e.g. Python + maths) becomes two rows, with a note.
- "X or Y" lists are one row, with the alternatives as aliases.

## Verdicts

- Study does not count as years of experience.
- "Professional" or "commercial" experience counts only work roles.

## Evidence

- List every resume chunk that genuinely supports the verdict.
- The summary is never evidence (it is excluded from candidates since 19 Dec).
- Changes made after seeing model output are recorded in that job's notes, with the reason.

## Held-out set

- The 10 held-out postings are labelled from scratch, without draft_label.
- cvlint is not run on them until the final evaluation.

In a list bullet, each named language or tool (Python, SQL, PHP) is its own row; general
practices or concepts (testing, APIs, integration, CI/CD) stay together in one row.

## Verdict consistency (from held-out labelling)

- Weak or indirect evidence -> partial, not missing.
- "Or" rows are met if any one option is shown; "and" lists are judged as a whole.
- "Such as" lists are examples, not requirements.
- Problem-solving / analytical skills: indirect evidence -> partial.
- Communication shown through documentation, videos, stakeholder work -> met.
- Self-directed learning: the ML Specialization counts -> met.
- Docker without Kubernetes -> partial; CI/CD without cloud -> partial.
- For a years range, min_years is the lower bound.
- Before marking partial or missing, search the chunks for the keyword.
