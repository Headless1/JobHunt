# JobHunt

Daily job search (LinkedIn, Indeed via JobSpy) → filter and score → Telegram message per job
with a button → Claude Code (`claude -p`) writes a tailored cover letter and CV.

## Layout

| Path            | What                                                        |
|-----------------|-------------------------------------------------------------|
| `src/jobhunt/`  | Application code                                            |
| `tests/`        | Tests (pytest)                                              |
| `profile/`      | Your Markdown context files for Claude (CV, experience, …) — not committed |
| `data/`         | SQLite database — not committed                             |
| `applications/` | Generated cover letters and CVs — not committed             |
| `.env`          | Secrets (copy from `.env.example`) — not committed          |

## Setup

```bash
uv sync               # create .venv and install dependencies
cp .env.example .env  # then fill in the values
```

## Dev commands

```bash
uv run pytest         # tests
uv run ruff check .   # lint
uv run ruff format .  # format
```
