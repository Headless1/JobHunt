"""Convert JobSpy's DataFrame into Job objects. All JobSpy sites share the same columns."""

import logging
from typing import Any

import pandas as pd

from jobhunt.job import Job

log = logging.getLogger(__name__)


def _clean(value: Any) -> Any:
    """pandas marks missing values as NaN/NaT/NA instead of None; turn them all into None."""
    return None if pd.isna(value) else value


def jobs_from_dataframe(df: pd.DataFrame) -> list[Job]:
    jobs = []
    for row in df.to_dict("records"):
        row = {key: _clean(value) for key, value in row.items()}
        try:
            jobs.append(
                Job(
                    id=row["id"] or "",
                    site=row["site"] or "",
                    title=row["title"] or "",
                    url=row["job_url"] or "",
                    company=row["company"],
                    location=row["location"],
                    date_posted=row["date_posted"],
                    is_remote=None if row["is_remote"] is None else bool(row["is_remote"]),
                    job_type=row["job_type"],
                    description=row["description"],
                )
            )
        except ValueError as e:
            # One malformed posting shouldn't lose the whole search.
            log.warning("skipping job %s: %s", row.get("id"), e)
    return jobs
