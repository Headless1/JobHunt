"""Load and validate config.toml (see config.example.toml for every option)."""

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jobhunt.search.base import SearchQuery
from jobhunt.search.filter import JobFilter

DEFAULT_PATH = Path("config.toml")

_REQUIRED = object()  # marker: the key has no default
_KEYS = {
    "search": {"title", "location", "radius_miles", "hours_old", "results_wanted"},
    "filter": {"job_types", "keywords", "keywords_match"},
}


class ConfigError(Exception):
    """config.toml is missing or has an invalid value."""


def _value(table: dict[str, Any], section: str, key: str, kind: type, default: Any = _REQUIRED):
    if key not in table:
        if default is _REQUIRED:
            raise ConfigError(f"[{section}] {key} is required")
        return default
    value = table[key]
    # bool is a subclass of int in Python, so `radius_miles = true` would pass an int check.
    if not isinstance(value, kind) or (kind is int and isinstance(value, bool)):
        raise ConfigError(f"[{section}] {key} must be {kind.__name__}, got {value!r}")
    return value


def _str_list(table: dict[str, Any], section: str, key: str) -> list[str]:
    values = _value(table, section, key, list, [])
    if not all(isinstance(v, str) for v in values):
        raise ConfigError(f"[{section}] {key} must be a list of strings, got {values!r}")
    return values


@dataclass(frozen=True)
class Config:
    query: SearchQuery
    job_filter: JobFilter

    @classmethod
    def load(cls, path: Path = DEFAULT_PATH) -> Config:
        try:
            with path.open("rb") as file:
                data = tomllib.load(file)
        except FileNotFoundError:
            raise ConfigError(f"{path} not found: copy config.example.toml to {path}") from None
        except tomllib.TOMLDecodeError as e:
            raise ConfigError(f"{path}: {e}") from None
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Config:
        # Reject typos like `radius = 25` instead of silently ignoring them.
        if unknown := sorted(data.keys() - _KEYS.keys()):
            raise ConfigError(f"unknown section [{unknown[0]}]")
        for section, allowed in _KEYS.items():
            if unknown := sorted(data.get(section, {}).keys() - allowed):
                raise ConfigError(f"unknown key [{section}] {unknown[0]}")

        if "search" not in data:
            raise ConfigError("[search] section is required")
        search = data["search"]
        filter_ = data.get("filter", {})

        keywords_match = _value(filter_, "filter", "keywords_match", str, "any")
        if keywords_match not in ("any", "all"):
            raise ConfigError(
                f'[filter] keywords_match must be "any" or "all", got {keywords_match!r}'
            )

        try:
            query = SearchQuery(
                search_term=_value(search, "search", "title", str),
                location=_value(search, "search", "location", str, None),
                distance_miles=_value(search, "search", "radius_miles", int, None),
                hours_old=_value(search, "search", "hours_old", int, 24),
                results_wanted=_value(search, "search", "results_wanted", int, 25),
            )
            job_filter = JobFilter(
                job_types=_str_list(filter_, "filter", "job_types"),
                keywords=_str_list(filter_, "filter", "keywords"),
                match_all=keywords_match == "all",
            )
        except ValueError as e:  # SearchQuery / JobFilter validation
            raise ConfigError(str(e)) from None
        return cls(query=query, job_filter=job_filter)
