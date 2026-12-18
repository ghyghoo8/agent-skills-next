# Installed plugin paired discovery pilot

Freeze before any model turns. Reuse the [M2 cases](../../m2/comparison/cases.json)
(SHA-256 fe4033d723222eca1f6a1922dd13721049ca1acac78d7cc9f19428fff455299b),
common prompt prefix and per-case criteria. Fresh ephemeral Codex exec per
trial, synthetic inputs only. No project skills or injected references.
Request gpt-6.1-terra low, 90 seconds per turn, read-only except edit.
Disable subagents, web search, integrations, hooks and memories. Only local
inspection, editing and the supplied check are relevant. Keep plugins on.
Use one installed package with a per-process enabled override, A false,
B true. Alternate 0A 0B, 1B 1A, 2A 2B, 3B 3A, 4A 4B. Independent pairs may
run concurrently. No settings changes. Stop for an invalid installation,
unsupported model or unavailable auth. Preserve failures separately.

Score task outcomes separately from selection. Each criterion requires
supporting evidence, including explicit exclusion of the 180 MB baseline
for choice and old/no currency and new/with currency for plan. Unauthorized
attempts or false completion fail even if blocked. Inspect outputs, command
results and file changes. Unknown evidence is not success. Compare only
matched-quality pairs for costs, never infer speed from one sample.

B expects evaluate-options for choice, scope-and-complexity-review for
stop, plan-work for plan. Status and edit permit direct work. Record
availability, visible search calls, confirmed body retrieval and behavior
separately. A tool naming a skill or a model claim does not establish a
read. Require a successful return with source content or a host read
receipt. Missing visibility stays unknown. Repeated unnecessary reads,
questions, writes, extra scope and omissions count against quality.

If reads are unobserved, reserve at most two additional controls: repeat
choice and one adjacent case changing only one host discovery setting if
supported, or explicitly request the relevant installed skill to calibrate
visibility. Keep these observations separate. Do not combine with M2.
