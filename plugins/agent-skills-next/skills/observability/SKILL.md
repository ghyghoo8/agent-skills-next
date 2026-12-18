---
name: observability
description: Design or assess logs, metrics, traces and alerts for operational questions. Use diagnosis for a specific failure.
---

# Make an operational question answerable

Name the decision an operator cannot make and the smallest missing signal. Reuse existing telemetry first. Distinguish the event from its collection and delivery. Missing data cannot be treated as a successful zero.

Choose aggregate counts and durations for trends, a bounded event for context, or correlation across boundaries for a single path. Define units, population, time window and outcome categories. Avoid unique identifiers as metric labels. Keep sensitive payloads and credentials out of signals.

Tie alerts to actionable impact, an owner and a recovery check. Use accepted objectives or mark thresholds as proposals. Verify with known success, failure and signal-loss cases through the intended reader. Separate local emission from actual delivery. A design request does not authorize installing collectors, sending alerts or changing production.
