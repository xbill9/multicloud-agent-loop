#!/usr/bin/env bash
# Run one stack's agents on this machine with the active python3.
#   ./run.sh up <gcp|aws|maf>   start researcher 8001, judge 8002, content builder 8003 (gcp: orchestrator 8004)
#   ./run.sh check              fetch each running agent's A2A card
#   ./run.sh topic <topic>      run one topic through the running stack's orchestrator and print the course
#   ./run.sh down               stop whatever is running
# Logs and pids go to .run/.
set -euo pipefail
cd "$(dirname "$0")"
RUN=.run
mkdir -p "$RUN"
[ -f .env ] && set -a && . ./.env && set +a
AGENTS=(researcher judge content_builder)
PORTS=(8001 8002 8003)

start() {  # name, dir, command...
  local name=$1 dir=$2; shift 2
  (cd "$dir" && exec "$@") > "$RUN/$name.log" 2>&1 &
  echo $! > "$RUN/$name.pid"
}

down() {  # stop and wait, so the next stack can take the ports
  local pids=()
  for f in "$RUN"/*.pid; do
    [ -e "$f" ] && { pids+=("$(cat "$f")"); rm -f "$f"; }
  done
  [ ${#pids[@]} -gt 0 ] && kill "${pids[@]}" 2>/dev/null || true
  for p in "${pids[@]}"; do while kill -0 "$p" 2>/dev/null; do sleep 0.2; done; done
  rm -f "$RUN/stack"
}

up() {
  local stack=$1
  down
  for i in 0 1 2; do
    local n=${AGENTS[$i]} p=${PORTS[$i]}
    case $stack in
      gcp) start "$n" gcp python3 shared/adk_app.py --host 0.0.0.0 --port "$p" --a2a "agents/$n" ;;
      aws) start "$n" aws/agents python3 "$n.py" ;;
      maf) PUBLIC_URL=http://localhost:$p/ start "$n" maf/agents python3 "$n.py" ;;
      *) echo "usage: $0 up <gcp|aws|maf>" >&2; exit 2 ;;
    esac
  done
  if [ "$stack" = gcp ]; then
    local card=http://localhost:800%d/a2a/agent/.well-known/agent-card.json
    RESEARCHER_AGENT_CARD_URL=$(printf "$card" 1) JUDGE_AGENT_CARD_URL=$(printf "$card" 2) \
      CONTENT_BUILDER_AGENT_CARD_URL=$(printf "$card" 3) \
      start orchestrator gcp python3 shared/adk_app.py --host 0.0.0.0 --port 8004 agents/orchestrator
  fi
  echo "$stack" > "$RUN/stack"
  check
}

check() {
  local stack card ok=0
  stack=$(cat "$RUN/stack" 2>/dev/null) || { echo "nothing running" >&2; exit 1; }
  [ "$stack" = gcp ] && card=/a2a/agent/.well-known/agent-card.json || card=/.well-known/agent-card.json
  for i in 0 1 2; do
    local n=${AGENTS[$i]} u=http://localhost:${PORTS[$i]}$card
    for _ in $(seq 60); do curl -sf -o /dev/null "$u" && break; sleep 1; done
    if curl -sf -o /dev/null "$u"; then echo "$stack $n UP   $u"
    else echo "$stack $n DOWN (see $RUN/$n.log)"; ok=1; fi
  done
  if [ "$stack" = gcp ]; then
    for _ in $(seq 60); do curl -sf -o /dev/null http://localhost:8004/list-apps && break; sleep 1; done
    if curl -sf -o /dev/null http://localhost:8004/list-apps; then echo "gcp orchestrator UP   http://localhost:8004"
    else echo "gcp orchestrator DOWN (see $RUN/orchestrator.log)"; ok=1; fi
  fi
  return $ok
}

topic() {
  local stack
  stack=$(cat "$RUN/stack" 2>/dev/null) || { echo "nothing running: make up STACK=..." >&2; exit 1; }
  case $stack in
    gcp) python3 gcp/topic.py "$@" ;;
    *) (cd "$stack/agents" && python3 orchestrator.py "$@") ;;
  esac
}

case ${1:-} in
  up) up "${2:-}" ;;
  topic) shift; topic "${@:-Curling}" ;;
  check) check ;;
  down) down ;;
  *) sed -n 2,7p "$0"; exit 2 ;;
esac
