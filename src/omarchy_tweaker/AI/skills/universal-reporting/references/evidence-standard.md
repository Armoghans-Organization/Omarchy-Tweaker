# Evidence and Provenance Standard

## Purpose

Evidence connects important claims in the report to observations, records, or sources. The agent must not imply stronger evidence than it has.

## Provenance categories

- **Directly executed:** The agent performed the action.
- **Tool-observed:** A tool or interface returned the observation.
- **Externally sourced:** A third-party source supplied the information.
- **User-reported / user-performed:** The user supplied the claim or performed the action.
- **Delegated:** Another agent or actor performed the work.
- **Inferred:** A conclusion derived from available evidence.
- **Unknown:** The origin cannot be established.

## Evidence record

For significant findings, track as appropriate:

```text
Evidence ID:
Claim or question:
Evidence source:
Provenance:
Collection method:
Observed result:
Timestamp (only if available):
Confidence (optional):
Limitations:
```

## Rules

1. Support material claims with relevant evidence.
2. Reference the smallest useful evidence item: command output, test name, file path, source citation, log entry, response identifier, or observation.
3. Distinguish an operation being attempted from its confirmed result.
4. Distinguish a direct observation from an inference.
5. State when evidence is stale, partial, inaccessible, contradictory, or unavailable.
6. Do not fabricate timestamps, logs, screenshots, measurements, references, or confidence percentages.
7. Do not expose secrets in evidence excerpts.
8. Do not overload a concise report with every low-level record; summarize and retain important traceability.

## Confidence

Use HIGH / MEDIUM / LOW / UNDETERMINED only when useful. Explain the basis briefly. Confidence is not a substitute for evidence and should not be expressed as a made-up numerical probability.
