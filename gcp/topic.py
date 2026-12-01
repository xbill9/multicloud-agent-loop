"""Send one topic to the running GCP orchestrator (ADK server on :8004) and print the course.

Usage: python3 gcp/topic.py <topic>. The aws and maf orchestrators take a topic on the command line themselves.
"""

import sys
import uuid

import httpx

SERVER = "http://localhost:8004"


def main(topic: str) -> None:
    with httpx.Client(base_url=SERVER, timeout=900) as client:
        app = client.get("/list-apps").json()[0]
        user = "topic-cli"
        session = client.post(f"/apps/{app}/users/{user}/sessions").json()["id"]
        events = client.post(
            "/run",
            json={
                "app_name": app,
                "user_id": user,
                "session_id": session,
                "new_message": {"role": "user", "parts": [{"text": topic}]},
                "invocation_id": str(uuid.uuid4()),
            },
        ).json()
    # The orchestrator reports each remote agent's reply twice, as identical events; print each once.
    seen, rounds = set(), 0
    for event in events:
        texts = [p["text"] for p in (event.get("content") or {}).get("parts", []) if p.get("text")]
        key = (event.get("author"), "\n".join(texts))
        if not texts or key in seen:
            continue
        seen.add(key)
        label = key[0]
        if label == "judge":
            rounds += 1
            label = f"judge round={rounds}"
        print(f"--- {label}")
        print(key[1])


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Curling")
