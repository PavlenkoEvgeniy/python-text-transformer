.PHONY: help install-dev test run icon pyinstaller clean

help:
	@echo "Text Transformer Pro - Build Commands"
	@echo ""
	@echo "  make install-dev  - Install the package in development mode with test deps"
	@echo "  make test         - Run the test suite with coverage"
	@echo "  make run          - Run the application from source"
	@echo "  make icon         - Regenerate PNG, ICO and ICNS assets"
	@echo "  make pyinstaller  - Build a standalone executable for this platform"
	@echo "  make clean        - Clean build artifacts"

install-dev:
	pip install -e ".[dev]"

test:
	python -m pytest -v

run:
	PYTHONPATH=src python main.py

icon:
	python tools/generate_icon.py

pyinstaller:
	@case "$$(uname -s)" in \
		Darwin) icon=assets/icon.icns ;; \
		MINGW*|MSYS*|CYGWIN*) icon=assets/icon.ico ;; \
		*) icon=assets/icon.png ;; \
	esac; \
	PYTHONPATH=src pyinstaller --onefile --windowed \
		--icon=$$icon \
		--collect-data=text_transformer \
		--name TextTransformer main.py

clean:
	rm -rf build dist *.spec
	rm -rf .pytest_cache .coverage htmlcov .ruff_cache .mypy_cache
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
