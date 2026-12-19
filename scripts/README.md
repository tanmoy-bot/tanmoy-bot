# scripts

| Script | Output | Runs in CI | Needs network |
| --- | --- | --- | --- |
| `run.py` | `stats.svg`, `contributions.svg`, `projects.svg` (via `generate.py`) | hourly | yes (public GitHub data) |
| `showcase.py` | `showcase.svg`, `activity.svg` | hourly | activity panel only |
| `rover.py` | `rover.svg` | no, run by hand | no |
| `generate.py` | library used by `run.py` and `showcase.py`; `--demo` uses random data | n/a | optional |

All scripts write into `../assets/` or `./assets/` relative to the repo root.

```bash
python scripts/rover.py        # regenerate the rover scene
python scripts/showcase.py     # regenerate showcase + activity
GH_USER=tanmoy-bot python scripts/run.py
```
