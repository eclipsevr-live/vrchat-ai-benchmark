# Unity track validation status (2026-12-29)

**Editor control suite validated.** All three known-good cases passed every check. All six unchanged or deliberately defective controls failed strict acceptance.

| Task | Unchanged | Positive | Defective |
|---|---:|---:|---:|
| U01-attach | 2/6 (fail) | 6/6 (pass) | 5/6 (fail) |
| U02-expression-toggle | 4/9 (fail) | 9/9 (pass) | 7/9 (fail) |
| U03-cross-platform-repair | 16/21 (fail) | 21/21 (pass) | 17/21 (fail) |

- Benchmark revision: `574f9f55f9f3a065bf8721dcaa2263c57cf713d6`.
- Real Unity 2022.3.22f1 Editor, Windows 11, VRChat SDK 3.10.5; SDK ZIP hashes matched the official VPM index. The run used the checked-in official dependency manifest and lock file.
- Fresh-project Unity CLI control run exited 0 after 74.9 s (whole Editor run including first import, not individual task latency). The controls generated assets, reloaded prefabs, inspected SDK expression configuration/AnimatorController graph and sampled actual animation clips. The known-good cases passed 36/36 aggregate checks.
- Python orchestration tests: 6/6 passed.
- Earlier setup attempts stopped at an inactive Unity license; the owner restored the existing free Personal entitlement through the normal Unity workflow. Those attempts were infrastructure failures, not benchmark scores.

This validates deterministic editor/asset checks for the pilot's fixed, publicly described cases. It does not validate full humanoid avatars, offline SDK bundles, client networking, VRChat uploads, physical Quest operation, quality of animation, generalization, or a model leaderboard. Model attempts are distinct from authored controls; see the repository's [results](../results/README.md).
