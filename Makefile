.PHONY: test maturity control-plane package clean

test:
	python scripts/run_tests.py

maturity:
	python -m acadiar.runtime.maturity_cli

control-plane:
	python -m acadiar.runtime.control_plane --fixture toy_repo_claim

package:
	cd .. && zip -qr acadiar_release.zip acadiar -x 'acadiar/.git/*' 'acadiar/.evidence/*' 'acadiar/**/__pycache__/*'

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -f tests/test_demo_reversal_regression.py
