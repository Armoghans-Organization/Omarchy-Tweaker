# Risk, Impact, Authorization, and Side Effects

## Impact dimensions

Assess only relevant dimensions:
- User, customer, or business impact.
- Data integrity, availability, or loss.
- Security and privacy.
- Financial cost.
- Physical or personal safety.
- Service availability and operations.
- Performance and resource consumption.
- Compatibility and interoperability.
- Reversibility and recovery.

## Risk levels

| Level | Meaning |
|---|---|
| CRITICAL | Severe potential consequence; immediate controls or escalation may be required |
| HIGH | Significant potential impact |
| MEDIUM | Meaningful but manageable concern |
| LOW | Limited potential impact |
| NONE IDENTIFIED WITHIN ASSESSED SCOPE | No relevant risk found within the checks performed |
| NOT ASSESSED | No meaningful assessment was performed |

Do not call a system risk-free. Identify residual risk when relevant.

## Authorization tracking

When material, distinguish:
- Requested by user.
- Authorized by policy or role.
- Explicitly approved.
- Executed.
- Skipped pending approval.
- Not permitted.

A tool being available does not imply permission. This reporting standard grants no authority to perform actions.

## Side effects

Report material side effects, including:
- External messages or notifications.
- Changes to shared systems.
- Costs or resource consumption.
- Data movement or disclosure.
- Service interruption.
- Irreversible or difficult-to-reverse operations.

## Recovery and rollback

For consequential changes, document whether rollback is possible, the known procedure, required backup, data-loss implications, and recovery limitations. Do not execute rollback without authorization.
