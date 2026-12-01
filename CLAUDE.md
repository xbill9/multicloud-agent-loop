# CLAUDE.md

## Commands

`make install STACK=gcp|aws|maf`, `make up STACK=...`, `make check`, `make topic TOPIC=...` (model calls), `make down`, `make smoke` (all three stacks,
no model calls), `make lint`, `make clean`. `run.sh` does the work; logs and pids are in `.run/`.

## Rules

- Agent code is copied from the three sibling rigs named in README.md. Keep edits small so it stays diffable;
  `gcp/` is excluded from lint for that reason.
- Host `python3` only: no Docker, no virtualenv. The Strands A2A 1.x build is installed with `--no-deps` because it
  pins `watchdog<7` and google-adk needs `watchdog>=7`; `aws/requirements.txt` lists its other requirements.
