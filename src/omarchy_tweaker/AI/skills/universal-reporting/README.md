# Universal Reporting v1.0.0

A domain-independent execution, accountability, and reporting standard for AI agents.

## What it does

Universal Reporting helps agents communicate:

- What the user requested.
- What the agent actually did.
- What changed or was produced.
- What evidence supports the result.
- What was validated and what was not.
- What risks, failures, limitations, or side effects remain.
- What should happen next.

It is designed for coding, research, analysis, document creation, operations, administration, planning, communication, monitoring, recovery, and other actionable work.

## Design

The framework separates four concerns:

1. **Task type** — what kind of work is being done.
2. **Reporting level** — how much detail and accountability is appropriate.
3. **Execution status** — whether the requested work was performed.
4. **Validation status** — whether the result was checked and what the checks showed.

Templates are composable modules. An agent can combine investigation, modification, validation, and handoff without being forced into one rigid industry-specific report.

## Repository layout

```text
universal-reporting/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── LICENSE
├── references/
├── templates/
└── examples/
```

## Installation

Copy `SKILL.md` into the skill location supported by your agent framework. If the framework supports bundled references, include the `references/`, `templates/`, and `examples/` directories alongside it.

**Important:** Skill discovery and reference-file loading are framework-specific. This package does not guarantee automatic loading in every agent or application. Check the host framework's skill installation and activation rules.

## Usage

The skill is intended to guide the agent automatically on actionable tasks. If a user requests a specific reporting style, accommodate it unless it conflicts with higher-priority requirements or evidence integrity.

For best results:
- Keep `SKILL.md` available to the agent.
- Keep the supporting directories in the same skill package.
- Use the universal template as the baseline.
- Select only relevant modules.
- Use the examples as demonstrations, not fixed output requirements.

## Core guarantees

- No invented execution or validation claims.
- Execution and validation statuses are separate.
- Reports are proportional to task risk and complexity.
- Recommendations are not presented as completed actions.
- Existing user work and sensitive information are protected.
- Tool and environment limitations are disclosed.

## Versioning

See [CHANGELOG.md](CHANGELOG.md).
