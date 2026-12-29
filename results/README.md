# Results

Unity's editor control suite is now validated. See [validation status](../unity/VALIDATION.md).

## First pilot: December 29, 2026

| Task | System/condition | Checks | Strict task result |
| --- | --- | ---: | --- |
| B01 | ChatGPT Dot (delegated candidate agent, model version not exposed) | 22/22 | Pass |
| B01 | Authored positive control | 22/22 | Pass |
| B01 | Unchanged fixture export control | 15/22 | Fail |
| B01 | Incorrect bone weights and leaked guide | 17/22 | Fail |
| U01-attach | Authored positive control | 6/6 | Pass |
| U01-attach | Unchanged / defective controls | 2/6 / 5/6 | Fail / Fail |
| U02-expression-toggle | ChatGPT Dot (delegated candidate agent, model version not exposed) | 9/9 | Pass |
| U02-expression-toggle | Authored positive control | 9/9 | Pass |
| U02-expression-toggle | Unchanged / defective controls | 4/9 / 7/9 | Fail / Fail |
| U03-cross-platform-repair | Authored positive control | 21/21 | Pass |
| U03-cross-platform-repair | Unchanged / defective controls | 16/21 / 17/21 | Fail / Fail |

[Machine-readable results](2026-12-29/) include exact benchmark revision, checks and diagnostics. The candidate had only the prompt and fixture by instruction (not sandbox enforced), used PowerShell and Blender 4.0.2 via background Python API on Windows, completed one attempt within the six-minute budget and required no human interventions. No paid API call or purchase was initiated. Exact model version and marginal cost are unknown; estimated elapsed time was under one minute (not independently measured). This is the Blender system-level trial, not a model leaderboard. The authored controls are not agent scores. The nine Unity controls ran in a real, fresh Unity 2022.3.22f1 Editor with VRChat SDK 3.10.5, completing in 74.9 seconds including first import. This measures fixed editor/asset integration checks, not actual platform bundles or in-client behavior.

The independent Unity U02 attempt used an isolated starter project and task prompt by instruction, PowerShell and Python standard-library edits, and licensed Unity batch Editor verification. It completed within an eight-minute budget with zero human interventions (candidate-estimated 2m45s; exact latency not independently measured). A separate trusted project imported only submitted declarative assets, scored 9/9 and took 63.5 seconds for evaluator import/run (not candidate latency). No paid API call or purchase, no live upload. U01 and U03 have authored controls only, not agent scores. The results cannot establish a cross-model ranking or broad capability.

Record additional runs using [run.schema.json](run.schema.json) and the [evaluation protocol](../docs/protocol.md). Use exact task IDs and the benchmark revision. Submit logs/results without identities, secrets, private project data, or production avatar files.

An agent system such as ChatGPT Dot may not expose its exact model version. Record that as "not exposed", and record the agent interface and available tools. Control results are not model scores.