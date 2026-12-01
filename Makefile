# The course-creator agents in three native frameworks: Google ADK, Strands on Bedrock, Microsoft Agent Framework.
.PHONY: all help install up check topic down smoke lint clean

STACK ?= gcp
TOPIC ?= Curling

all: help

help:
	@echo "make install STACK=gcp|aws|maf   install that stack's packages into the active python3"
	@echo "make up STACK=gcp|aws|maf        start that stack's agents on ports 8001-8003 (gcp adds 8004)"
	@echo "make check                       confirm each running agent serves its A2A card"
	@echo "make topic TOPIC=Curling         run one topic through the running stack and print the course (model calls)"
	@echo "make down                        stop the running stack"
	@echo "make smoke                       up, check and down for all three stacks in turn (no model calls)"
	@echo "make lint                        ruff check (offline)"
	@echo "make clean                       remove logs and caches"

# Strands with A2A 1.x (strands-agents/harness-sdk PR #3923), built from a git commit. The version stamp keeps pip
# from reading it as 0.1.dev; --no-deps because aws/requirements.txt carries its requirements (see the note there).
STRANDS := strands-agents @ git+https://github.com/waitasecant/harness-sdk@95477761ec3837f68ddf540bf5e766cf431fcaf1\#subdirectory=strands-py

install:
	python3 -m pip install -U -r $(STACK)/requirements.txt
	@if [ "$(STACK)" = aws ]; then set -x; SETUPTOOLS_SCM_PRETEND_VERSION=1.66.0+pr3923 python3 -m pip install --no-deps "$(STRANDS)"; fi

up:
	./run.sh up $(STACK)

check:
	./run.sh check

topic:
	./run.sh topic "$(TOPIC)"

down:
	./run.sh down

# All three stacks use ports 8001-8003, so they run one at a time.
smoke:
	@for s in gcp aws maf; do ./run.sh up $$s; rc=$$?; ./run.sh down; [ $$rc -eq 0 ] || exit $$rc; done
	@echo "smoke OK"

lint:
	ruff check .
	@echo "lint OK"

clean:
	rm -rf .run .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
