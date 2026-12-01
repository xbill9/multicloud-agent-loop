#!/usr/bin/env bash
# Non-blank, non-comment Python lines per stack, split into agents / orchestrator / serving and auth.
cd "$(dirname "$0")/../.."
n() { cat "$@" | grep -cvE '^\s*(#|$)'; }
printf '%-4s %7s %13s %18s\n' stack agents orchestrator "serving+auth"
printf '%-4s %7s %13s %18s\n' gcp "$(n gcp/agents/{researcher,judge,content_builder}/agent.py)" "$(n gcp/agents/orchestrator/agent.py)" "$(n gcp/shared/*.py gcp/agents/orchestrator/authenticated_httpx.py)"
printf '%-4s %7s %13s %18s\n' aws "$(n aws/agents/{researcher,judge,content_builder}.py)" "$(n aws/agents/orchestrator.py)" "$(n aws/agents/{common,sigv4}.py)"
printf '%-4s %7s %13s %18s\n' maf "$(n maf/agents/{researcher,judge,content_builder}.py)" "$(n maf/agents/orchestrator.py)" "$(n maf/agents/common.py)"
