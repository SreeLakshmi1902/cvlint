from app.requirement_extractor import verify_quotes
from app.schemas import JobRequirements, Requirement

from app.requirement_extractor import merge_or_alternatives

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