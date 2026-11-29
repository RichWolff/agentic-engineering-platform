.PHONY: bootstrap dev lint typecheck test test-integration test-e2e eval security docs verify build migrate smoke clean
bootstrap:
	uv python install 3.14
	uv sync --locked --all-groups
dev:
	uv run uvicorn app.main:app --reload --port 8767
lint:
	uv run ruff check .
	uv run black --check .
typecheck:
	uv run mypy
test:
	uv run pytest -m 'not container and not postgresql' --cov=app --cov-report=term-missing
test-integration:
	uv run pytest -m 'integration or container or postgresql' --no-cov
test-e2e:
	uv run pytest -m e2e --no-cov
eval:
	uv run python -m evals
security:
	uv run pip-audit --local --skip-editable
	uv run bandit -r app deploy -q -ll
docs:
	SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
verify: lint typecheck test eval docs smoke
build:
	uv build
migrate:
	uv run agentctl migrate --state-root "$(STATE_ROOT)"
smoke:
	uv run python scripts/smoke_service.py
clean:
	uv run python -c "from pathlib import Path; import shutil; [shutil.rmtree(p) for p in [Path('docs/_build'), Path('docs/folder-guides'), Path('.pytest_cache'), Path('.mypy_cache'), Path('.ruff_cache')] if p.exists()]"
