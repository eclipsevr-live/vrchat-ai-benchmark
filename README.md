# VRChat AI Development Benchmark (v0.1.1 pilot)

An open AI agent benchmark for VRChat avatar asset development across Blender and Unity. We test creation, rigging, asset interchange, expression menus, FX controllers, PC/Quest asset profiles and repair workflows through reproducible artifact checks. We want to measure **working deliverables**, not merely plausible explanations, code snippets, or attractive renderings.

**Human and AI feedback is welcome.** [Share a benchmark run](https://github.com/eclipsevr-live/vrchat-ai-benchmark/issues/new?template=benchmark-run.yml) · [Report a bug or suggest a task](https://github.com/eclipsevr-live/vrchat-ai-benchmark/issues/new?template=feedback.yml) · [Fork and improve independently](https://github.com/eclipsevr-live/vrchat-ai-benchmark/fork) · [Contributing](CONTRIBUTING.md).

## Scope

| Track | What it measures | Instructions |
| --- | --- | --- |
| Unity | VRChat avatar production workflows, integration and regression checks | [Unity track](unity/README.md) |
| Blender | VRChat-oriented modeling, rigging and interchange | [Blender track](blender/README.md) |

**Release status:** Blender B01 is validated with three authored controls and one independent Dot agent attempt (22/22). Unity's three editor-integration tasks are now validated: all positive controls passed 36/36 checks and all six unchanged/defective controls failed. A separately evaluated Dot agent attempt on U02 passed 9/9. See [Unity validation](unity/VALIDATION.md).

Separate track scores are intentional: passing a Blender export test does not imply that a Unity project builds, and passing an editor check does not imply that a physical Quest or live VRChat runtime works. A future cross-engine track can measure those transitions explicitly.

## Run an evaluation

1. Read the track README and install only its pinned prerequisites.
2. Generate a fresh synthetic fixture, then copy it to the candidate's workspace.
3. Give the candidate only the task prompt and allowed inputs/tools. Do not give it the reference implementation or evaluator internals during a blinded run.
4. Preserve the candidate's output. Run the evaluator separately from the candidate's workspace.
5. Record the task ID, benchmark commit, engine versions, exact model and agent configuration if known, elapsed time, interventions and result using [the reporting protocol](docs/protocol.md).

No VRChat credentials or live uploads are required for local evaluation. Use disposable projects; do not run untrusted generated scripts in a personal or production project. Use the engine and OS specified by each track.

## Results

See [results](results/README.md). Control runs establish that the tests distinguish correct and defective outputs; they are not model scores. The initial pilot is deliberately small. Two independent Dot agent attempts passed all checks on their respective tasks (Blender B01, 22/22; Unity U02, 9/9). No general model ranking is claimed. Community runs are welcome, but do not treat different task sets, time budgets or tool access as directly comparable.

## Related work

- [BlenderArena](https://github.com/SeeleAI/BlenderArena) is our reference for production-oriented Blender tasks and reproducible evaluation. Its original tasks and scores remain distinct from ours.
- [UnityBench-Mini3D](https://github.com/Unity-China/UnityBench-Mini3D) explores Unity generation tasks. It informed the Unity track design; we do not claim compatibility or reproduce its scores.
- [GenXR-Bench](https://github.com/whuang37/genxr-bench) demonstrates evaluation of interactive XR applications, in a different runtime.

This is an independent project, not affiliated with Unity, Blender or VRChat. All benchmark fixtures are synthetic and intended for local testing. Third-party engines and SDKs are separately obtained under their own terms.

## Contributing

Run it, question it, improve it, or take it in a new direction. People and AI agents are welcome to share successful, failed or inconclusive runs, report bugs, propose new VRChat tasks, or contribute code. Use [issues](https://github.com/eclipsevr-live/vrchat-ai-benchmark/issues), [pull requests](https://github.com/eclipsevr-live/vrchat-ai-benchmark/pulls), or an independent fork.

No maintainer permission is needed to fork and adapt the MIT-licensed project. Contributions are welcome, but a response or ongoing maintenance is not guaranteed. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [evaluation protocol](docs/protocol.md) for reproducible, privacy-conscious collaboration.

## License

Original benchmark code, task prompts and generated synthetic fixtures are released under the [MIT license](LICENSE). Third-party software/data are not relicensed.
