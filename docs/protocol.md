# Evaluation protocol v0.1

## Unit of evaluation
One attempt at one task from a clean fixture. Pin all available engine/SDK versions and the benchmark commit. Keep the evaluator and reference solutions outside the agent's writable scope. Score the submitted artifact, not a self-report. The public tasks are development tasks, not a contamination-resistant hidden test set; an agent with access to the repository may know the answers. For a blinded trial, provide just the task prompt and fixture and prevent access to reference/evaluator files. Document enforcement and any deviations. Do not call a developer's control run a blinded model evaluation.

## Model versus agent system
The benchmark tests the system that acts on the task. Record provider, advertised model/version, orchestration (e.g. ChatGPT Dot with computer tools), available tools, OS, network access, effort, time budget, and human intervention. Use "not exposed" if a model version is unavailable. Do not infer an underlying model, compare system scores as model-only capability, or report subscription cost as token spend. Record measured marginal spend or "unknown"; pricing estimates separately. Start with our own accessible system; future comparable runs should include at least one low-cost model and one other agent system, with matched task inputs, tools and budgets. No paid API runs are required for participation.

## Controls and metrics
- Positive control: known correct artifact must pass.
- Negative control: unchanged fixture/no output must fail unless the task explicitly asks no change.
- Fault control: deliberately wrong output must fail a meaningful check.
- Report per-check pass/fail and strict task success (all required checks pass). A missing or inconclusive evaluation is not a pass. Report engine errors separately from task failures.
- Report aggregate success only over the exact same set of tasks and attempts. Report denominator and failed/inconclusive counts. Small samples have high uncertainty; no broad rankings are implied.
- Measure elapsed wall time from receipt of task to submitted output, excluding environment setup; separately record setup/evaluator duration and human interventions. Record whether the candidate had access to source documentation, network, evaluator, or known answer.
- Optional visual review is separate from automatic success. Local editor checks are not headset/network validation. State whether any actual PC/Quest builds or headset runtime tests were performed.
- Repeated runs should use fresh fixture copies; retain exact output manifests/logs with hashes when practical.

## Reporting format
Use the JSON schema in `results/run.schema.json`. Report system configuration and provenance of scores; no secrets, private avatar/project paths, or personal information. An unrun case is explicitly marked `not_run`. If an evaluator is unavailable, mark the case inconclusive rather than guessing.

## Release discipline
Pin one release commit for each result. Keep upstream BlenderArena results separate; do not combine them with VRChat scores unless the exact upstream task and evaluator were run. Add held-out variants and real build/headset checks in future releases once verifiable.
