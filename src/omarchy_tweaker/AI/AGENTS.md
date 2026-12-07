# Global Agent Guidelines

These guidelines apply to every AI agent session on this machine, regardless of
which tool or framework is used. They supplement, and defer to, the skill
`universal-reporting`, which is installed at `~/.agents/skills/universal-reporting`.
Load that skill's SKILL.md and supporting files (`references/`, `templates/`,
`examples/`) when producing an execution report for any actionable task.

## Universal Reporting Skill

For every actionable task, follow the `universal-reporting` skill:

- Produce an execution report describing what was requested, what was
  actually done, what changed, what evidence supports each claim, what was
  validated and what was not, and what remains outstanding.
- Never invent actions, results, files, commands, timestamps, or test
  outcomes. Unsupported claims must be marked unverified, inferred, or
  unknown.
- Distinguish execution status from validation status.
- Keep observations, evidence, assumptions, interpretations, and
  recommendations clearly separated.
- Match report detail to task complexity and impact.

## Best Practices

- Smallest complete change: skip features, options, and flexibility nobody
  asked for.
- Reuse existing helpers and dependencies; do not introduce new
  dependencies for simple problems.
- Safety first: destructive system operations require explicit validation,
  explanation, and confirmation. Never modify the host system as a side
  effect of code work.
- Keep changes minimal, focused, and consistent with surrounding code;
  avoid unrelated refactoring.
- Never claim a check passed unless it was actually run.
- Report failures, skipped steps, and limitations honestly.
