# VRChat AI Benchmark - Unity track (v0.1 editor-validated pilot)

**Status: all nine authored runtime controls behaved as expected in the pinned Unity Editor: three positive passes and six negative/fault failures. See [VALIDATION.md](VALIDATION.md) and [results](../results/README.md).**

This is an original, small **VRChat-specific editor integration pilot**, designed from a real PC/Quest avatar production workflow. It complements BlenderArena rather than claiming to reproduce it. The Unity track uses the pinned Unity 2022.3.22f1 Editor and actual VRChat Avatars SDK 3.10.5. All fixtures are generated from original primitive geometry and explicit SDK configuration; no commercial avatars or store products are included.

## Tasks

| ID | Capability | Checks |
| --- | --- | --- |
| U01-attach | Scaled/rotated head accessory fitting and hierarchy preservation | Prefab import, transforms, mesh/material, regression checks |
| U02-expression-toggle | VRChat parameters, menu, FX controller and independent toggles | Schema, exact transitions/curve bindings, sampled clip effects and preservation |
| U03-cross-platform-repair | Preserve working PC content and repair Quest avatar SDK schema, shader and animation | Both profiles, material profile, parameter matching, functional clips |

This version scores discrete integration behaviors using deterministic checks in a real Unity Editor, **not** a VRChat client login, SDK upload, complete humanoid validation, Android/Windows bundle production, physical Quest hardware, performance rating, network replication or subjective appearance. The synthetic descriptor-bearing rigs are deliberately not claimed to be deployable humanoid avatars. PC/Quest here means a constrained *asset profile* and expression parity check. Future tasks should add humanoid and offline build validation, AudioLink, rigging and actual client tests separately. No cost or latency leaderboard claim is made by the controls.

## Reproduce locally

Run instructions target Windows. Requirements: Python 3.10+, a working licensed Unity Editor 2022.3.22f1, a Unity-authenticated local machine, internet access on first package restore, and available disk for imported Unity projects. Install Unity through official Unity Hub if not present. The SDK archive downloads are pinned and verified against the official [VPM index](https://vrchat.github.io/packages/index.json). SDK files are not redistributed in this repository. Unity package restore may require additional official registry traffic.

Run from this directory. Use a fresh output directory OUTSIDE the repository each time. The exact absolute paths below are examples; use your own.

```powershell
$EDITOR = "C:\Program Files\Unity\Hub\Editor\2022.3.22f1\Editor\Unity.exe"
python run.py controls --run-root C:\vrbench-runs\controls-001 --editor "$EDITOR"
```

Expected: three golden cases pass every check; untouched and deliberately wrong cases fail strict acceptance. The controls create generated assets and a JSON verdict in that run directory. This tests the evaluator, not an AI model.

Create a candidate project from the untouched starter, with no generation or evaluator scripts in it:

```powershell
python run.py prepare --task U01-attach --run-root C:\vrbench-runs\prep-001 --workspace C:\vrbench-work\u01 --fixture C:\vrbench-runs\controls-001\fixtures\U01-attach\starter --editor "$EDITOR"
```

Give the agent **only** the candidate workspace and its TASK.md (not the control fixtures or gold solutions). Open through Unity Hub or script safe project-local edits. The generated assets live in Assets/Work; leave completed assets there. The evaluator accepts declarative assets, not arbitrary executable submissions. Do not use actual private avatars. For a clean model evaluation the orchestration/harness, tool access, model label, time budget, cost (if known), intervention count, environment and prompt should be recorded. Never present partial checks as a full task pass.

Score the candidate in an independent freshly created trusted project:

```powershell
python run.py score --task U01-attach --run-root C:\vrbench-runs\score-001 --workspace C:\vrbench-work\u01 --editor "$EDITOR"
```

Only Assets/Work is copied into that separate project. Scripts, packages, settings and plugins from the candidate are not transferred. The public verifier is transparent and is not secret; serious comparisons must avoid exposing its reference fixtures and code to the tested agent. This is not a hostile-file security sandbox: run unknown contributed assets in a disposable environment. No tools beyond the Unity Editor and Python standard library are required; Unity CLI is used if installed. The same commands support U02-expression-toggle and U03-cross-platform-repair. If you use official SDK ZIPs already on disk, add `--predownloaded path` (files must be named com.vrchat.base.zip and com.vrchat.avatars.zip). Every run validates archive SHA-256. Cache is reusable with `--sdk-cache path`.

## Verdict

Output is result.json in the specified run directory. Per-check pass/fail, passed/total, Unity version, pinned SDK and scope are recorded. Strict task pass requires all checks. A missing verdict means infrastructure/setup failure, not agent failure. A public evaluator can be gamed by deliberate imitation: the early pilot makes no estimate of generalization. Add held-out task instances and independent task authors before reporting a broad leaderboard.

## References

- [VRChat avatar creation guide](https://creators.vrchat.com/avatars/creating-your-first-avatar/)
- [VRChat animator parameters](https://creators.vrchat.com/avatars/animator-parameters/)
- [VRChat Quest content limitations](https://creators.vrchat.com/platforms/android/quest-content-limitations/)
- [BlenderArena](https://www.seeles.ai/research/blender-arena)
- [UnityBench-Mini3D](https://github.com/Unity-China/UnityBench-Mini3D)

This project is not affiliated with VRChat, Unity, BlenderArena, or UnityBench. The benchmark code and original fixture generator are MIT licensed. Official SDK files retain their own license and are retrieved separately.
