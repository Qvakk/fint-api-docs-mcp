# Makefile for FINT API Docs MCP Server

.PHONY: install run dev test docker-build docker-run docker-compose-up docker-compose-down clean ingest help

install:
	pip install -r requirements.txt

run:
	python -m app.main

dev:
	uvicorn app.main:app --reload

test:
	python -m pytest

docker-build:
	docker build -t fint-api-docs-mcp .

docker-run:
	docker run -p 8014:8000 fint-api-docs-mcp

docker-compose-up:
	docker-compose up --build

docker-compose-down:
	docker-compose down

clean:
	rm -rf data/embeddings/*
	rm -rf data/docs/*
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

ingest:
	python scripts/ingest_docs.py

help:
	@echo "Available targets:"
	@echo "  install             Install Python dependencies"
	@echo "  run                 Run the server (production mode)"
	@echo "  dev                 Run with uvicorn (auto-reload)"
	@echo "  test                Run tests"
	@echo "  docker-build        Build Docker image"
	@echo "  docker-run          Run Docker container"
	@echo "  docker-compose-up   Start with Docker Compose"
	@echo "  docker-compose-down Stop Docker Compose"
	@echo "  clean               Clean up build artifacts"
	@echo "  ingest              Ingest documentation into vector store"
	@echo "  help                Show this help"
