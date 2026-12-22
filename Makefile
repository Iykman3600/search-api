.PHONY: install add upgrade lock format lint typecheck test test-system check up up-llm down seed backfill evaluate

install:
	uv sync

# make add pkg=redis
add:
	uv add $(pkg)
	$(MAKE) lock

# make upgrade pkg=fastapi | make upgrade pkg="fastapi sqlalchemy" | make upgrade (all)
upgrade:
	uv lock $(if $(pkg),$(addprefix --upgrade-package ,$(pkg)),--upgrade)
	uv sync
	$(MAKE) lock

# Rebuild uv.lock from pyproject.toml, then write requirements.txt from it
lock:
	uv lock
	uv export --frozen --no-dev --no-hashes --no-annotate --no-emit-project -o requirements.txt

format:
	uv run ruff format .
	uv run ruff check --fix .

lint:
	uv run ruff check .
	uv run ruff format --check .

typecheck:
	uv run mypy app tests scripts

test:
	uv run pytest tests/unit tests/integration

# A separate, fresh stack on other ports, removed afterwards (dev data is untouched)
SYSTEM = API_PORT=8001 DB_PORT=5433 docker compose -p search-api-system

test-system:
	$(SYSTEM) up --build -d
	SYSTEM_TEST_URL=http://localhost:8001 uv run pytest tests/system; status=$$?; \
	$(SYSTEM) down -v; exit $$status

check: lint typecheck test

up:
	docker compose up --build -d

# Also start a local language model for POST /answers, and download it on the first run
LLM_MODEL ?= llama3.2:3b

up-llm:
	docker compose --profile llm up --build -d --wait
	docker compose exec ollama ollama pull $(LLM_MODEL)

down:
	docker compose --profile llm down

seed:
	docker compose exec search-api python -m scripts.seed

backfill:
	docker compose exec search-api python -m scripts.backfill_chunks

evaluate:
	docker compose exec search-api python -m scripts.evaluate_answers
