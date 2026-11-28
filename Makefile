.PHONY: install format lint typecheck test check

install:
	uv sync

format:
	uv run ruff format .
	uv run ruff check --fix .

lint:
	uv run ruff check .
	uv run ruff format --check .

typecheck:
	uv run mypy app tests

test:
	uv run pytest tests/unit tests/integration

# A separate, fresh stack on other ports, removed afterwards (dev data is untouched)
SYSTEM = API_PORT=8001 DB_PORT=5433 docker compose -p search-api-system

test-system:
	$(SYSTEM) up --build -d
	SYSTEM_TEST_URL=http://localhost:8001 uv run pytest tests/system; status=$$?; \
	$(SYSTEM) down -v; exit $$status

check: lint typecheck test
