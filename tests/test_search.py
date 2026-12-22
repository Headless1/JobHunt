from datetime import date

import pandas as pd
import pytest

from jobhunt.search import LinkedInSource, RateLimitedError, SearchError, SearchQuery
from jobhunt.search import linkedin as linkedin_module
from jobhunt.search.jobspy_rows import jobs_from_dataframe


@pytest.mark.parametrize(
    "kwargs",
    [
        {"search_term": "  "},
        {"search_term": "python", "hours_old": 0},
        {"search_term": "python", "results_wanted": 0},
        {"search_term": "python", "results_wanted": 51},
        {"search_term": "python", "distance_miles": -1},
    ],
)
def test_query_rejects_invalid_values(kwargs):
    with pytest.raises(ValueError):
        SearchQuery(**kwargs)


def jobspy_row(**overrides):
    """One row with the columns JobSpy returns (only those we use)."""
    return {
        "id": "li-1",
        "site": "linkedin",
        "job_url": "https://www.linkedin.com/jobs/view/1",
        "title": "Python Developer",
        "company": "Acme",
        "location": "Berlin, Germany",
        "date_posted": date(2026, 12, 14),
        "is_remote": False,
        "job_type": "fulltime",
        "description": "Write Python.",
    } | overrides


def fake_scrape(errors=None, calls=None):
    def scrape_jobs(**kwargs):
        if calls is not None:
            calls.append(kwargs)
        df = pd.DataFrame([jobspy_row()])
        df.attrs = {"errors": errors or {}}
        return df

    return scrape_jobs


def test_linkedin_passes_query_to_jobspy(monkeypatch):
    calls = []
    monkeypatch.setattr(linkedin_module, "scrape_jobs", fake_scrape(calls=calls))
    query = SearchQuery(search_term="python", location="Berlin", hours_old=48, results_wanted=10)

    jobs = LinkedInSource().search(query)

    assert [job.id for job in jobs] == ["li-1"]
    sent = calls[0]
    assert sent["site_name"] == "linkedin"
    assert sent["search_term"] == "python"
    assert sent["location"] == "Berlin"
    assert sent["hours_old"] == 48
    assert sent["results_wanted"] == 10
    assert sent["fetch_description"] is True


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        ("response status code 429 (blocked: use a proxy)", RateLimitedError),
        ("response status code 500", SearchError),
    ],
)
def test_linkedin_raises_on_jobspy_error(monkeypatch, error, expected):
    monkeypatch.setattr(linkedin_module, "scrape_jobs", fake_scrape(errors={"linkedin": error}))

    with pytest.raises(expected):
        LinkedInSource().search(SearchQuery(search_term="python"))


def test_dataframe_missing_values_become_none():
    # pandas turns missing values into NaN, e.g. when a description couldn't be fetched.
    df = pd.DataFrame(
        [jobspy_row(), jobspy_row(id="li-2", description=None, is_remote=None, company=None)]
    )

    jobs = jobs_from_dataframe(df)

    assert jobs[1].description is None
    assert not jobs[1].has_description
    assert jobs[1].is_remote is None
    assert jobs[1].company is None
    assert jobs[0].date_posted == date(2026, 12, 14)


def test_dataframe_skips_invalid_rows():
    df = pd.DataFrame([jobspy_row(), jobspy_row(id="li-2", job_url=None)])

    assert [job.id for job in jobs_from_dataframe(df)] == ["li-1"]
