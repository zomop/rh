.PHONY: test verify doctor check

test:
	python3 -m unittest discover -s tests -v

verify:
	python3 src/activity_tracker.py verify

doctor:
	python3 src/activity_tracker.py doctor

check: verify test
