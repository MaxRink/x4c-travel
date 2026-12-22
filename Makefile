.PHONY: check verify fixtures optical-test sources

check:
	python3 scripts/check.py
	python3 scripts/verify_offline.py

verify:
	python3 scripts/verify_offline.py
	python3 tools/check_sources.py

fixtures:
	PYTHONPATH=src python3 tools/make_fixtures.py

optical-test:
	PYTHONPATH=src python3 -m unittest tests.test_frame -v

sources:
	python3 tools/check_sources.py
