# Makefile for BRI Chatbot Service Testing

.PHONY: help test test-all test-unit test-integration test-coverage clean install

# Default target
help:
	@echo "BRI Chatbot Service - Test Commands"
	@echo "===================================="
	@echo ""
	@echo "Available targets:"
	@echo "  make install         - Install dependencies"
	@echo "  make test            - Run all tests"
	@echo "  make test-unit       - Run unit tests only"
	@echo "  make test-guardrails - Run guardrails tests"
	@echo "  make test-database   - Run database tests"
	@echo "  make test-bot        - Run bot tests"
	@echo "  make test-api        - Run API tests"
	@echo "  make test-coverage   - Run tests with coverage report"
	@echo "  make test-verbose    - Run tests with verbose output"
	@echo "  make test-quiet      - Run tests with minimal output"
	@echo "  make clean           - Clean test artifacts"
	@echo "  make lint            - Run code linting"
	@echo ""

# Install dependencies
install:
	pip install -r requirements.txt

# Run all tests
test:
	python run_tests.py

# Run all tests (alias)
test-all: test

# Run unit tests
test-unit:
	python -m unittest discover tests -p "test_*.py"

# Run specific test modules
test-guardrails:
	python run_tests.py --module test_guardrails

test-database:
	python run_tests.py --module test_database

test-llm:
	python run_tests.py --module test_llm_client

test-bot:
	python run_tests.py --module test_bot

test-api:
	python run_tests.py --module test_api_routes

test-prompts:
	python run_tests.py --module test_prompts

test-main:
	python run_tests.py --module test_main

# Run tests with different verbosity levels
test-verbose:
	python run_tests.py --verbosity 2

test-quiet:
	python run_tests.py --verbosity 0

# Run tests with coverage
test-coverage:
	coverage run -m unittest discover tests
	coverage report
	coverage html
	@echo ""
	@echo "Coverage report generated in htmlcov/index.html"

# Run tests with pytest
test-pytest:
	pytest tests/ -v

# Run specific test with pytest
test-pytest-module:
	pytest tests/$(MODULE).py -v

# Clean test artifacts
clean:
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf __pycache__
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.coverage" -delete

# Lint code
lint:
	flake8 app/ tests/ --max-line-length=120
	pylint app/ tests/ --max-line-length=120 || true

# Format code
format:
	black app/ tests/ --line-length=120
	isort app/ tests/

# Run tests in watch mode (requires pytest-watch)
test-watch:
	ptw tests/ -- -v

# Run tests with specific marker (requires pytest)
test-marker:
	pytest -m $(MARKER) -v

# Generate test report
test-report:
	python run_tests.py --verbosity 2 > test_report.txt
	@echo "Test report saved to test_report.txt"

# Quick test (fast tests only)
test-quick:
	pytest tests/ -v -m "not slow"

# Docker test commands
docker-test:
	docker-compose run --rm app python run_tests.py

docker-test-coverage:
	docker-compose run --rm app coverage run -m unittest discover tests
	docker-compose run --rm app coverage report