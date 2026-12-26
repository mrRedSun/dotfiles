---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base), committed or not, along three axes: Correctness (does the code work: bugs, edge cases, data loss, security, regressions?), Spec (does it match what the originating issue/spec asked for?), and Standards (does it follow this repo's documented coding standards?). Runs the reviews in parallel sub-agents and reports them side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to \"review since X\"."
---

In fast iteration (`work-mode` skill), review only that skill's hard floor; review the whole diff when the work moves to production.

Three-axis review of everything that changed since a fixed point the user supplies, including work that is not committed yet:

- **Correctness**: does the code work, in every case it can meet?
- **Spec**: does the code faithfully implement the originating issue / spec?
- **Standards**: does the code conform to this repo's documented coding standards?

Each axis runs as its own **parallel sub-agent** so they don't pollute each other's context, then this skill aggregates their findings. Correctness always runs, whether or not there is a spec or a standards document.

## Process

### 1. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, ask for it.

Capture the review commands once. The diff compares the work tree with the merge-base, so it holds committed, staged, and unstaged changes together:

```sh
root=$(git rev-parse --show-toplevel)
base=$(git merge-base <fixed-point> HEAD)
git -C "$root" diff "$base"                                # tracked files
git -C "$root" ls-files --others --exclude-standard        # untracked files: read each one in full, all of it is new
git -C "$root" log --oneline "$base"..HEAD                 # commits
git -C "$root" status --short                              # what is staged and what is not
```

A file with a mark in both status columns (`MM`, `AM`) has a staged version that differs from the work tree: read that one with `git diff --cached` too, because it is what the next commit takes. These commands leave the index as it is. `git add`, even with `-N`, would change what the user has staged.

When the user asks for a branch or PR that isn't checked out, or for commits only, the work tree isn't part of the review: use `git diff <fixed-point>...<head>`, and have the sub-agents read the surrounding code at `<head>` (`git show <head>:<path>`).

Before going further, confirm that the merge-base resolves and that there is something to review: a non-empty diff or an untracked file. A bad ref or an empty review should fail here, not inside three parallel sub-agents.

### 2. Identify the spec source

Look for the originating spec, in this order:

1. The issue linked from the commit messages, the branch name, or the PR description (`#123`, `Closes #45`, GitLab `!67`, `ABC-123`). Read it with its comments: `gh issue view <n> --json title,body,comments` on GitHub, the forge's own CLI elsewhere (`glab issue view <n> --comments`), or the harness's issue tool for a separate tracker.
2. A path the user passed as an argument.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. If nothing is found, ask the user where the spec is. If they say there isn't one, the **Spec** sub-agent will skip and report "no spec available".

### 3. Identify the standards sources

Anything in the repo that documents how code should be written, such as `CODING_STANDARDS.md` or `CONTRIBUTING.md`.

The Standards axis also always carries the **protective rules**: the `protective-coding` skill. A breach is a hard violation, unless the repo has documented a different rule. Check its "Done" list against the diff, and always report a weakened lint or compiler setting, a suppression without a reason, or a check removed from CI, because tooling cannot report its own removal.

On top of both, it carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind the smells:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → keep one exhaustive match over a discriminated union, or one map, that both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### 4. Spawn the sub-agents in parallel

Run them in this work tree, not in an isolated copy, because uncommitted changes exist only here. Tell each one to leave the files and the index unchanged.

**Correctness sub-agent prompt** should include:

- The review commands with the base filled in, and the commit list.
- One paragraph on what the change is meant to do, from the spec, the PR description, or the commits.
- The absolute path of [`../interrogate/references/rubric.md`](../interrogate/references/rubric.md), to read its Correctness, Root Causes, and Security sections as a checklist.
- The brief: "Find the bugs in this change: wrong logic, edge cases, error and failure paths, concurrency, data loss, security holes, and regressions in callers of anything whose behaviour, signature, or output changed. The diff is where you start, not where you stop: open the changed files, find the callers, and trace each suspicion through the surrounding code before you report it. Drop it when the code rules it out. For each finding give the file and line, a concrete failure scenario (this input or state → this wrong result), and the code that proves it. Leave style and conventions to the other reviews. Order by severity, one short paragraph per finding. If you find no bug, say so and list what you checked."

**Standards sub-agent prompt** should include:

- The review commands with the base filled in, and the commit list.
- The list of standards-source files you found in step 3, **plus the smell baseline from step 3** pasted in full (the sub-agent has no other access to it).
- The instruction to load the `protective-coding` skill first, or the absolute paths of its `SKILL.md` and `LANGUAGES.md` when the sub-agent has no Skill tool.
- The brief: "Report, per file/hunk where relevant, (a) every place the diff violates a documented standard: cite the standard (file + the rule); (b) every breach of the protective rules: name the rule and quote the hunk; and (c) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls: documented-standard and protective-rule breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides both the protective rules and the baseline. Skip anything tooling enforces, but report any change that weakens the tooling. Under 400 words."

**Spec sub-agent prompt** should include:

- The review commands with the base filled in, and the commit list.
- The path or fetched contents of the spec.
- The brief: "Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding. Under 400 words."

If the spec is missing, skip the Spec sub-agent and note this in the final report.

### 5. Aggregate

Present the reports under `## Correctness`, `## Spec`, and `## Standards` headings, verbatim or lightly cleaned. Do **not** merge or rerank findings, because the axes are deliberately separate (see _Why three axes_).

End with a one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent.

## Why three axes

A change can pass on every other axis and still fail on one:

- Code that follows every standard and the spec, but loses data when a write fails → **Correctness fail.**
- Code that works and follows every standard, but implements the wrong thing → **Spec fail.**
- Code that does exactly what the issue asked, but breaks the project's conventions → **Standards fail.**

Reporting them separately stops one axis from masking another.
