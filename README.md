# multicloud-agent-loop

The researcher, judge and content builder from the course-creator loop, in three native frameworks side by side.
Everything runs on the `python3` you already have. No Docker, no virtualenv.

| Folder | Framework | Model | Copied from |
| --- | --- | --- | --- |
| `gcp/` | Google ADK 2.x | Gemini on Vertex AI | [multi-agent-loop](https://github.com/xbill9/multi-agent-loop) `codelab-complete/` @ `6c76cd8` |
| `aws/` | Strands Agents (A2A 1.x build, PR #3923) | Amazon Nova 2 Lite on Bedrock | [strands-bedrock-research-loop](https://github.com/xbill9/strands-bedrock-research-loop) @ `9710fa3` |
| `maf/` | Microsoft Agent Framework 1.26 | Phi-4-mini on Azure AI Foundry | [maf-azure-research-loop](https://github.com/xbill9/maf-azure-research-loop) @ `8774cfd` |

All three serve their agents over A2A 1.x.

## Use it

```bash
make install STACK=aws    # install that stack's packages into python3
make up STACK=aws         # researcher :8001, judge :8002, content builder :8003
make topic TOPIC=Curling  # run one topic through the loop and print the course
make down
make smoke                # start and check all three stacks, one after another
```

Copy `.env.example` to `.env` for the model settings. Sign in with `gcloud auth application-default login`,
`aws login` or `az login` for the stack you run. The stacks share ports 8001-8003, so one runs at a time;
the GCP stack also starts its orchestrator on 8004.

## What was copied

Only the agent code. The web apps, tests, deploy scripts and Dockerfiles stay in the source rigs.
`gcp/shared/adk_app.py` starts each GCP agent, as `python3 shared/adk_app.py --a2a agents/<name>`.
