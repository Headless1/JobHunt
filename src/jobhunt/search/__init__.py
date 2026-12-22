"""Job search: SearchQuery describes what to look for, JobSource subclasses fetch it from a site."""

from jobhunt.search.base import JobSource, RateLimitedError, SearchError, SearchQuery
from jobhunt.search.linkedin import LinkedInSource

__all__ = ["JobSource", "LinkedInSource", "RateLimitedError", "SearchError", "SearchQuery"]
