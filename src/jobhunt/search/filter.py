"""Filter downloaded jobs by employment type and keywords (LinkedIn can't do this server-side)."""

import re
from collections.abc import Iterable

from jobhunt.job import Job

# JobSpy's employment types. Config may also spell them like LinkedIn does: "Full-time".
JOB_TYPES = frozenset(
    {"fulltime", "parttime", "contract", "temporary", "internship", "volunteer", "other"}
)


def normalize_job_type(value: str) -> str:
    """'Full-time' / 'full time' / 'fulltime' -> 'fulltime'."""
    normalized = value.lower().replace("-", "").replace(" ", "")
    if normalized not in JOB_TYPES:
        raise ValueError(f"unknown job type {value!r}, expected one of {sorted(JOB_TYPES)}")
    return normalized


def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    # Whole words only, so "Go" doesn't match "Google". \b would break on "C++" and ".NET",
    # so check for "no letter/digit right before and after" instead.
    return re.compile(rf"(?<!\w){re.escape(keyword)}(?!\w)", re.IGNORECASE)


class JobFilter:
    """Decides which jobs to keep. An empty job_types or keywords list means "don't filter"."""

    def __init__(
        self,
        *,
        job_types: Iterable[str] = (),
        keywords: Iterable[str] = (),
        match_all: bool = False,
    ) -> None:
        self._job_types = frozenset(normalize_job_type(t) for t in job_types)
        self._keywords = tuple(k.strip() for k in keywords if k.strip())
        self._patterns = [_keyword_pattern(k) for k in self._keywords]
        self._match_all = match_all

    @property
    def job_types(self) -> frozenset[str]:
        return self._job_types

    @property
    def keywords(self) -> tuple[str, ...]:
        return self._keywords

    @property
    def match_all(self) -> bool:
        """True: every keyword must appear. False: at least one."""
        return self._match_all

    def matches(self, job: Job) -> bool:
        return self._job_type_ok(job) and self._keywords_ok(job)

    def apply(self, jobs: Iterable[Job]) -> list[Job]:
        return [job for job in jobs if self.matches(job)]

    def _job_type_ok(self, job: Job) -> bool:
        # A job LinkedIn didn't give an employment type for is kept: we can't tell, and
        # dropping it would lose jobs whose detail page simply lacks that field.
        return not self._job_types or job.job_type is None or job.job_type in self._job_types

    def _keywords_ok(self, job: Job) -> bool:
        if not self._patterns:
            return True
        # If the description couldn't be fetched, only the title is checked.
        text = f"{job.title}\n{job.description or ''}"
        found = (pattern.search(text) is not None for pattern in self._patterns)
        return all(found) if self._match_all else any(found)
