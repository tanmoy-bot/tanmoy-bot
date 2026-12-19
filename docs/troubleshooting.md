# Troubleshooting

**Workflow fails with "Could not read the contribution calendar from GitHub"**
GitHub changed the HTML of `github.com/users/<user>/contributions`. `calendar()` in `scripts/run.py` parses it with regexes and needs updating.

**Stats look low**
Only public contributions are counted, and languages come from the 30 most recently pushed non-fork repos.

**Activity panel says "No recent public pushes"**
The events API returned nothing or the request failed (the log line `activity fetch failed` shows why). The panel is regenerated on the next hourly run.

**README image shows a broken icon**
The SVG has not been generated yet. Run the *Update profile SVGs* workflow manually from the Actions tab.
