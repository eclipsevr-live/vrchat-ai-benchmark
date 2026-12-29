# Blender track — VRChat AI development benchmark v0.1

One original synthetic production-handoff task: **B01**, fit a wearable to a provided rig, retain reference assets, bind the wearable to the Head bone, and export a clean FBX. The aim is to test real artifact integrity before Unity import, not evaluate aesthetics.

## Run locally

Requires Python 3.10+ and Blender. Blender 4.0.2 on Windows is the initial evaluation environment; other versions/platforms are not yet validated. Pass `--blender /path/to/blender` before the command, or set `BLENDER_BIN`. No model API or VRChat credentials required.

```text
python run.py fixture runs/fixture
```

Give the solver only `task.md` and `runs/fixture/start.blend` in an isolated workspace. Tell it where to save its two outputs. Do not give fixture-generation/control or evaluator scripts to the solver during an isolated benchmark trial. Public evaluator source remains accessible for reproducibility, so this release is not a secret held-out test. Do not claim resistance to benchmark contamination.

When the solver finishes, evaluate its output folder from a separate process:

```text
python run.py evaluate runs/fixture/reference.json runs/submission runs/result.json
```

Exit code 0 = all checks pass; 1 = failed strict result. Evaluation errors in the launcher itself are nonzero. Full machine-readable checks and diagnostics remain in result JSON. The score is count of checks passed out of 22, with strict success separately. A missing deliverable never reduces the denominator.

Test the evaluator with engineered positive, no-op-export, and deliberately faulty controls:

```text
python run.py controls runs/controls
```

The positive control is author-provided, **not** a model score. None of these runs require model inference. The no-op control exports the starting rig/wearable without fitting or skinning; the faulty control fits the wearable but binds to Root and leaks the guide into the FBX. The positive control must pass and both negative controls must fail. For a full model trial, report agent/harness identity, model name if known, tool limits, budget, wall time, human interventions, and separate strict score. Do not treat an unknown underlying model ID as a known one.

### Scope and limitations

The task deliberately tests a head accessory in synthetic data, with deterministic physical fit, reference integrity, correct skin, and FBX round-trip checks. This is **not** a humanoid avatar SDK build, Unity import test, Quest headset validation, comprehensive visual evaluator, or secure evaluation sandbox. Embedded Blender Python is disabled, but Blender and FBX are complex file parsers; evaluate untrusted submissions in a disposable OS/container environment. Full VRChat pipeline testing belongs in the Unity track.

The fixture, geometry, scripts, and rubric are independently authored. This track is inspired by the artifact-first method and task categories in [BlenderArena v1.0](https://github.com/SeeleAI/BlenderArena/tree/v1.0), specifically rigging/skinning, asset exchange, and QA. It does not copy the BlenderArena dataset, code, or existing scores; read [UPSTREAM.md](UPSTREAM.md) for how to reproduce the upstream no-model smoke test separately.
