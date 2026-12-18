import re

from app.llm_client import generate_structured
from app.schemas import JobRequirements

from app.skill_matcher import text_forms

EXTRACTION_PROMPT = """You extract candidate requirements from a job description for resume matching.

Rules:
- Create one requirement per distinct skill, technology, qualification or kind of experience.
- "name" must be short, as it would appear on a resume: "Python", "RAG", "Docker", "Communication". Never a full sentence.
- Use the bare technology name without extra words: "RAG" not "RAG pipelines", "Python" not "Python programming", "AWS" not "AWS services".
- When the job accepts alternatives ("AWS, Azure or GCP"), create one requirement with name "AWS" and alternatives ["Azure", "GCP"].
- "and" or a list without "or" means each item is required separately: "Docker and Kubernetes" becomes two requirements. Only "or" creates alternatives.
- Items listed under a heading such as "Nice to have", "Preferred" or "Bonus" are nice_to_have, even if the line itself does not say so.
- If a line states years of experience with a skill ("2+ years of Python"), set min_years on that skill's requirement (2) and do not create a separate requirement for the years.
- Named technologies, tools and techniques are always separate requirements, even in one phrase: "building RAG pipelines and working with vector databases" gives "RAG" and "Vector databases". Only general practices or qualities listed together stay as one requirement ("testing, security and maintainability"). Do not create a requirement that repeats another one.
- category: "technical" for languages, frameworks, tools, platforms and techniques; "domain" for industry knowledge; "soft_skill"; "qualification" for degrees and certifications; "experience" for years or kinds of experience.
- importance: "nice_to_have" when the text says preferred, desirable, bonus, a plus or similar; otherwise "must_have".
- Take requirements mainly from sections that describe the candidate ("Requirements", "What you'll bring", "About you"). From responsibilities, add only named technologies or tools that are not already listed.
- Never use a generic word on its own as a requirement name, such as "software", "secure" or "controls".
- source_quote must be copied exactly from the job description.
- Do not include benefits, company information, or anything the job description does not state.

JOB DESCRIPTION:
{job_description}
"""

def extract_requirements(job_description: str) -> JobRequirements:
    prompt = EXTRACTION_PROMPT.format(job_description=job_description)
    return generate_structured(prompt, JobRequirements, label="extract_requirements")

CHARACTER_MAP = str.maketrans({
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2212": "-",
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u00a0": " ",
})

def normalize_text(text: str) -> str:
    return " ".join(text.translate(CHARACTER_MAP).lower().split())

def verify_quotes(job: JobRequirements, job_description: str) -> list[dict]:
    jd = normalize_text(job_description)
    return [
        {**requirement.model_dump(), "quote_verified": normalize_text(requirement.source_quote) in jd}
        for requirement in job.requirements
    ]
    
OR_WORD = re.compile(r"\bor\b")
IMPORTANCE_RANK = {"nice_to_have": 0, "must_have": 1}

def merge_or_alternatives(requirements: list[dict]) -> list[dict]:
    merged, position_by_quote = [], {}
    for requirement in requirements:
        quote = normalize_text(requirement["source_quote"])
        mergeable = requirement.get("quote_verified") and OR_WORD.search(quote)
        if mergeable and quote in position_by_quote:
            target = merged[position_by_quote[quote]]
            new_names = [requirement["name"], *requirement.get("alternatives", [])]
            target["alternatives"] = list(dict.fromkeys(
                [*target["alternatives"], *(n for n in new_names if n != target["name"])]))
            if IMPORTANCE_RANK[requirement["importance"]] > IMPORTANCE_RANK[target["importance"]]:
                target["importance"] = requirement["importance"]
            continue
        if mergeable:
            position_by_quote[quote] = len(merged)
        merged.append({**requirement, "alternatives": list(requirement.get("alternatives", []))})
    return merged

SECTION_HEADINGS = {
    "responsibilities": ("what you'll do", "what you will do", "what you'll build", "your work will include",
                         "responsibilities", "key responsibilities", "the role", "about the role", "day to day",
                         "in this role"),
    "requirements": ("requirements", "what you'll need", "what you will need", "what you'll bring",
                     "what you will bring", "we're looking for", "we are looking for", "your toolkit",
                     "about you", "qualifications", "preferred skills", "preferred qualifications", "skills", "skills and experience", "key skills", "nice to have", "preferred", "bonus"),
    "other": ("about the job", "about us", "the foundation", "what we offer", "benefits", "how you work",
              "why join"),
}

DROPPED_SECTIONS = ("responsibilities", "other")

def heading_section(line: str) -> str | None:
    text = line.strip().rstrip(":").strip()
    for section, phrases in SECTION_HEADINGS.items():
        if text in phrases:
            return section
    return None

def line_sections(job_description: str) -> list[tuple[str, str]]:
    lines = [normalize_text(line) for line in job_description.splitlines()]
    has_requirements = any(heading_section(line) == "requirements" for line in lines)
    current = "other" if has_requirements else "unknown"
    result = []
    for line in lines:
        section = heading_section(line)
        if section:
            current = section
        elif line:
            result.append((line, current))
    return result

def quote_section(quote: str, sections: list[tuple[str, str]]) -> str:
    found = {section for line, section in sections if quote in line}
    if not found or "requirements" in found or "unknown" in found:
        return "requirements" if "requirements" in found else "unknown"
    return "responsibilities" if "responsibilities" in found else "other"

def drop_non_requirement_sections(requirements: list[dict], job_description: str) -> tuple[list[dict], list[dict]]:
    sections = line_sections(job_description)
    kept, dropped = [], []
    for requirement in requirements:
        section = "unknown"
        if requirement.get("quote_verified"):
            section = quote_section(normalize_text(requirement["source_quote"]), sections)
        if section in DROPPED_SECTIONS and not named_in_requirements(requirement, sections):
            dropped.append(requirement)
        else:
            kept.append(requirement)
    return kept, dropped

def mentioned_in(form: str, text: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(form)}(?!\w)", text) is not None

def named_in_requirements(requirement: dict, sections: list[tuple[str, str]]) -> bool:
    text = " ".join(line for line, section in sections if section == "requirements")
    options = [requirement["name"], *requirement.get("alternatives", [])]
    return any(mentioned_in(form, text) or mentioned_in(form + "s", text) for option in options for form in text_forms(option))

def fold_into(target: dict, other: dict) -> None:
    names = [other["name"], *other.get("alternatives", [])]
    target["alternatives"] = list(dict.fromkeys(
        [*target["alternatives"], *(n for n in names if n != target["name"])]))
    if IMPORTANCE_RANK[other["importance"]] > IMPORTANCE_RANK[target["importance"]]:
        target["importance"] = other["importance"]
        
LIST_GAP = re.compile(r"[\s,/]*(?:\bor\b)?[\s,/]*")

def locate(quote: str, lines: list[str]) -> tuple[int, int, int] | None:
    for line_no, line in enumerate(lines):
        start = line.find(quote)
        if start != -1:
            return line_no, start, start + len(quote)
    return None

def merge_adjacent_alternatives(requirements: list[dict], job_description: str) -> list[dict]:
    lines = [normalize_text(line) for line in job_description.splitlines()]
    reqs = [{**r, "alternatives": list(r.get("alternatives", []))} for r in requirements]
    located = []
    for position, r in enumerate(reqs):
        if r.get("quote_verified"):
            spot = locate(normalize_text(r["source_quote"]), lines)
            if spot:
                located.append((*spot, position))
    located.sort()

    groups, group, has_or, previous = [], [], False, None
    for line_no, start, end, position in located:
        if previous and previous[0] == line_no and start >= previous[2]:
            gap = re.sub(r"\([^)]*\)", "", lines[line_no][previous[2]:start])
            if LIST_GAP.fullmatch(gap):
                group.append(position)
                has_or = has_or or bool(OR_WORD.search(gap))
                previous = (line_no, start, end)
                continue
        if len(group) > 1 and has_or:
            groups.append(group)
        group, has_or, previous = [position], False, (line_no, start, end)
    if len(group) > 1 and has_or:
        groups.append(group)

    absorbed = set()
    for group in groups:
        for position in group[1:]:
            fold_into(reqs[group[0]], reqs[position])
            absorbed.add(position)
    return [r for position, r in enumerate(reqs) if position not in absorbed]