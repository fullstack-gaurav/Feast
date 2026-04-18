.PHONY: help install data apply materialize train online push infra-up infra-down test lint clean

REPO := Orate_fs/feature_repo
VENV := .venv/bin

help:
	@echo "Orate Feast — available targets:"
	@echo "  make install       Install dependencies"
	@echo "  make data          Generate sample parquet datasets"
	@echo "  make apply         Register feature definitions (dev)"
	@echo "  make materialize   Materialize offline → online store"
	@echo "  make train         Build training dataset (historical features)"
	@echo "  make online        Fetch online features for inference"
	@echo "  make push          Push streaming velocity features"
	@echo "  make infra-up      Start Postgres + Redis (staging/prod local)"
	@echo "  make test          Run pytest suite"
	@echo "  make lint          Run ruff linter"

install:
	python3 -m venv .venv
	$(VENV)/pip install -e ".[dev]"

data:
	$(VENV)/python $(REPO)/scripts/generate_sample_data.py

apply:
	cd $(REPO) && $(VENV)/feast apply

apply-staging:
	cd $(REPO) && FEAST_FS_YAML_FILE_PATH=configs/staging/feature_store.yaml $(VENV)/feast apply

apply-production:
	cd $(REPO) && FEAST_FS_YAML_FILE_PATH=configs/production/feature_store.yaml $(VENV)/feast apply

materialize:
	$(VENV)/python $(REPO)/scripts/materialize.py

train:
	$(VENV)/python $(REPO)/scripts/historical_retrieval.py

online:
	$(VENV)/python $(REPO)/scripts/online_inference.py

push:
	$(VENV)/python $(REPO)/scripts/push_streaming_features.py

infra-up:
	docker compose up -d

infra-down:
	docker compose down

test: data apply materialize
	$(VENV)/pytest tests/ -v

lint:
	$(VENV)/ruff check Orate_fs/feature_repo/definitions tests/

clean:
	rm -rf $(REPO)/data/*.db $(REPO)/data/*.parquet .pytest_cache
