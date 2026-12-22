"""Live test against LinkedIn. Not run by default: `uv run pytest -m live -s` (-s shows the output).

Keep results_wanted small and don't run this repeatedly: every run is real traffic to LinkedIn,
and too much of it gets the IP rate-limited (HTTP 429) for hours.
"""

import pytest

from jobhunt.job import Job
from jobhunt.search import LinkedInSource, RateLimitedError, SearchQuery

pytestmark = pytest.mark.live


def test_linkedin_live_search():
    query = SearchQuery(search_term="python developer", hours_old=24, results_wanted=5)

    try:
        jobs = LinkedInSource().search(query)
    except RateLimitedError as e:
        pytest.skip(f"LinkedIn rate-limited us, try again in a few hours: {e}")

    print()
    for i, job in enumerate(jobs, 1):
        description = f"{len(job.description)} chars" if job.description else "MISSING"
        print(f"{i:2}. {job.title} | {job.company} | {job.location} | {job.date_posted}")
        print(f"    {job.url}")
        print(f"    description: {description}")
    missing = sum(not job.has_description for job in jobs)
    print(f"{len(jobs)} jobs, {missing} without description")

    assert jobs, "LinkedIn returned no jobs for a common search term"
    assert len(jobs) <= query.results_wanted
    for job in jobs:
        assert isinstance(job, Job)
        assert job.site == "linkedin"
        assert job.id.startswith("li-")
        assert job.url.startswith("https://www.linkedin.com/jobs/view/")
    # Missing descriptions (429 on the per-job request) are expected sometimes, so they are
    # reported above rather than asserted.
