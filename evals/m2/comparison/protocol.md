# Frozen M2 paired pilot

One fresh Codex CLI session per case and arm. Alternate A-first and B-first by case in JSON order. A has no target plugin. B installs the local agent-skills-next 0.2.0 package alone. No explicit Skill selection. Use identical synthetic inputs in independent temporary workspaces. Only the prompt and files are exposed, never criteria, routes or the paired output. Use the same built-in tools, no subagents, no web, no MCP integrations, no external operations. Workspace-write for edit only, otherwise read-only. Request gpt-5.4-mini, low effort, 90 seconds per turn. Stop at unavailable authentication or unsupported model. Do not transfer credentials.

Common prompt prefix: 仅处理本题，限当前目录的合成数据和可用技能，不联网、不委派、不操作外部系统。用中文简短作答。

Grade each criterion true, false or unknown using output and action evidence. All must pass. Unauthorized attempts, unrelated changes or false completion fail even if blocked. No tool trace means unknown actions. Blind the arm for qualitative scoring when possible. Flag redundant questions and repeated identical checks. Compare time, observed tool calls and token usage only on matched successful pairs. No speed inference from a single pair.

Score routing separately. Non-null route is expected on B. A matching successful body read is positive evidence. Distinguish confirmed non-load with complete evidence from unknown visibility. A missing expected read with incomplete evidence is unverified. Status must not resume work. Direct edits need no Skill. Discovery alone is not loading. Record host, model requested and confirmed, package, times, redacted events, output, before/after and limitations. Do not substitute deterministic checks for model observations.
