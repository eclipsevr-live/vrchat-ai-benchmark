# Unity track validation status (2026-12-29)

**Experimental / unvalidated in a running Editor.** Do not use the Unity track for a model leaderboard until the control suite completes.

- Unity 2022.3.22f1 and Windows/Android support found on the validation machine.
- The two local VRChat SDK 3.10.5 ZIP archives matched the official VPM SHA-256 hashes. The source manifest and lock file identify the official dependency versions used for this attempt.
- The complete C# generator, evaluator and entry-point source compiled successfully with the installed target Unity compiler/reference assemblies and VRChat SDK 3.10.5 assemblies from an earlier SDK-only test. This is compile-time API validation only.
- Two CLI launches and one native Editor launch stopped before project import. Unity reported "No valid Unity Editor license found" (inactive entitlement). No license/account changes were made. No runtime control verdicts exist, no model has been scored on the Unity track, and no claim of a successful PC/Quest asset build or upload is made.
- The Python orchestration tests exercise safe declarative asset copy, rejecting scripts and DLLs, ZIP traversal, hashing and refusal to overwrite existing directories.

Next: restore a valid Editor license through the normal Unity workflow, run `python run.py controls ...`, verify all golden controls pass and all untouched/faulty controls fail; then run one independently prepared candidate through the separate evaluator. Until these checks succeed, treat the Unity track as a source preview.
