from app.requirement_extractor import verify_quotes
from app.schemas import JobRequirements, Requirement

from app.requirement_extractor import merge_or_alternatives, drop_non_requirement_sections, merge_adjacent_alternatives

JD = """Requirements:
- 2+ years of professional experience with Python
- Hands-on experience with AWS, Azure or GCP"""

def make_job(quote):
    requirement = Requirement(name="Python", category="technical", importance="must_have", source_quote=quote)
    return JobRequirements(job_title="AI Engineer", requirements=[requirement])

def test_exact_quote_is_verified():
    result = verify_quotes(make_job("professional experience with Python"), JD)
    assert result[0]["quote_verified"] is True

def test_invented_quote_is_not_verified():
    result = verify_quotes(make_job("expert in Rust and Go"), JD)
    assert result[0]["quote_verified"] is False

def test_case_and_spacing_differences_are_ignored():
    result = verify_quotes(make_job("PROFESSIONAL   experience with python"), JD)
    assert result[0]["quote_verified"] is True
    
def test_unicode_dashes_and_quotes_match_plain_ones():
    job = JobRequirements(job_title="x", requirements=[Requirement(
        name="GitHub", category="technical", importance="must_have",
        source_quote="Hands\u2011on experience with \u201cGitHub\u201d")])
    result = verify_quotes(job, 'Hands-on experience with "GitHub".')
    assert result[0]["quote_verified"]

def req(name, quote, importance="must_have", verified=True):
    return {"name": name, "alternatives": [], "category": "technical", "importance": importance,
            "source_quote": quote, "quote_verified": verified}

def test_rows_split_from_an_or_list_are_merged():
    quote = "tools like Zapier, Make.com, Power Automate, or OpenAI APIs"
    result = merge_or_alternatives([req("Zapier", quote), req("Make.com", quote),
                                    req("OpenAI APIs", quote), req("Python", "strong Python")])
    assert [r["name"] for r in result] == ["Zapier", "Python"]
    assert result[0]["alternatives"] == ["Make.com", "OpenAI APIs"]

def test_and_lists_are_not_merged():
    quote = "Experience with Docker and Kubernetes"
    assert len(merge_or_alternatives([req("Docker", quote), req("Kubernetes", quote)])) == 2

def test_merged_importance_takes_the_stronger_value():
    quote = "Experience with AWS (preferred), Azure, or GCP"
    result = merge_or_alternatives([req("AWS", quote, "nice_to_have"), req("Azure", quote, "must_have")])
    assert result[0]["importance"] == "must_have"

def test_unverified_quotes_are_never_merged():
    quote = "Zapier or Make.com"
    assert len(merge_or_alternatives([req("Zapier", quote, verified=False),
                                      req("Make.com", quote, verified=False)])) == 2
    
SECTIONED_JD = """AI Engineer
We build AI products for customers.
What you'll do:
* Build AI agents and chatbots
What you'll need:
* Experience with Python and prompt engineering
* Clear communication
What we offer:
* Free lunch
"""

def test_requirements_from_duties_intro_and_benefits_are_dropped():
    reqs = [req("AI agents", "Build AI agents"), req("Python", "Experience with Python"),
            req("Lunch", "Free lunch"), req("AI products", "We build AI products")]
    kept, dropped = drop_non_requirement_sections(reqs, SECTIONED_JD)
    assert [r["name"] for r in kept] == ["Python"]
    assert [r["name"] for r in dropped] == ["AI agents", "Lunch", "AI products"]

def test_quote_in_both_duties_and_requirements_is_kept():
    jd = SECTIONED_JD.replace("Build AI agents and chatbots", "Build AI agents using prompt engineering")
    kept, _ = drop_non_requirement_sections([req("Prompt engineering", "prompt engineering")], jd)
    assert len(kept) == 1

def test_nothing_is_dropped_without_a_requirements_heading():
    jd = "Build AI agents.\nPython is essential."
    kept, dropped = drop_non_requirement_sections([req("AI agents", "Build AI agents")], jd)
    assert dropped == []

def test_unverified_quotes_are_kept():
    kept, _ = drop_non_requirement_sections([req("X", "Build AI agents", verified=False)], SECTIONED_JD)
    assert len(kept) == 1
    
def test_duty_quote_is_kept_when_the_name_appears_in_requirements():
    kept, dropped = drop_non_requirement_sections([req("Python", "Build AI agents and chatbots")], SECTIONED_JD)
    assert [r["name"] for r in kept] == ["Python"]
    assert dropped == []

LIST_JD = """You've used tools like Zapier, Make.com, Power Automate, or OpenAI APIs.
Experience with Docker and Kubernetes.
AWS (preferred), Azure, or GCP."""

def test_adjacent_items_of_an_or_list_are_merged():
    reqs = [req(n, n) for n in ("Zapier", "Make.com", "Power Automate", "OpenAI APIs")]
    result = merge_adjacent_alternatives(reqs, LIST_JD)
    assert [r["name"] for r in result] == ["Zapier"]
    assert result[0]["alternatives"] == ["Make.com", "Power Automate", "OpenAI APIs"]

def test_and_lists_are_not_merged_by_adjacency():
    result = merge_adjacent_alternatives([req("Docker", "Docker"), req("Kubernetes", "Kubernetes")], LIST_JD)
    assert len(result) == 2

def test_parenthetical_notes_do_not_break_a_list():
    result = merge_adjacent_alternatives([req("AWS", "AWS"), req("Azure", "Azure"), req("GCP", "GCP")], LIST_JD)
    assert [r["name"] for r in result] == ["AWS"]
    
def test_rescue_finds_the_plural_form_in_requirements():
    jd = "What you'll do:\n* Develop APIs\nWhat you'll need:\n* Experience building enterprise APIs"
    kept, _ = drop_non_requirement_sections([req("API", "Develop APIs")], jd)
    assert len(kept) == 1
