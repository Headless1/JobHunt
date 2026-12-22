from datetime import datetime

import pytest

from jobhunt.job import Job


def make_job(**overrides):
    fields = {
        "id": "li-1",
        "site": "linkedin",
        "title": "Python Developer",
        "url": "https://www.linkedin.com/jobs/view/1",
    } | overrides
    return Job(**fields)


def test_getters_return_constructor_values():
    job = make_job(company="Acme")

    assert job.id == "li-1"
    assert job.title == "Python Developer"
    assert job.company == "Acme"
    assert job.description is None


def test_setter_changes_value():
    job = make_job()

    job.title = "  Senior Python Developer "

    assert job.title == "Senior Python Developer"


def test_id_is_read_only():
    job = make_job()

    with pytest.raises(AttributeError):
        job.id = "li-2"


@pytest.mark.parametrize(
    "kwargs",
    [{"id": " "}, {"title": ""}, {"url": "www.example.com"}],
)
def test_constructor_validates(kwargs):
    with pytest.raises(ValueError):
        make_job(**kwargs)


def test_setter_validates():
    job = make_job()

    with pytest.raises(ValueError):
        job.title = "   "


def test_empty_description_becomes_none():
    assert not make_job(description="  ").has_description


def test_date_posted_drops_time():
    job = make_job(date_posted=datetime(2026, 12, 14, 9, 30))

    assert job.date_posted == datetime(2026, 12, 14).date()
