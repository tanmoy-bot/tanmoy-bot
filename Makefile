.PHONY: test lint rover showcase demo

test:
	python -m pytest -q

lint:
	ruff check scripts tests

rover:
	python scripts/rover.py

showcase:
	GH_USER=tanmoy-bot python scripts/showcase.py

demo:
	python scripts/generate.py --demo
