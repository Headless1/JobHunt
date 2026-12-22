"""LinkedIn search via JobSpy, using LinkedIn's public guest pages (no login, no proxies)."""

from jobspy import scrape_jobs

from jobhunt.job import Job
from jobhunt.search.base import JobSource, RateLimitedError, SearchError, SearchQuery
from jobhunt.search.jobspy_rows import jobs_from_dataframe


class LinkedInSource(JobSource):
    name = "linkedin"

    def __init__(self, *, fetch_description: bool = True) -> None:
        # With descriptions, JobSpy makes one extra request per job; without them we only
        # get title/company/location, which isn't enough to write a cover letter.
        self.fetch_description = fetch_description

    def search(self, query: SearchQuery) -> list[Job]:
        df = scrape_jobs(
            site_name=self.name,
            search_term=query.search_term,
            location=query.location,
            distance=query.distance_miles,
            hours_old=query.hours_old,
            results_wanted=query.results_wanted,
            fetch_description=self.fetch_description,
        )
        # JobSpy doesn't raise on HTTP errors: it logs them, stops paging and returns what it
        # has so far. The error message is only available in DataFrame.attrs.
        error = df.attrs.get("errors", {}).get(self.name)
        if error:
            if "429" in error or "403" in error or "blocked" in error:
                raise RateLimitedError(f"LinkedIn blocked the search: {error}")
            raise SearchError(f"LinkedIn search failed: {error}")
        return jobs_from_dataframe(df)
