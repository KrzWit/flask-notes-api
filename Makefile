.DEFAULT_GOAL := help
PY ?= .venv/bin/python
IMAGE ?= flask-notes-api:local
BASE_URL ?= http://localhost:8000

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## Create .venv and install dev dependencies
	python3 -m venv .venv
	$(PY) -m pip install -r requirements-dev.txt

run: ## Run the dev server with auto-reload on :5000
	$(PY) -m flask --app notes_api run --debug

lint: ## Lint and check formatting
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

format: ## Auto-fix lint issues and format code
	$(PY) -m ruff check --fix .
	$(PY) -m ruff format .

test: ## Run tests with coverage (fails under 90%)
	$(PY) -m pytest --cov --cov-report=term-missing

docker-build: ## Build the Docker image
	docker build -t $(IMAGE) .

up: ## Start the API with docker compose on :8000
	docker compose up --build -d

down: ## Stop docker compose
	docker compose down

api-test: ## Run the Postman collection with Newman against BASE_URL
	npx --yes newman run postman/flask-notes-api.postman_collection.json --env-var baseUrl=$(BASE_URL)

.PHONY: help install run lint format test docker-build up down api-test
