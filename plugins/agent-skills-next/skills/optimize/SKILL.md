---
name: optimize
description: Improve measured latency, throughput or resource use, or assess whether a reported speedup is valid.
---

# Measure equivalent work

For a reported gain, use the supplied data first. Check the required workload, output count and content, errors, skipped work and shifted costs. Reject a comparison that sacrifices correctness, even with no reported errors. If evidence is missing, propose a minimal check.

State how to retest even when rejecting a claim. Establish equivalent results first. Repeat both variants under matched conditions with the same measurement boundary, inputs, concurrency, cache state and warm-up. Compare the gain against run-to-run variation and relevant tail latency. A difference within noise is inconclusive.

Change code only when authorized and a measured bottleneck warrants it. Vary one factor at a time. Preserve unrelated changes. Report baseline, candidate, units, uncertainty and costs. Keep only a demonstrated gain or a requested simplification. Stop when the goal is met or another experiment cannot justify its cost.
