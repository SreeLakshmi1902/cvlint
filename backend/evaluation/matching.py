import re

from app.skill_matcher import canonical_forms
from evaluation.schema import LabelledRequirement

STOPWORDS = {"a", "an", "and", "or", "of", "in", "with", "the", "to", "for", "on", "at"}
MIN_CONTAINED_WORDS = 2

def label_forms(requirement: LabelledRequirement) -> set[str]:
    forms = set()
    for name in [requirement.name, *requirement.aliases]:
        forms |= canonical_forms(name)
    return forms

def content_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9+#.]+", text.lower()) if w not in STOPWORDS}

def contains_match(extracted_name: str, requirement: LabelledRequirement) -> bool:
    extracted_words = content_words(extracted_name)
    for name in [requirement.name, *requirement.aliases]:
        label_words = content_words(name)
        smaller, larger = sorted([extracted_words, label_words], key=len)
        if len(smaller) >= MIN_CONTAINED_WORDS and smaller <= larger:
            return True
    return False

def pair_requirements(extracted: list[dict], labelled: list[LabelledRequirement]) -> dict:
    unmatched = list(range(len(extracted)))
    paired: dict[int, int] = {}

    def pair_pass(matches) -> None:
        for li, label_req in enumerate(labelled):
            if li in paired:
                continue
            hit = next((i for i in unmatched if matches(extracted[i], label_req)), None)
            if hit is not None:
                unmatched.remove(hit)
                paired[li] = hit

    pair_pass(lambda e, l: bool(canonical_forms(e["name"]) & label_forms(l)))
    pair_pass(lambda e, l: contains_match(e["name"], l))

    pairs = [(labelled[li], extracted[ei]) for li, ei in sorted(paired.items())]
    missed = [labelled[li] for li in range(len(labelled)) if li not in paired]
    extra = [extracted[i] for i in unmatched]
    return {"pairs": pairs, "missed": missed, "extra": extra}