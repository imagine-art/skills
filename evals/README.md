# Evals

Test scenarios for the skills. **Dev-only**: not shipped to end users.

## Why

Skill behavior is defined in plain markdown. Plain markdown drifts. Without a fixed set of scenarios and a scoring rubric, every edit is a hope.

Evals exist to:

1. Catch regressions after a `SKILL.md` edit (mode selection, routing between skills, the plan-before-spend rule).
2. Validate decisions with data before they become defaults.
3. Onboard contributors: reading worked scenarios is faster than reading every `SKILL.md`.

## How

There is no automated runner yet. To run a round:

1. Read [`scenarios.md`](./scenarios.md): user requests and expected agent behavior.
2. Run each scenario in a fresh agent session with the skills installed and the ImagineArt MCP connected.
3. Score by the rubric in `scenarios.md`.
4. After 3 or more rounds with stable results, write the findings down before changing defaults.

## Round vs scenario

- **Round**: a snapshot of the skills at one commit, scored against the full scenario set.
- **Scenario**: one user request, the expected behavior and a scoring rubric.

## When to add new scenarios

Add a scenario when:

- A bug was caught only by a manual test, so it is caught next time.
- A new skill or mode ships: write the scenario before the PR merges.
- A user reports unexpected behavior: write the scenario as part of triage.

Don't add scenarios that test internals. Test what the user sees.

## Round template

When recording a round, capture:

- Commit SHA being tested.
- Date.
- Score per scenario (pass / fail / partial).
- Failure mode if not passing.
- Credits spent and time to result.

Compare round over round. A regression of more than 15% on score, or more than 2x on time or credits, means revert and investigate.
