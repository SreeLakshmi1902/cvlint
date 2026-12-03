from app.skill_matcher import canonical_forms
from evaluation.schema import LabelledRequirement

def label_forms(requirement: LabelledRequirement) -> set[str]:
    forms = set()
    for name in [requirement.name, *requirement.aliases]:
        forms |= canonical_forms(name)
    return forms

def pair_requirements(extracted: list[dict], labelled: list[LabelledRequirement]) -> dict:
    unmatched = list(range(len(extracted)))
    pairs, missed = [], []
    for label_req in labelled:
        forms = label_forms(label_req)
        hit = next((i for i in unmatched if canonical_forms(extracted[i]["name"]) & forms), None)
        if hit is None:
            missed.append(label_req)
        else:
            unmatched.remove(hit)
            pairs.append((label_req, extracted[hit]))
    extra = [extracted[i] for i in unmatched]
    return {"pairs": pairs, "missed": missed, "extra": extra}