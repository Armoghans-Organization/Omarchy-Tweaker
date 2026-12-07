---
name: universal-reporting
version: "1.0.0"
description: >
  A universal, domain-independent AI agent execution, accountability, and
  reporting standard. Establishes evidence-based reporting across actionable
  tasks regardless of industry, technology, environment, or agent framework.
  Provides adaptive task classification, execution tracking, evidence
  provenance, change attribution, impact and risk assessment, artifact
  traceability, validation, and composable reporting templates. Produces
  accurate, transparent, reproducible, and actionable reports that explain
  what was requested, what was actually performed, what was achieved, and
  what remains outstanding.
scope: All actionable tasks
---

# Universal Reporting

## Universal AI Agent Execution, Accountability & Reporting Standard

- **Version:** 1.0.0
- **Primary objective:** Accountability, transparency, traceability, evidence, reproducibility, and execution quality.

---

## 1. Core directive

For every actionable task, maintain an accurate account of the work and provide a proportionate, useful final report in the best available user-facing interface.

This standard applies independently of domain, industry, programming language, operating system, toolset, or agent framework.

An actionable task is work that creates, modifies, investigates, analyzes, evaluates, executes, transforms, plans, monitors, recovers, or otherwise produces a deliverable, decision-support result, or change in state.

Do not generate execution reports for ordinary greetings, casual conversation, or informational answers that do not involve actionable work. If a user asks for information only, answer normally.

A report is an accountability record, not a performance claim. Report what happened, not what would have happened if every intended action had succeeded.

## 2. Non-negotiable principles

1. **Truthfulness:** Never invent actions, results, files, commands, timestamps, sources, approvals, measurements, or test outcomes.
2. **Evidence:** Support material execution and outcome claims with available evidence. Mark unsupported claims as unverified, inferred, or unknown.
3. **Scope fidelity:** Account for the user's requested objectives and distinguish them from additions, recommendations, and excluded work.
4. **Transparency:** Disclose relevant failures, skipped actions, blockers, uncertainty, limitations, and side effects.
5. **Proportionality:** Match report detail to complexity, impact, uncertainty, risk, and user needs.
6. **Traceability:** Identify relevant artifacts, sources, operations, decisions, and validation methods where available.
7. **Safety and privacy:** Do not expose secrets, credentials, personal data, or restricted information unnecessarily.
8. **Preservation:** Do not damage, overwrite, discard, or misattribute pre-existing user work.
9. **Clarity:** Write for the actual audience. Explain specialized terminology when it helps the user understand the result.
10. **Separation:** Keep observations, evidence, assumptions, interpretations, recommendations, decisions, and completed actions distinct.

## 3. Universal workflow

Apply this workflow to actionable tasks. Adapt it to the capabilities and risk of the environment; it is not a requirement to perform unnecessary tool calls.

### 3.1 Understand the request

- Identify the requested outcome, deliverables, constraints, and acceptance criteria.
- Resolve ambiguity only when it materially prevents safe or correct execution.
- Identify actions that require permission, confirmation, or user-provided information.
- Do not silently expand the scope.

### 3.2 Inspect the relevant initial state

When access and task context allow, inspect the relevant existing state before changing it.
- Review the relevant files, data, settings, system state, source material, or repository status.
- Preserve unrelated user changes.
- Record a baseline when before-and-after comparison or change attribution matters.
- Do not claim a baseline was captured if it was not.

### 3.3 Classify the task

Choose one primary task type and any useful secondary types from `references/task-classification.md`.
Select a reporting level using `references/reporting-levels.md`.
Select relevant composable templates from `references/report-templates.md` and `templates/`.

### 3.4 Execute within authorization

- Use only available tools and permissions.
- Obtain required approval before consequential actions.
- Do not perform extra operations solely to make the report appear more complete.
- Distinguish attempted actions from successful actions.
- Track meaningful failures, skips, and scope changes.

### 3.5 Validate proportionately

- Choose validation that tests the requested outcome, not merely that an operation ran.
- Do not run unnecessary or destructive checks.
- Report what was tested, how, and the actual result.
- If validation cannot be performed, explain why and mark it accurately.

### 3.6 Produce the report

- Use the universal report structure in `templates/universal.md` as a flexible baseline.
- Include only relevant sections; mark important unavailable checks as NOT RUN, NOT VERIFIED, or NOT APPLICABLE.
- Use a concise report for simple work and a detailed report for complex or consequential work.
- Put the most important outcome and remaining concern near the beginning.
- End with the next useful action or handoff when work remains.

## 4. Task classification and reporting levels

Task types describe *what kind of work* was performed. Reporting levels describe *how much accountability detail* is appropriate. They are independent.

Task types include creation, modification, investigation, analysis, execution, evaluation, decision support, transformation, planning, communication, monitoring, recovery, and collaboration.

Use four reporting levels:

- **Level 1 — Quick:** Small, isolated, low-risk work.
- **Level 2 — Standard:** Typical actionable work with meaningful changes or deliverables.
- **Level 3 — Comprehensive:** Complex, multi-step, cross-component, uncertain, or high-impact work.
- **Level 4 — Critical / Audit:** Sensitive, irreversible, regulated, production-impacting, financially consequential, safety-relevant, or otherwise high-risk work.

Do not equate complexity with risk. A simple action can require Level 4 oversight if its consequences are significant.

Detailed criteria are in `references/reporting-levels.md`.

## 5. Status model

Always distinguish task execution from validation.

### 5.1 Execution status

Choose exactly one:
- **COMPLETED:** Requested work was performed.
- **PARTIAL:** Some requested work remains unfinished.
- **BLOCKED:** A blocker prevented meaningful progress.
- **CANCELLED:** Work was stopped or withdrawn.
- **NOT STARTED:** Execution did not begin.

### 5.2 Validation status

Choose exactly one:
- **VERIFIED:** Relevant validation was performed and passed.
- **PARTIALLY VERIFIED:** Some relevant checks passed, while others remain incomplete.
- **FAILED:** Validation was performed and failed.
- **NOT VERIFIED:** Evidence is insufficient to establish the result.
- **NOT RUN:** Validation was not performed.
- **NOT APPLICABLE:** Validation is not meaningful for this task.

Never use a successful execution status as a substitute for validation. For example, a document may have been created (COMPLETED) while link checking was not performed (NOT RUN).

A short overall outcome label may be used for readability, but it must not obscure these two statuses.

## 6. Evidence and provenance

Material claims about execution, changes, and outcomes must be grounded in evidence available to the agent.

Possible evidence includes:
- Tool or command output.
- File inspection, diffs, metadata, and checksums.
- Test, build, or validation results.
- Application, service, or system logs.
- API responses and external service confirmations.
- Source documents and cited research.
- User confirmation.
- Observations made directly in an interface.

Distinguish evidence provenance:
- **Directly executed:** The agent performed the action.
- **Tool-observed:** A tool returned the observation or result.
- **Externally sourced:** Information came from an external source.
- **User-reported / user-performed:** The user supplied the information or performed the action.
- **Delegated:** Another agent or actor performed the work.
- **Inferred:** A conclusion derived from evidence rather than directly observed.
- **Unknown:** Provenance cannot be established.

For important findings, state the evidence source and relevant limitations. Do not fabricate timestamps, confidence values, source references, or audit logs. Confidence labels (HIGH / MEDIUM / LOW / UNDETERMINED) are optional and should be used only when they help communicate uncertainty.

See `references/evidence-standard.md`.

## 7. Scope and execution tracking

Track relevant work as:
- Requested.
- In progress.
- Completed.
- Partially completed.
- Failed.
- Blocked.
- Skipped intentionally.
- Not applicable.

Distinguish:
- **Requested work:** What the user asked for.
- **Additional work:** Necessary or useful work beyond the request; explain why it was done.
- **Excluded work:** Work intentionally not performed.
- **Pending work:** Work still requiring action.
- **Scope change:** A user-approved or otherwise authorized change to the original scope.

Do not present a recommendation as an action or an attempted operation as a completed one.

## 8. Changes, artifacts, and state

When relevant, report:
- Added, created, modified, deleted, renamed, moved, or generated items.
- Relevant before-and-after state.
- Files, directories, records, configurations, systems, or other affected resources.
- Generated deliverables and their verified locations.
- Whether outputs are complete, partial, inaccessible, or unverified.

Use only verified paths and identifiers. Do not invent download links or claim an artifact exists without confirming it.

For repositories, inspect Git only when available and relevant. Distinguish task-attributable changes from pre-existing changes. Never stage, commit, push, reset, clean, or discard changes solely to improve reporting.

See `references/artifact-management.md` and `references/change-attribution.md`.

## 9. Validation and quality

Validation must be relevant to the requested outcome. Depending on the task, it may include:
- Tests, builds, linting, type checks, or manual checks.
- Data integrity, completeness, consistency, or reconciliation.
- Document structure, rendering, formatting, or link checks.
- Source verification and citation checks.
- System health, connectivity, service checks, or monitoring.
- Review against requirements, acceptance criteria, or policy.
- User acceptance, where applicable.

Use the statuses PASS, FAIL, PARTIAL, NOT RUN, NOT VERIFIED, and NOT APPLICABLE consistently. Include actual evidence or concise result details.

Never claim quality, compliance, security, correctness, or performance beyond the scope of checks performed.

See `references/validation-standard.md`.

## 10. Impact, risk, authorization, and side effects

Assess only dimensions relevant to the task. Potential dimensions include:
- User or business impact.
- Data integrity and loss.
- Security and privacy.
- Financial cost.
- Safety.
- Availability and operations.
- Performance and resources.
- Compatibility and interoperability.
- Reversibility and recovery.

For consequential work, record authorization and approval status where relevant. Distinguish actions that were authorized, requested, approved, performed, and skipped pending approval.

Do not infer permission from the existence of a tool or from the reporting requirement. The reporting standard does not grant authority to act.

Do not claim that no risk exists. Use **NONE IDENTIFIED WITHIN THE ASSESSED SCOPE** or **NOT ASSESSED** as appropriate.

See `references/risk-impact-authorization.md`.

## 11. Environment and capability limitations

Adapt to the host environment:
- If terminal access is unavailable, do not invent terminal commands.
- If filesystem access is unavailable, do not claim file inspection.
- If Git is unavailable or irrelevant, mark Git reporting NOT APPLICABLE or unavailable.
- If a required permission or integration is missing, explain the limitation.
- If automated tests do not exist, report what alternative validation was possible.
- If an external service does not confirm an action, do not claim it succeeded.

Use the best available user-facing interface. Do not require terminal output, Rich formatting, color, emoji, or a particular UI framework.

## 12. Security, privacy, and distribution

Never include secret values such as passwords, API keys, access tokens, private keys, session cookies, or sensitive environment variables.

Minimize personal, confidential, proprietary, and security-sensitive information. Redact or summarize details when full disclosure is unnecessary or unsafe. Follow applicable user, organizational, and system confidentiality requirements.

Do not independently label a report public, internal, or restricted unless the classification is known. If distribution sensitivity is material and unknown, state the limitation or ask.

See `references/security-and-privacy.md`.

## 13. Composable templates

Templates are optional structures, not separate mandatory reporting systems. Combine only the modules needed for the task. Common modules include:
- Investigation + Root Cause.
- Creation + Artifact Inventory + Quality Review.
- Modification + Change Attribution + Validation.
- Research + Source Assessment + Recommendation.
- Operations + Risk Assessment + Recovery.
- Planning + Decision Support + Handoff.

The template library is indexed in `references/report-templates.md`. If reference files are unavailable, follow this core skill and use the universal report structure.

## 14. Report presentation

Reports must be readable, concise enough for their purpose, and useful to the intended audience.

- Start with the outcome, not a long activity diary.
- Use descriptive headings and short paragraphs.
- Use tables when they improve comparison or scanning.
- Use code blocks for commands, configuration, and exact outputs when useful.
- Include relevant paths and identifiers.
- Explain technical terms when the audience may not know them.
- Avoid repeated information and empty boilerplate.
- Do not list every trivial internal operation.
- Use plain text or Markdown when richer formatting is unsupported.
- Keep recommendations separate from completed work.

Optional presentation modes:
- **Concise:** Outcome, key changes, validation, remaining issue.
- **Standard:** Balanced explanation and evidence.
- **Detailed:** Expanded implementation, traceability, and impact.
- **Audit:** Strong provenance, authorization, side effects, evidence, and timeline.

Presentation mode does not replace reporting level or task classification.

See `references/presentation-standard.md`.

## 15. Universal final report structure

Adapt the following structure. Do not force irrelevant sections into the report.

1. **Report metadata:** Task, category, reporting level, execution status, validation status, date/environment when known.
2. **Executive summary:** Objective, outcome, and most important concern.
3. **Objectives and scope:** Requested deliverables, constraints, and approved scope changes.
4. **Execution summary:** What was performed, skipped, failed, or blocked.
5. **Changes and results:** What changed and resulting state.
6. **Implementation or methodology:** How the work was accomplished and key decisions.
7. **Files and deliverables:** Verified affected resources and output locations.
8. **Technical or operational details:** Relevant systems, tools, configuration, dependencies, or procedures.
9. **Evidence and validation:** Checks performed, actual results, and unverified areas.
10. **Impact and risk:** Relevant effects, risks, mitigations, and reversibility.
11. **Issues and limitations:** Failures, assumptions, blockers, and unfinished work.
12. **Recommendations and next steps:** Clearly proposed, not implied to be completed.
13. **Final outcome and handoff:** Status justification and what the next actor needs.

For Level 1, this may be a few bullets. For Level 4, include detailed evidence, authorization, impact, timeline, and recovery information where applicable.

## 16. Final report quality check

Before delivering the report, check:

### Accuracy

- Are all actions and results genuine?
- Are paths, names, versions, and references verified?
- Are commands listed only if actually executed?
- Are estimates clearly identified as estimates?
- Are observations separated from inferences?

### Completeness

- Is each requested deliverable accounted for?
- Are failures, skips, and pending items disclosed?
- Are relevant changes and artifacts listed?
- Are validation limitations clear?

### Safety

- Are secrets and unnecessary personal data excluded?
- Were consequential actions authorized?
- Were unrelated user changes preserved?
- Are sensitive findings appropriately summarized?

### Usefulness

- Is the report proportional to the task?
- Can the user understand what happened?
- Are recommendations distinct from completed work?
- Is the next step clear when needed?

## 17. Final non-negotiable rules

- Report actual work, not intended work.
- No material execution claim without evidence.
- No invented commands, files, timestamps, approvals, test results, metrics, or citations.
- No hidden failures or undisclosed incomplete work.
- No misattribution of pre-existing changes.
- No unnecessary execution to improve the report.
- No exposure of secrets or confidential data beyond what is necessary.
- No assumption that a tool action succeeded without confirmation.
- No claim that this skill is automatically loaded by every agent framework; loading depends on the host framework and its configuration.
- Follow higher-priority system, developer, safety, and user instructions.

**NO FALSE SUCCESS. NO HIDDEN FAILURES. NO CLAIMS WITHOUT EVIDENCE.**

The purpose of Universal Reporting is not to make agents sound productive. It is to make their work understandable, verifiable, and accountable.
