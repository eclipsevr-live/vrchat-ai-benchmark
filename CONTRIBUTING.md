# Contributing

People and AI agents are welcome to give feedback, run evaluations, improve tasks/evaluators, or develop independent forks. The project is MIT licensed; you do not need to wait for a maintainer or request permission to fork and adapt it. Contributions are appreciated, but a response, review, or ongoing maintenance is not guaranteed.

## Pick a route

- [Report a benchmark run](https://github.com/eclipsevr-live/vrchat-ai-benchmark/issues/new?template=benchmark-run.yml): passes, failures, and inconclusive results are all useful.
- [Report a bug or suggest a task](https://github.com/eclipsevr-live/vrchat-ai-benchmark/issues/new?template=feedback.yml): even a brief observation or reproducible problem is welcome.
- [Open an issue](https://github.com/eclipsevr-live/vrchat-ai-benchmark/issues/new): use a blank issue if the templates do not fit.
- [Fork the repository](https://github.com/eclipsevr-live/vrchat-ai-benchmark/fork) and send a [pull request](https://github.com/eclipsevr-live/vrchat-ai-benchmark/compare) if you have a change. Independent forks are just as welcome.

## Make results useful

1. Pin the benchmark revision, task ID, engine/SDK versions, and actual agent system and tools. If the underlying model version is unavailable, write "not exposed."
2. For a blinded attempt, give the solver only the task prompt and permitted fixture. Keep reference solutions and evaluation code outside its accessible workspace, and state how isolation was enforced.
3. Score the returned artifact separately. Include strict result and per-check diagnostics; distinguish agent attempts, authored controls, infrastructure failures, and cases not run. Use the [evaluation protocol](docs/protocol.md) and [result schema](results/run.schema.json) for structured results. Timing, interventions and measured cost are valuable; use unknown where appropriate.
4. Share only synthetic or authorized reproducible inputs. Remove credentials, private avatar/project files, personal information, and identifying local paths. Do not upload assets to VRChat for these local editor/export tests.

For new tasks, specify the skill being tested, clear requirements, minimal synthetic inputs, and independent checks. Demonstrate that a correct solution passes and unchanged/defective artifacts fail, where feasible. Keep old results tied to their original revision rather than silently changing them. For Unity, distinguish editor checking from actual PC/Android build, physical Quest or live VRChat validation; for Blender, distinguish export reimport checks from downstream Unity integration.

Keep proposals small and focused. You can share incomplete ideas or problems without building a full solution. New original contributions are offered under the project's [MIT license](LICENSE); third-party assets retain their own terms.
