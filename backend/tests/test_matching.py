from evaluation.matching import pair_requirements
from evaluation.schema import LabelledRequirement

def label(name, aliases=None):
    return LabelledRequirement(name=name, aliases=aliases or [], importance="must_have", verdict="met")

def test_exact_and_alias_names_are_paired():
    labelled = [label("Python"), label("Communication", ["communication skills"])]
    extracted = [{"name": "communication skills"}, {"name": "Python"}]
    result = pair_requirements(extracted, labelled)
    assert [(l.name, e["name"]) for l, e in result["pairs"]] == [
        ("Python", "Python"), ("Communication", "communication skills")]

def test_canonical_forms_handle_generic_words_and_aliases():
    labelled = [label("RAG"), label("Kubernetes")]
    extracted = [{"name": "RAG pipelines"}, {"name": "k8s"}]
    assert len(pair_requirements(extracted, labelled)["pairs"]) == 2

def test_missed_and_extra_requirements_are_reported():
    labelled = [label("Python"), label("Vector databases")]
    extracted = [{"name": "Python"}, {"name": "Agile"}]
    result = pair_requirements(extracted, labelled)
    assert [r.name for r in result["missed"]] == ["Vector databases"]
    assert [r["name"] for r in result["extra"]] == ["Agile"]

def test_a_duplicate_extraction_counts_as_extra():
    result = pair_requirements([{"name": "Python"}, {"name": "Python"}], [label("Python")])
    assert len(result["pairs"]) == 1
    assert len(result["extra"]) == 1
    
def test_containment_pairs_reworded_requirements():
    labelled = [label("Maintainable, scalable system design"), label("Python")]
    extracted = [{"name": "System design"}, {"name": "AI"}]
    result = pair_requirements(extracted, labelled)
    assert [(l.name, e["name"]) for l, e in result["pairs"]] == [("Maintainable, scalable system design", "System design")]
    assert [r["name"] for r in result["extra"]] == ["AI"]