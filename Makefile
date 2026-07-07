.PHONY: install dev lint format test run clean

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements.txt -e ".[dev]"

lint:
	flake8 . --max-line-length=100 --exclude=__pycache__,venv
	mypy . --ignore-missing-imports

format:
	black . --line-length=100
	isort . --profile=black

test:
	pytest tests/ -v

run:
	python run.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info/

help:
	@echo "Available commands:"
	@echo "  make install  - Install dependencies"
	@echo "  make dev      - Install dev dependencies"
	@echo "  make lint     - Run linters"
	@echo "  make format   - Format code"
	@echo "  make test     - Run tests"
	@echo "  make run      - Run the bot"
	@echo "  make clean    - Clean up"
