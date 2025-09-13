.PHONY: dev
dev:
	source .venv/bin/activate && uvicorn src.app:app --reload

# only for DEV
.PHONY: reset-db-migrations
reset-db-migrations:
	rm database.db || true
	rm -rf alembic/versions/*.py || true
	alembic revision --autogenerate -m "Initial setup"
	alembic upgrade head

# only for DEV
.PHONY: seed-db
seed-db:
	curl -X POST "http://localhost:8000/seed"
