# multicloud-agent-loop

The researcher, judge and content builder from the course-creator loop, in their three native
frameworks side by side. Each folder is copied from its sibling rig at the commit listed below.

| Folder | Framework | Cloud and model | Source |
| --- | --- | --- | --- |
| `gcp/` | Google ADK 2.x, A2A 1.x | Vertex AI, `gemini-3-flash-preview` | [multi-agent-loop](https://github.com/xbill9/multi-agent-loop) `codelab-complete/` @ `6c76cd8` |
| `aws/` | Strands Agents (PR #3923 build), A2A 1.x | Amazon Bedrock, Nova 2 Lite | [strands-bedrock-research-loop](https://github.com/xbill9/strands-bedrock-research-loop) @ `9710fa3` |
| `maf/` | Microsoft Agent Framework 1.26, A2A 1.x | Azure AI Foundry, Phi-4-mini | [maf-azure-research-loop](https://github.com/xbill9/maf-azure-research-loop) @ `8774cfd` |

What was copied:

- `gcp/`: `agents/` and `shared/`. `adk_app.py` and `a2a_utils.py` in each agent are symlinks into `shared/`.
- `aws/`: `agents/`, `base/Dockerfile` (the Strands base image) and the root `Dockerfile`.
- `maf/`: `agents/` and the root `Dockerfile`, the only place its dependencies are listed.

The `aws/` and `maf/` Dockerfiles drop the `COPY app` and `COPY tests` lines, since the web apps,
tests and infra scripts stay in the source rigs.

## Ports

All three use researcher 8001, judge 8002, content builder 8003 by default. Run one stack at a
time, or move a stack with `PORT` (MAF) or the `*_URL` variables the orchestrators read.
