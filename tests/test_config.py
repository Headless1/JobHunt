from pathlib import Path

import pytest

from jobhunt.config import Config, ConfigError

EXAMPLE = Path(__file__).parent.parent / "config.example.toml"


def test_example_config_is_valid():
    config = Config.load(EXAMPLE)

    assert config.query.search_term == "python developer"
    assert config.query.distance_miles == 25
    assert config.job_filter.job_types == {"fulltime", "parttime"}
    assert not config.job_filter.match_all


def test_only_title_is_required():
    config = Config.from_dict({"search": {"title": "python"}})

    assert config.query.hours_old == 24
    assert config.query.location is None
    assert config.job_filter.keywords == ()


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError, match="config.example.toml"):
        Config.load(tmp_path / "config.toml")


def test_invalid_toml(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text("[search\n")

    with pytest.raises(ConfigError):
        Config.load(path)


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({}, "search"),
        ({"search": {}}, "title"),
        ({"search": {"title": "x", "radius": 25}}, "unknown key"),
        ({"search": {"title": "x"}, "filters": {}}, "unknown section"),
        ({"search": {"title": "x", "hours_old": "24"}}, "hours_old"),
        ({"search": {"title": "x", "radius_miles": True}}, "radius_miles"),
        ({"search": {"title": "x", "results_wanted": 500}}, "results_wanted"),
        ({"search": {"title": "x"}, "filter": {"keywords": "python"}}, "keywords"),
        ({"search": {"title": "x"}, "filter": {"keywords_match": "some"}}, "keywords_match"),
        ({"search": {"title": "x"}, "filter": {"job_types": ["sometimes"]}}, "job type"),
    ],
)
def test_invalid_values(data, message):
    with pytest.raises(ConfigError, match=message):
        Config.from_dict(data)
