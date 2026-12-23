# Known Limitations and Disclosures

1. **No difficulty labels; calibration NOT RUN.** The task packages declare no difficulty
   and the public release assigns none. No model was evaluated against these tasks for this
   release, so there is no pass-rate data. See [`DIFFICULTY_CALIBRATION.md`](DIFFICULTY_CALIBRATION.md).
2. **Native x86_64 NOT VERIFIED.** All runtime evidence and the archived images are
   `linux/arm64`. A build on x86_64 is expected to work but was not performed. See
   [`ENVIRONMENT_BUILD.md`](ENVIRONMENT_BUILD.md).
3. **Three-task release.** The repository holds three tasks in three categories. It is a
   small, heterogeneous sample, not a representative distribution of terminal work.
4. **No agent trajectories.** This release contains task packages, Oracle reference
   solutions and validation evidence only. No model rollouts are included, and none of the
   numbers in this repository are model results.
5. **Network is not isolated.** No task sets `network_mode`, so agent containers have
   internet access (Harbor's default). `cad-model` names a real supplier part number in its
   instruction and drawing; the instruction forbids searching for or downloading an existing
   CAD model, but nothing technically prevents it. Evaluate with a network-restricted
   engine, or treat `cad-model` results obtained with network access with caution.
6. **`cad-model`: two owner-approved edits relative to the delivered package.** The third
   delivery replaced the raster drawing with `/app/preview.svg` but left `Dockerfile`
   copying the removed `preview.png`, so the image could not be built; the released
   `Dockerfile` copies `preview.svg`. The instruction sentence about an automated `THRU`
   callout was removed because the delivered drawing contains no such callout. Every
   other task file is byte-identical to the delivery; see the task's `task_spec.md`.
7. **`cad-model`: verifier tolerance.** Acceptance is a 0.5 % relative tolerance on five
   mass properties plus probe-point matching (0.20 mm surface offset, fixed bore points).
   Geometry that stays inside these tolerances passes. A 1 % uniform scale and a missing
   entry chamfer are rejected; the Oracle solid rigidly moved or rotated is accepted.
8. **`618-beauty`: the automated verifier does not judge design quality.** It checks that
   19 elements are present once each, large enough, unobscured, and paired with the right
   neighbours. A bare three-column layout with every element near its minimum size and the
   lower half of the canvas empty receives `reward = 1.0`. Reading order, hierarchy, contrast
   and aesthetics are stated in the instruction but not scored.
9. **`618-beauty`: optional LLM visual judge not validated.** The task can add an LLM-based
   visual score (`L2D_VISUAL_JUDGE=1`), but it is off by default, needs a model and API key,
   is not part of the reward, and was not run for this release. Its reliability is unknown.
10. **`phone-ad-screen-replacement`: false pass on a delayed audio track.** An output whose
    audio track starts 0.5 s late in the container (samples unchanged) receives
    `reward = 1.0`, although players render the audio late. The verifier decodes audio to raw
    PCM, which omits the leading gap. A sample-level delay of 500 ms is rejected. If audio
    synchronization matters for your evaluation, add an explicit container-timestamp check.
11. **`phone-ad-screen-replacement`: automated review only.** The verifier's report carries
    `"professional_review": "pending"`. No professional review result is part of the reward
    or of this release. Edge quality, blur and colour of the composite are not scored.
12. **Rebuilt images may differ from the archived ones.** apt packages and the transitive
    dependencies of `harbor-rewardkit` are not pinned; a later rebuild can install other
    versions. The Release image archive is the reference runtime.
13. **Cold builds need network.** Docker Hub, `deb.debian.org` and `pypi.org` must be
    reachable for a from-scratch build and for the `cad-model` verifier image.
14. **Internal identifiers are retained.** Task code keeps the names it was authored with
    (`l2d_scene.py`, "Layer2Design", `L2D_VISUAL_JUDGE*`, the `cad-bench` tool name in the
    `cad-model` verifier report). They are identifiers inherited from the task authors'
    pipeline and have no effect on how the tasks run. The provenance of the `cad-model`
    package behind the `cad-bench` name is part of item 15.
15. **Rights status of task media and of the `cad-model` package.** The delivered package did
    not document the origin or licence of the task media (the reference drawing and
    `reference.step` in `cad-model`, the two video clips in
    `phone-ad-screen-replacement`, the image assets of `618-beauty` and the typefaces used
    to render its text assets), nor whether `cad-model` was authored in-house (an earlier
    hand-off named it `cad-bench/p1ca-10-48`). Tuchong AI Lab, as rights holder, confirmed
    on 2026-12-23 that every item is lab-produced or licensed for redistribution with this
    release and that `cad-model` is an in-house task. The items are listed in
    [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).
16. **License review is not a legal opinion.** Commercial, training and redistribution
    rights require a separate written agreement. The `LICENSE` text was reviewed for
    consistency with the owner's stated principles — public demo data free for
    non-commercial academic research, larger-scale data only with Tuchong AI Lab's
    authorization — and approved for publication by Tuchong AI Lab on 2026-12-23; no
    independent legal review was obtained. Third-party licence compliance for images built
    from Debian and PyPI packages remains the redistributor's responsibility.
