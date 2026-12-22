from jobhunt.cli import SearchCommand, main
from jobhunt.config import Config
from jobhunt.job import Job
from jobhunt.search import JobSource, RateLimitedError


class FakeSource(JobSource):
    name = "fake"

    def __init__(self, jobs=(), error=None):
        self.jobs = list(jobs)
        self.error = error

    def search(self, query):
        if self.error:
            raise self.error
        return self.jobs


def make_job(id, title, description):
    return Job(
        id=id,
        site="linkedin",
        title=title,
        url=f"https://www.linkedin.com/jobs/view/{id}",
        description=description,
    )


CONFIG = Config.from_dict({"search": {"title": "python"}, "filter": {"keywords": ["django"]}})


def test_search_prints_only_matching_jobs(capsys):
    jobs = [
        make_job("li-1", "Backend Developer", "Django, Postgres"),
        make_job("li-2", "Frontend Developer", "React"),
    ]

    exit_code = SearchCommand(CONFIG, FakeSource(jobs)).run()

    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Backend Developer" in out
    assert "Frontend Developer" not in out
    assert "2 jobs found, 1 match the filter" in out


def test_search_reports_rate_limit(capsys):
    source = FakeSource(error=RateLimitedError("429"))

    assert SearchCommand(CONFIG, source).run() == 1
    assert "rate-limited" in capsys.readouterr().err


def test_main_reports_config_error(tmp_path, capsys):
    exit_code = main(["search", "--config", str(tmp_path / "missing.toml")])

    assert exit_code == 2
    assert "config error" in capsys.readouterr().err
