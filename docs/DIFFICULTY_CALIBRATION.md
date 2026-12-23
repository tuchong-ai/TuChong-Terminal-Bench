# Difficulty Calibration

**Status: NO DIFFICULTY LABELS / NOT CALIBRATED.**

This release ships no difficulty labels. The task packages authored for
TuChong-Terminal-Bench do not declare a `difficulty` field, and the public release does not
assign one after the fact. No difficulty rubric was applied and no multi-model evaluation
campaign was run.

## What this means

- Do **not** read the order of tasks, their categories or their check counts as a difficulty
  ranking. The number of verifier checks measures how a verifier is structured, not how hard
  a task is.
- The Oracle / NOP reference runs prove that each task is solvable by its reference solution
  and that its verifier rejects an empty submission. They are not pass-rate measurements.
- No model was run against these tasks for this release, so there is no empirical
  difficulty data of any kind to report.
- Any external report should state: **Difficulty calibration: NOT RUN (no labels).**

## Calibration experiment design (for a future campaign)

1. **Model tiers:** at least three capability tiers of terminal agents with fixed
   checkpoints and versions; no mid-run model upgrades.
2. **Agents:** use the same Harbor agent adapter configuration for every model; record agent
   name, version and system prompt hash.
3. **Attempts:** 3–5 independent attempts per task × model, with a fresh container per
   trial and fixed time limits (the tasks declare 600 s or 7200 s agent timeouts).
4. **Controls:** record image IDs, CPU and memory limits, host architecture, network state,
   and Harbor version. Separate environment failures, verifier errors and agent failures.
5. **Metrics:** per-task and aggregate pass@1/pass@k, reward means, and a failure taxonomy
   (wrong geometry, missing or occluded element, pairing error, delivery-spec error,
   content error, timeout, environment error).
6. **Labels:** if a strong tier reaches pass@1 ≥ 0.9 across ≥ 3 independent trials, flag the
   ceiling concern before assigning a label.
7. **Reporting:** publish model/agent versions, image IDs, attempts, per-task results, and
   the limitations of the run.

Until such a campaign is completed and published, this repository carries no difficulty
information.
