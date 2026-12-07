# Change Attribution and State Comparison

## Initial state

When relevant and possible, inspect the state before making changes. This may include repository status, file contents, data counts, configuration, service state, or other baselines.

Do not claim that a baseline exists if it was not recorded.

## Change classifications

- ADDED / CREATED
- MODIFIED
- DELETED / REMOVED
- RENAMED
- MOVED
- GENERATED
- UNCHANGED
- UNTRACKED
- NOT VERIFIED

Use the labels that fit the environment.

## Attribution

Distinguish:
- Changes made by the current agent during this task.
- Pre-existing user or system changes.
- Changes made by another actor or agent.
- Changes whose origin is unknown.

Never attribute every observed change to the current task by default.

## Git-specific guidance

When Git is available and relevant, inspect only as needed:
- Initial and final `git status --short`.
- Relevant diff or diff summary.
- Current branch.
- Relevant commit information.
- Staged, unstaged, and untracked changes.

Do not reset, clean, discard, stage, commit, or push merely to simplify reporting. Do not claim a commit or push occurred without confirmation.
