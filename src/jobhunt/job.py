"""One job posting, independent of the site it came from."""

from datetime import date, datetime


class Job:
    """A job posting. `id` and `site` are read-only; other fields are validated on set."""

    def __init__(
        self,
        *,
        id: str,
        site: str,
        title: str,
        url: str,
        company: str | None = None,
        location: str | None = None,
        date_posted: date | None = None,
        is_remote: bool | None = None,
        job_type: str | None = None,
        description: str | None = None,
    ) -> None:
        if not id.strip():
            raise ValueError("id must not be empty")
        if not site.strip():
            raise ValueError("site must not be empty")
        self._id = id
        self._site = site
        # Assigning through the properties runs the setters' validation.
        self.title = title
        self.url = url
        self.company = company
        self.location = location
        self.date_posted = date_posted
        self.is_remote = is_remote
        self.job_type = job_type
        self.description = description

    def __repr__(self) -> str:
        return f"Job(id={self._id!r}, title={self._title!r}, company={self._company!r})"

    # --- read-only -------------------------------------------------------------------------

    @property
    def id(self) -> str:
        """Site-prefixed ID from JobSpy, e.g. 'li-4500940809'."""
        return self._id

    @property
    def site(self) -> str:
        return self._site

    @property
    def has_description(self) -> bool:
        return self._description is not None

    # --- read-write ------------------------------------------------------------------------

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        if not value.strip():
            raise ValueError("title must not be empty")
        self._title = value.strip()

    @property
    def url(self) -> str:
        return self._url

    @url.setter
    def url(self, value: str) -> None:
        if not value.startswith(("http://", "https://")):
            raise ValueError(f"url must start with http:// or https://, got {value!r}")
        self._url = value

    @property
    def company(self) -> str | None:
        return self._company

    @company.setter
    def company(self, value: str | None) -> None:
        self._company = (value.strip() or None) if value else None

    @property
    def location(self) -> str | None:
        return self._location

    @location.setter
    def location(self, value: str | None) -> None:
        self._location = (value.strip() or None) if value else None

    @property
    def date_posted(self) -> date | None:
        return self._date_posted

    @date_posted.setter
    def date_posted(self, value: date | None) -> None:
        # datetime is a subclass of date; keep only the day.
        self._date_posted = value.date() if isinstance(value, datetime) else value

    @property
    def is_remote(self) -> bool | None:
        """None means the site didn't say."""
        return self._is_remote

    @is_remote.setter
    def is_remote(self, value: bool | None) -> None:
        self._is_remote = value

    @property
    def job_type(self) -> str | None:
        """JobSpy's value, e.g. 'fulltime' or 'parttime'. None if the site didn't say."""
        return self._job_type

    @job_type.setter
    def job_type(self, value: str | None) -> None:
        self._job_type = (value.strip().lower() or None) if value else None

    @property
    def description(self) -> str | None:
        """None if the description couldn't be fetched (e.g. LinkedIn returned 429)."""
        return self._description

    @description.setter
    def description(self, value: str | None) -> None:
        self._description = (value.strip() or None) if value else None
