# Adding a new panel

1. Write a function returning an SVG string. For terminal-style panels use `generate.window(w, h, title, body, user)` and `generate.prompt(user, cmd, y)`.
2. Write it to `assets/<name>.svg` from a script's `main()`.
3. Reference it in `README.md` inside a centered `<p align="center">` block.
4. Add a test in `tests/` that parses the output with `xml.dom.minidom` so broken markup fails CI.
5. If the panel uses live data, make the fetch fail soft (return an empty list) so one API hiccup never stops the hourly update.
