"""Site-independent search interface: what to search for, and what every job site must do."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from jobhunt.job import Job

# Keep request volume low (see CLAUDE.md): never ask a site for more than this per run.
MAX_RESULTS_WANTED = 50


class SearchError(Exception):
    """A job site returned an error instead of results."""


class RateLimitedError(SearchError):
    """The site rate-limited or blocked us (HTTP 429/403). Skip it for this run, don't retry."""


@dataclass(frozen=True, kw_only=True)
class SearchQuery:
    """What to search for. The same query can be sent to any JobSource."""

    search_term: str
    location: str | None = None
    distance_miles: int | None = None  # radius around location; None = site default
    hours_old: int = 24  # only jobs posted within the last N hours
    results_wanted: int = 25  # max jobs to fetch in one search

    def __post_init__(self) -> None:
        if not self.search_term.strip():
            raise ValueError("search_term must not be empty")
        if self.hours_old <= 0:
            raise ValueError("hours_old must be positive")
        if not 1 <= self.results_wanted <= MAX_RESULTS_WANTED:
            raise ValueError(f"results_wanted must be between 1 and {MAX_RESULTS_WANTED}")
        if self.distance_miles is not None and self.distance_miles < 0:
            raise ValueError("distance_miles must not be negative")


class JobSource(ABC):
    """One job site. Subclasses turn a SearchQuery into a request to that site."""

    name: str

    @abstractmethod
    def search(self, query: SearchQuery) -> list[Job]:
        """Run one search. Raises SearchError (or RateLimitedError) if the site fails."""
