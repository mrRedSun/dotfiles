---
name: interrogate
description: "Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test this code\", \"find blind spots\", or \"tear this apart\". Multiple LLM reviewers challenge changes from independent angles."
disable-model-invocation: true
---

# Interrogate

Spawn independent reviewers to adversarially review code changes. Each one gets its own review lens and its own context, and none sees another's findings. The adversarial signal comes from that independence. Two reviewers who reach the same finding from different lenses are high-confidence signal; a finding from one reviewer is worth reading, and stands or falls by its evidence.

The deliverable is a synthesized verdict. Do NOT auto-apply changes.

## Step 1, Determine Scope

Identify what to review from context:

- If the user points at specific files or a diff, use that
- If on a feature branch, run `git diff main...HEAD` (or the appropriate base branch) for the full changeset
- If the user's message references recent work, gather the relevant files

Package the diff (or file contents) plus any surrounding context files the reviewers need to understand the code.

## Step 2, State the Intent

Before spawning reviewers, state the intent explicitly. What is this code trying to accomplish? Derive this from:

- The user's message
- Commit messages
- PR description if one exists
- The code itself

Write one clear paragraph. Reviewers challenge whether the work achieves the intent well, not whether the intent itself is correct. If you're unsure about the intent, ask the user before proceeding.

## Step 3, Spawn Reviewers

Launch all reviewers in a single message using the Task/Agent tool, one per table row below. Claude Code exposes only Claude-family models, so adversarial diversity comes from independent contexts and distinct review lenses rather than model families.

| Subagent | Lens | Material for the lens | Default model |
|----------|------|-----------------------|---------------|
| Reviewer A | Structure: does the change fit the system, and is its complexity earned? | Rubric: Structural Integrity, Complexity Budget. All of `references/code-quality-review.md` | `sonnet` |
| Reviewer B | Correctness: does it do what the intent says, in every case? | Rubric: Correctness | `opus` |
| Reviewer C | Causes and proof: does it fix the real problem, and would a test notice if it didn't? | Rubric: Root Causes vs. Symptoms, Verification | `sonnet` |
| Reviewer D | Attack and failure: what happens with hostile input, a crash halfway, or two callers at once? | Rubric: Security, and the error, idempotency, and concurrency points of Correctness | `opus` |

For each reviewer:
- `subagent_type`: `general-purpose`
- `model`: the table default
- Read-only: tell it in the prompt to change no files

If a model name is rejected when you try to spawn the subagent, pick the closest valid one from the error message (prefer the highest-reasoning tier of the same family), and name the model you used in the verdict. Do not block the review on it.

Read `references/reviewer-prompt.md` and fill in the template with:
1. The stated intent
2. The diff or file contents
3. The reviewer's lens from the table
4. The material for that lens, copied from `references/rubric.md` and, for the structure lens, `references/code-quality-review.md`

Intent and code are the same for all reviewers; the lens and its material differ.

Each reviewer produces structured findings as described in the prompt template.

## Step 4, Synthesize

As results come back, build a unified picture:

1. **Parse all findings** from the reviewers
2. **Identify consensus**. Findings raised by 2+ reviewers independently are highest signal. Count reviewers, not models: two reviewers on the same model are two reviewers, but they share blind spots, so agreement across models weighs more.
3. **Identify single-reviewer findings**. The lenses differ, so many real problems are seen by one reviewer only. Weigh the evidence, not the count.
4. **Deduplicate**. Different reviewers may describe the same issue differently. Merge these and note which reviewers raised it.
5. **Note disagreements**. If one reviewer flags something and another explicitly says the opposite, that's useful context for the verdict.

## Step 5, Lead Judgment

You are the lead reviewer, a pragmatic senior engineer, not a neutral aggregator.

Read `references/lead-judgment.md` for the full framework. Reviewers only see a slice of the codebase. You have the full context (the goal, the constraints, the timeline, which tradeoffs were already considered). Use that context aggressively.

Categorize every finding using these buckets:

- **Act on**. Real issues affecting correctness, security, or maintainability given the actual goals. These would block a real PR.
- **Consider**. Legitimate points, but you're not sure they outweigh the cost of addressing them right now. Worth the user's attention.
- **Noted**. Technically valid but not actionable. Context-dependent, premature optimization, or low-impact given the current stage.
- **Dismissed**. Wrong, nitpicky, or missing context. Brief explanation why.

For each finding, include:
- Which reviewer(s) raised it
- The category (act on / consider / noted / dismissed)
- A one-line rationale for the categorization

## Output Format

Present the verdict in this structure:

### Intent
> [The stated intent paragraph from Step 2]

### Reviewers
- Reviewer [label]: [lens], [model name], [N findings] (one bullet per reviewer)

### Act On
[Findings that should be addressed. For each: description, which reviewers raised it, why it matters.]

### Consider
[Findings worth thinking about. For each: description, which reviewers raised it, tradeoff involved.]

### Noted
[Valid but low-priority. Brief list.]

### Dismissed
[Rejected findings with brief rationale. This shows the user what was filtered out and why, so they can override your judgment if they disagree.]

### Agreement Map
[Where did reviewers agree, where did they diverge, and what does the pattern of agreement/disagreement tell us?]
