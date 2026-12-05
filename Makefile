PYTHON ?= python

.PHONY: run test benchmark clean
run:
	PYTHONPATH=src $(PYTHON) -m voiceguard.cli audit --input data/sample_events.jsonl --json-out reports/audit.json --html-out reports/audit.html --workers 4

test:
	PYTHONPATH=src $(PYTHON) -m pytest -q

benchmark:
	PYTHONPATH=src $(PYTHON) -m voiceguard.cli benchmark --sessions 10000 --events-per-session 8 --workers 4

clean:
	rm -f reports/audit.json reports/audit.html reports/benchmark.json
