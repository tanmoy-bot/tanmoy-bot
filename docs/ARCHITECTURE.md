# How this profile works

```
README.md  -->  assets/*.svg  <--  scripts/*.py  <--  .github/workflows/update.yml (hourly)
```

- The README is only images and badges. All content lives in SVGs under `assets/`.
- **Hand-made:** `hero`, `achievements`, `skills`, `footer`.
- **Generated, static:** `rover` (`rover.py`), `showcase` (`showcase.py`).
- **Generated, live:** `stats`, `contributions`, `projects` (`run.py` + `generate.py`) and `activity` (`showcase.py`).
- `run.py` replaces `generate.fetch` with a version that reads public data only, so no personal token is needed. It scrapes the public contributions page and uses the REST API for repos.
- The workflow commits to `main` only when an SVG actually changed.
