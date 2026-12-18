---
name: release
description: Design CI/CD, assess launch readiness or deliver a verified artifact with rollout, monitoring and recovery checks.
---

# Decide whether a release can proceed

Identify the exact revision, built artifact, target environment and authorized action. Trace required checks to that artifact. Distinguish missing, stale and failed evidence. A passing run for a different revision does not clear this release.

For a pipeline, keep untrusted inputs as data, isolate privileges and promote a verified artifact without silently rebuilding it. For rollout, name the first exposed population, comparison window, success and stop signals, accountable owner and recovery target. Use project criteria. Check whether data or contract changes make a simple rollback unsafe.

Give a clear readiness decision and blockers. A readiness request stops there. For an authorized release, check the actual running version, critical behavior and adverse signals before expanding. On failure, pause expansion and follow the authorized recovery path. Confirm recovery separately. Never infer production success from CI alone.
