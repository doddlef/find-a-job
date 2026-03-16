SHELL := /bin/bash

.PHONY: setup setup-backend setup-frontend db-up db-down migrate dev-backend dev-frontend test-backend lint-frontend build-frontend test-frontend test clean

setup: setup-backend setup-frontend

setup-backend:
	python3 -m venv .venv
	source .venv/bin/activate && python -m pip install --upgrade pip
	source .venv/bin/activate && pip install -r requirements.txt

setup-frontend:
	npm install --prefix frontend

db-up:
	docker compose up -d postgres

db-down:
	docker compose down

migrate:
	source .venv/bin/activate && alembic upgrade head

dev-backend:
	source .venv/bin/activate && uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload

dev-frontend:
	npm run --prefix frontend dev

test-backend:
	source .venv/bin/activate && pytest -q

lint-frontend:
	npm run --prefix frontend lint

build-frontend:
	npm run --prefix frontend build

test-frontend: lint-frontend build-frontend

test: test-backend test-frontend

clean:
	rm -rf .pytest_cache frontend/node_modules/.vite
