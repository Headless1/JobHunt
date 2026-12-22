"""Command line entry point: `jobhunt search` (and later `jobhunt bot`)."""

import argparse
import sys
from pathlib import Path

from jobhunt.config import DEFAULT_PATH, Config, ConfigError
from jobhunt.job import Job
from jobhunt.search import JobSource, LinkedInSource, RateLimitedError, SearchError


class SearchCommand:
    """One search run: fetch jobs from a source, filter them, print the matches."""

    def __init__(self, config: Config, source: JobSource) -> None:
        self.config = config
        self.source = source

    def run(self) -> int:
        """Returns the process exit code: 0 on success, 1 if the search failed."""
        try:
            jobs = self.source.search(self.config.query)
        except RateLimitedError as e:
            print(f"{self.source.name}: rate-limited, skipping this run. {e}", file=sys.stderr)
            return 1
        except SearchError as e:
            print(f"{self.source.name}: {e}", file=sys.stderr)
            return 1

        matched = self.config.job_filter.apply(jobs)
        for i, job in enumerate(matched, 1):
            self._print_job(i, job)
        missing = sum(not job.has_description for job in jobs)
        print(
            f"\n{len(jobs)} jobs found, {len(matched)} match the filter "
            f"({missing} without description: keywords checked in the title only)"
        )
        return 0

    @staticmethod
    def _print_job(number: int, job: Job) -> None:
        print(f"{number:2}. {job.title} | {job.company} | {job.location}")
        print(f"    posted {job.date_posted} | {job.job_type or 'type unknown'} | {job.url}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="jobhunt")
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search", help="search LinkedIn once and print matching jobs")
    search.add_argument(
        "--config", type=Path, default=DEFAULT_PATH, help=f"default: {DEFAULT_PATH}"
    )
    args = parser.parse_args(argv)

    try:
        config = Config.load(args.config)
    except ConfigError as e:
        print(f"config error: {e}", file=sys.stderr)
        return 2
    return SearchCommand(config, LinkedInSource()).run()
