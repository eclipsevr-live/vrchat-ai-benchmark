# B01 — Fit and export a skinned halo accessory

**Input:** `start.blend`, generated from a synthetic reference fixture. No external assets, login, headset or VRChat account required.

Create a Blender deliverable and FBX handoff for a head-mounted accessory on the provided synthetic rig. Blender units are meters.

1. Fit the existing **HaloBand** mesh horizontally above the head, with its center at world (0, 0, 1.880 m). The inside radius should be 0.155 m, outside radius 0.185 m, and total vertical thickness 0.030 m. Each measurement should be within 0.002 m; preserve the existing mesh topology and **HaloCeramic** material.
2. Remove the accidental object rotation/scale: the accessory object must have identity rotation and unit scale. Preserve the reference **BenchRig** armature and **HeadGuide** reference mesh unchanged. The original rig has **Root**, **Neck**, and **Head** bones. Bind all accessory vertices rigidly to **Head** with normalized weights and an armature modifier targeting **BenchRig**, so the halo follows head motion.
3. Save the working scene as `submission.blend`.
4. Export only **HaloBand** and **BenchRig** into `submission.fbx` in meter-scale coordinates; do not export the guide, extra objects, animations or generated terminal/leaf bones.

**Outputs:** both filenames in the submission directory. The FBX will be separately imported into a clean Blender process to verify the handoff; grading examines actual geometry, rig, weights and deformation, not screenshots or written claims.

The fixture is intentionally not a full VRChat avatar. This tests the Blender-to-engine asset exchange preparation stage, not a live VRChat avatar upload.
