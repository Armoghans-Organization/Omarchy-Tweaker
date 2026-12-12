---
description: Contribution workflow, coding standards, and review expectations for Omarchy Tweaker.
icon: material/source-pull
subtitle: Workflow and standards
mermaid: true
---

# Contributing

Thanks for contributing to Omarchy Tweaker.

---

## Before You Change Anything

1. Read `AGENTS.md`
2. Read `pyproject.toml`
3. Understand the current implementation
4. Keep changes focused and safe

## Contribution Rules

- Prefer small, testable changes.
- Preserve existing behavior unless intentionally changing it.
- Do not run destructive system commands on a real machine for tests.
- Update docs when behavior/CLI changes.
- Add or update tests for meaningful changes.
- Keep system operations confirmation-gated and explicit.

## Recommended Workflow

```mermaid
flowchart TD
    A[Create branch] --> B[Make focused change]
    B --> C[Run lint/format/typecheck/tests]
    C --> D[Update docs]
    D --> E[Open PR]
```

## PR Checklist

- [ ] Code is typed and readable
- [ ] No unnecessary dependencies added
- [ ] Tests added/updated
- [ ] `uv run poe lint` passes
- [ ] `uv run poe typecheck` passes
- [ ] `uv run poe test` passes
- [ ] Docs updated (if needed)
- [ ] No secrets or machine-specific junk committed

## Commit Style

Use Conventional Commits where possible:

```text
feat(ui): improve startup plan panel
fix(dotfiles): renew broken symlink at destination
docs: restructure docs into sections
test(containers): cover caddy symlink replacement
```

## Good PR Scope Examples

- One bug fix + tests + doc note
- One CLI UX improvement + tests
- One docs section rewrite based on existing code behavior

## Avoid in PRs

- Mixing unrelated refactors with feature changes
- Claiming untested system behavior
- Adding dependencies without justification
- Editing generated artifacts unless the workflow requires it

## Reporting Issues / Security

- Use GitHub issues for bugs and feature requests.
- For vulnerabilities, follow the guidance in `docs/project/security.md` (private-first when possible).
