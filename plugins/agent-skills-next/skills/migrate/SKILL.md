---
name: migrate
description: Plan or carry out a compatible transition between APIs, schemas or systems, including cutover, retirement and recovery.
---

# Replace a live dependency

Identify old and new readers, writers, data guarantees and remaining consumers. Establish which side is authoritative at each phase. For a bounded internal change, migrate all known callers together if that is safe.

For a live transition, make compatible changes first. Define how to resume or retry a partial backfill without losing concurrent updates. Compare representative old, new and mixed states before switching. Name the cutover owner, evidence required and conditions that stop progress.

Describe how writes made after the switch survive recovery. Distinguish reversible routing from irreversible data changes. Keep required compatibility until consumer evidence supports removal. Validate restored behavior as well as the forward path. Missing evidence stays explicit. A migration plan authorizes no cutover, deletion or retirement.
