# Results

Unity: no agent scores or runtime control verdicts. See [validation status](../unity/VALIDATION.md).

## First pilot: December 29, 2026

| Task | System/condition | Checks | Strict task result |
| --- | --- | ---: | --- |
| B01 | ChatGPT Dot (delegated candidate agent, model version not exposed) | 22/22 | Pass |
| B01 | Authored positive control | 22/22 | Pass |
| B01 | Unchanged fixture export control | 15/22 | Fail |
| B01 | Incorrect bone weights and leaked guide | 17/22 | Fail |

[Machine-readable results](2026-12-29/) include exact benchmark revision, checks and diagnostics. The candidate had only the prompt and fixture by instruction (not sandbox enforced), used PowerShell and Blender 4.0.2 via background Python API on Windows, completed one attempt within the six-minute budget and required no human interventions. No paid API call or purchase was initiated. Exact model version and marginal cost are unknown; estimated elapsed time was under one minute (not independently measured). This is one system-level trial, not a model leaderboard. The three controls are not agent scores.

Record additional runs using [run.schema.json](run.schema.json) and the [evaluation protocol](../docs/protocol.md). Use exact task IDs and the benchmark revision. Submit logs/results without identities, secrets, private project data, or production avatar files.

An agent system such as ChatGPT Dot may not expose its exact model version. Record that as "not exposed", and record the agent interface and available tools. Control results are not model scores.