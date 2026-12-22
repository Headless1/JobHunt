import pytest

from jobhunt.job import Job
from jobhunt.search.filter import JobFilter, normalize_job_type


def make_job(title="Developer", description="", job_type=None):
    return Job(
        id="li-1",
        site="linkedin",
        title=title,
        url="https://www.linkedin.com/jobs/view/1",
        description=description,
        job_type=job_type,
    )


def test_empty_filter_keeps_everything():
    assert JobFilter().matches(make_job())


@pytest.mark.parametrize("value", ["Full-time", "full time", "FULLTIME"])
def test_normalize_job_type(value):
    assert normalize_job_type(value) == "fulltime"


def test_unknown_job_type_is_rejected():
    with pytest.raises(ValueError):
        JobFilter(job_types=["sometimes"])


def test_job_type_filter():
    job_filter = JobFilter(job_types=["full-time"])

    assert job_filter.matches(make_job(job_type="fulltime"))
    assert not job_filter.matches(make_job(job_type="contract"))
    assert job_filter.matches(make_job(job_type=None))  # unknown type is kept


def test_any_keyword():
    job_filter = JobFilter(keywords=["django", "flask"])

    assert job_filter.matches(make_job(description="We use Django and Postgres."))
    assert not job_filter.matches(make_job(description="We use Rails."))


def test_all_keywords():
    job_filter = JobFilter(keywords=["python", "sql"], match_all=True)

    assert job_filter.matches(make_job(description="Python and SQL"))
    assert not job_filter.matches(make_job(description="Python only"))


@pytest.mark.parametrize(
    ("keyword", "text", "expected"),
    [
        ("go", "Experience with Go required", True),
        ("go", "Work at Google", False),
        ("java", "JavaScript developer", False),
        ("c++", "Modern C++, CMake", True),
        (".net", "C# and .NET 8", True),
    ],
)
def test_keywords_match_whole_words_only(keyword, text, expected):
    assert JobFilter(keywords=[keyword]).matches(make_job(description=text)) is expected


def test_keywords_checked_in_title_when_description_missing():
    job_filter = JobFilter(keywords=["python"])

    assert job_filter.matches(make_job(title="Python Developer", description=None))
    assert not job_filter.matches(make_job(title="Developer", description=None))
