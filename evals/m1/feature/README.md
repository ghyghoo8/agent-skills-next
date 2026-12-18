# Order filtering across two interfaces

Run `python3 evals/m1/feature/check.py` from the repository root with Python,
Playwright and its Chromium already available. The runner uses fresh temporary
directories and browser contexts. No server, package download or project state
is required. Run only trusted fixtures. The subprocesses are not a security sandbox.

Task: start with a copy of `starter/`. Reuse the renderer. Filter orders by
status, retain the choice after page reload or another CLI invocation in the
same directory, and restore all orders in source order on Clear. Change only
the copy in `candidate/`. The two interfaces have separate state.

The runner reads visible list items plus the selected option and compares
CLI stdout from fresh processes against the same fixed expectations.
Steps 0–6 are initial, open, reload, closed, reload, clear, reload.
The starter changes only the selection (mismatches 1–4). The volatile
control loses selection on reload (2 and 4). A fixed-answer reference
and the independently implemented candidate must have no mismatches.
An unexpected result exits nonzero. Temporary copies are discarded.

This tests a fixed dataset in local Chromium and Python, not automatic
skill discovery, browser restart, concurrent CLI access or a live service.
