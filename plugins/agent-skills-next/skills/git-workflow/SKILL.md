---
name: git-workflow
description: Prepare or perform scoped Git operations including staging, commits, branches, conflict resolution, pull requests and tags. Skip read-only status.
---

# Change Git state deliberately

Establish the requested end state and inspect the current repository, branch, relevant base, index and working changes. Verify remote and target before network writes. Keep preexisting staged, unstaged and untracked work intact. If changes overlap, isolate the requested hunks or ask about the unresolved overlap.

Inspect the exact proposed diff for unrelated files, generated output and sensitive content. Follow required project checks. Preserve both sides' intent when resolving conflicts and rerun affected checks. Do not infer approval to discard work, rewrite shared history, publish, merge or deploy.

Confirm the outcome at the requested boundary. Verify the resulting commit and remaining work locally. For an authorized push, check the destination ref. A local commit, remote update, merged request and running release are distinct outcomes. Advice alone leaves repository state unchanged.
