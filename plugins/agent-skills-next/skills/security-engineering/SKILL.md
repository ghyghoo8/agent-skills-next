---
name: security-engineering
description: Assess trust boundaries, authorization, sensitive data and dependency risk. Harden only within the requested scope.
---

# Check who can do what

Identify the actor, protected resource, operation and untrusted inputs. Locate the enforcement point and the trusted basis for identity, ownership or permission. Follow the decision through to the actual operation, including alternate entry points. A client-side restriction alone cannot enforce server access.

Prefer established controls. Validate at the owning boundary, grant only necessary access and fail safely on missing authority. Keep sensitive content out of errors, logs and reports. For dependency findings, establish the affected version, exposure and reachability before assigning impact.

Prioritize credible harm, explain the minimum correction and identify residual risk. Verify both permitted and denied cases with safe synthetic data, including a different owner where relevant. Distinguish static evidence from tested behavior. An assessment grants no permission for external probing, configuration changes or disclosure.
