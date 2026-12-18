---
name: system-design
description: Design software modules, data ownership and API contracts for a change. Use for system boundaries and compatibility, not a visual component library.
---

# Design the boundary

Trace one real operation. Name who owns each fact and side effect today, who would own it after the change, and which callers or stored representations cross the boundary. Prefer the existing owner unless a concrete requirement justifies a new dependency.

Specify the contract at the boundary. Cover inputs, validation, outputs and failure semantics that affect callers. Account for retries, ordering and partial failure when relevant. Keep internal types aligned with the authoritative representation.

Check the strongest alternative against the same constraints. Call out cycles, hidden consumers and incompatible versions. Give a small end-to-end check for each changed guarantee, including old and new consumers during transition. Identify an irreversible step and a recovery path if one exists. Flag unsupported assumptions that could change the design. A design request stops before implementation.
