# ===============================
# UTree Backend Makefile
# ===============================

# Default target
.DEFAULT_GOAL := help

# ----------------------------------
# Environment
# ----------------------------------
PROJECT_NAME := backend
DOCKER_COMPOSE := docker compose

# ----------------------------------
# Commands
# ----------------------------------

help:
	@echo "Available commands:"
	@echo "  make build       → Build Docker images"
	@echo "  make up          → Start containers (attached)"
	@echo "  make up-detach   → Start containers in background"
	@echo "  make down        → Stop and remove containers"
	@echo "  make clean       → Remove containers, volumes, and images"
	@echo "  make logs        → View live logs from Flask and Celery"
	@echo "  make bash-api    → Open shell in Flask container"
	@echo "  make bash-worker → Open shell in Celery container"
	@echo "  make test-api    → Test HRLDAS endpoint with curl"

# ----------------------------------
# Core lifecycle commands
# ----------------------------------

build:
	$(DOCKER_COMPOSE) build --no-cache

up:
	$(DOCKER_COMPOSE) up

up-detach:
	$(DOCKER_COMPOSE) up -d

down:
	$(DOCKER_COMPOSE) down --remove-orphans

clean:
	$(DOCKER_COMPOSE) down --volumes --remove-orphans
	docker image prune -f
	docker system prune -f

logs:
	$(DOCKER_COMPOSE) logs -f flask_api celery_worker

# ----------------------------------
# Utilities
# ----------------------------------

bash-api:
	$(DOCKER_COMPOSE) exec flask_api bash

bash-worker:
	$(DOCKER_COMPOSE) exec celery_worker bash

test-api:
	curl -X POST http://localhost:8000/api/v1/hrldas/run \
		-H "Content-Type: application/json" \
		-d '{"domain":"chicago","start_date":"2018-06-23","end_date":"2018-06-24"}'
