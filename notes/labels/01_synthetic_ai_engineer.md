# Label 01: AI Engineer, Melbourne

## Job description

```
AI Engineer - Melbourne
We are looking for an AI Engineer to build LLM-powered product features.
Requirements:
- 2+ years of professional experience with Python
- Experience building RAG pipelines and working with vector databases
- Hands-on experience with AWS, Azure or GCP
- Strong communication skills
Nice to have:
- Experience with Docker and Kubernetes
- A degree in Computer Science or a related field
```

## Expected verdicts (Resume-Deloitte.pdf)

| Requirement                   | Importance   | Verdict | Evidence                                                                                        |
| ----------------------------- | ------------ | ------- | ----------------------------------------------------------------------------------------------- |
| Python, 2+ years professional | must have    | partial | Strong academic Python; ~6 months professional Python (MAVERIC); SecureKloud work was Java/Node |
| RAG                           | must have    | missing | none                                                                                            |
| Vector databases              | must have    | missing | none                                                                                            |
| AWS / Azure / GCP             | must have    | missing | none                                                                                            |
| Communication                 | must have    | met     | walkthrough videos for senior stakeholders, documentation, co-facilitated hackathon             |
| Docker                        | nice to have | met     | containerised Python ML code as Docker images (MAVERIC)                                         |
| Kubernetes                    | nice to have | missing | none                                                                                            |
| CS or related degree          | nice to have | met     | Master of AI; Integrated MSc Software Systems                                                   |


## Evaluation notes (3 Dec)

- Label converted from the original hand-written table (no model draft).
- First automated evaluation, 3 runs: recall 1.0, precision 1.0,
  verdict accuracy 0.958 (23/24), evidence accuracy 1.0.
- Only error: Python judged "met" instead of "partial" in 1 of 3 runs.
  Python's verdict is unstable (about 1 run in 3).
- Caveat: prompts were tuned on this job, so it belongs to the development set;
  its numbers are optimistic.
