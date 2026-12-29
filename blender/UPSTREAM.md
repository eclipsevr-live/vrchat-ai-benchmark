# Upstream baseline: BlenderArena v1.0

[Repository release](https://github.com/SeeleAI/BlenderArena/tree/v1.0), [dataset revision](https://huggingface.co/datasets/SEELE-AI/BlenderArena/tree/v1.0), [paper](https://arxiv.org/abs/2612.19785).

Use the separately maintained upstream suite for general Blender capability and its original scores. This narrow VRChat extension tests a different task with a different rubric and is not numerically comparable with BlenderArena scores. No upstream data or evaluator implementation is bundled here.

Official release tag v1.0 resolves to commit `18b57e4f300c7f752ca650b1fce75c0326ed37c4` (git ls-remote on 2026-12-29). Requirements: Linux x86-64, Docker with Compose, Python 3.13, internet for the public package/image downloads.

The official no-credentials smoke case is `visual-and-deformation-qa-diagnosis-5`. The selective download below avoids downloading all 202 tasks (~7.2 GB in the official README). Execute on a separate Linux environment:

```bash
git clone --branch v1.0 --depth 1 https://github.com/SeeleAI/BlenderArena.git
cd BlenderArena
git rev-parse HEAD
python3.13 -m venv ../blenderarena-venv
source ../blenderarena-venv/bin/activate
python -m pip install harbor==0.25.0 Pillow==13.0.0 'huggingface_hub[cli]'
hf download SEELE-AI/BlenderArena --repo-type dataset --revision v1.0 --include 'tasks/D7/T7.2/visual-and-deformation-qa-diagnosis-5/**' --local-dir .
docker pull ghcr.io/seeleai/blenderarena-release-base:5.1.2
docker pull ghcr.io/seeleai/blenderarena-release-evaluator@sha256:d3013cbe4c11862534aa3aea7ebea2ddb3be0842ba4b3ca752be4bf9b78132af
docker tag ghcr.io/seeleai/blenderarena-release-base:5.1.2 blenderarena-release-base:5.1.2
docker tag ghcr.io/seeleai/blenderarena-release-evaluator@sha256:d3013cbe4c11862534aa3aea7ebea2ddb3be0842ba4b3ca752be4bf9b78132af blenderarena-release-evaluator:5.1.2-v1.0
python -B tools/run_experiment.py --experiment-dir ../blenderarena-runs/smoke-t72 --case visual-and-deformation-qa-diagnosis-5 --run --agent nop
```

Expected upstream result per the [official repository quickstart](https://github.com/SeeleAI/BlenderArena#quickstart): `submission_missing` and score 0 in `../blenderarena-runs/smoke-t72/results/summary/TASK_RESULTS.csv`. This is a negative sanity check, not model capability evidence.

**Status on 2026-12-29:** upstream smoke test not executed. The available Windows PC had Docker CLI installed, but its Linux engine was not running; Blender 4.0.2 was locally available, not upstream's pinned Blender 5.1.2. The selective-download command is a scoped adaptation of the official all-task command and requires testing on the upstream environment. No Docker services were started or large images downloaded. The local VRChat extension can be evaluated independently.
