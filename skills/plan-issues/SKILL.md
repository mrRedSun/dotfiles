---
name: plan-issues
description: Grill a feature into shared understanding, then plan it as GitHub issues that another person or agent can pick up cold, with scope, acceptance criteria, and dependencies. Use when the user asks to build or change something in a repository on GitHub, when planning a new project or its next phase, and when resuming, delegating, or handing off work that has issues.
---

# Plan issues

In fast iteration (`work-mode` skill), write one short issue per round and start; the grilling, the ticket list and its approval apply in production mode, and to features the user has not asked for.

The issues are the plan. An issue is **cold** when someone who has only the repository and that issue can finish the work: no chat, no memory of this session, no question to ask first. Every issue you write is cold, and stays cold while the work moves.

Sort the request first:

- **Small fix:** one pull request, and no decision that is the user's to make. A bug, a wording change, a style correction. Skip steps 2 and 4: write its issue and carry on with the work.
- **Feature:** everything else. It passes two gates, both the user's: the grilling (step 2) and the ticket list (step 4). Issues are created and work starts after the second gate.

A message with several requests is sorted request by request. When you cannot tell which one it is, it is a feature.

## 1. Survey

Read the repository's plan, ADRs, glossary, and its issues and pull requests, open and closed. Reuse what covers part of the request: edit that issue instead of opening a second one. When a plan document already lists the tasks, move the tasks into issues and leave the document with the goals and a link.

A new project needs its repository first. Create it with the owner's default visibility, private when none is stated. Its first slice includes the strict check command and the CI gate from the `protective-coding` skill. An existing repository without them is a gap: propose an issue for it.

Done when each part of the request maps to an existing issue or to a gap.

## 2. Grill

Call the Skill tool for `grilling` and `domain-modeling`, and interview the user about the feature: what it is for, how it behaves at the edges, what is out of scope, and at which **seams** (the public interfaces where behaviour is observed) it will be tested. Prefer seams that existing tests use.

A question that only something runnable can answer, such as how a screen should feel, gets a throwaway prototype. Bring the answer back here.

Done when every decision the first slices depend on is settled, and the user has confirmed your summary of them.

## 3. Slice

Cut the gaps into **tracer bullets**: each issue is one pull request that leaves the default branch working and has a result somebody can see or run. Work that fits one pull request is one issue. Larger work gets a parent issue that holds the goal, the decisions that bind all slices, the test seams, and what is out of scope; the slices are its sub-issues.

A decision that has to wait is an issue of its own: the question, the options with their costs, your recommendation, and who decides. It blocks the slices that need the answer, and only those.

For a later phase whose details depend on earlier results, write one issue with the goal and what has to be known first. Slice it when it is next.

### Edges

A is **blocked by** B when A cannot start, or cannot be verified, without B's merged result: a contract, a schema, a decision. Preferred order goes in the parent's text. An edge on a parent does not reach its sub-issues, so put it on each one that needs it. Two slices that would edit the same code heavily get an edge or a different cut.

Done when at least one issue is unblocked, there is no cycle, and each edge can name what crosses it.

## 4. Show the ticket list

Give the user a numbered list: each slice's title, what it delivers, and what blocks it. Ask whether the cut is right, and which slices to merge, split, or drop. Revise until the user approves the list.

Done when the user has approved it in their own words. Silence is not approval: end the turn and wait.

## 5. Write each issue

Title: the result, in plain words ("Admins can revoke an invite"). Body:

```markdown
## Outcome
What is true for whom when this is done, and why it matters.

## Context
Links to the code, documents, ADRs, and earlier pull requests to read first, and what each one tells you.
Decisions already made, with the reason, and who made them.

## Scope
- What to build or change, exactly: behaviour, names, limits, error cases, the files or modules to start in.

Out of scope: what a reader might add, and the issue that covers it.

## Dependencies
- Blocked by #12: needs its `InviteStore` contract.

## Acceptance criteria
- [ ] One observable fact per line, with the command or the steps that show it.

## Test seams
The public interfaces to test at, as agreed in the grilling.

## Notes
Traps, failed approaches, access that is needed and where it is described.
```

Leave out a section that has nothing to say. Translate what the user asked for into neutral requirements and criteria in your own words, keep every detail of it, and mark your assumptions as assumptions. Their chat messages stay private: "Decided by the owner on 2026-03-01: comments are not folded" is enough. Issues are read by everyone with access to the repository: name where a secret or a private address is kept, never its value.

Then read each issue cold: list what the reader would have to ask or guess, and write the answers in. Open every link as that reader: a local branch, a scratch file, or a private note has to be pushed or written into the issue first. Done when that list is empty for every unblocked issue.

## 6. Create them

Create parents first and blockers before what they block, so that every number exists when it is needed; edit in the numbers of issues that came later. Record the relations in GitHub's own fields as well as in the text, because the fields are what tools read:

```sh
gh issue create --title "…" --body-file issue.md --parent 10 --blocked-by 12,13
gh issue edit 14 --add-blocked-by 12
gh issue view 14 --json number,title,parent,blockedBy,blocking,subIssues
```

Use the labels and milestones the repository already has. Done when the relations read back from GitHub match the ones you drew. Tell the user the list, with links, what can start now, and which decisions wait for them.

## 7. Build

- **One feature in progress per repository.** A new feature is grilled and planned while the current one is built, and its slices start when the current one has shipped or the user puts it first. Small fixes may go alongside.
- **At most three agents at a time** per repository, on unblocked slices. Finished work waiting for review comes before a new launch.
- **A fresh context for each slice.** Its agent gets the issue's URL, and builds with the `tdd` and `protective-coding` skills at the agreed seams.
- **One thread per feature.** When the feature has shipped, the thread is finished, and the next feature starts in a new one.

The issues hold the status: what is running, what is next, what failed. Keep no second copy in notes or memory.

## 8. Keep them cold

- **Start:** take an unblocked issue, assign it, and comment with the branch. When you delegate it, the issue's URL is the task; the brief adds only what concerns this run, such as permissions and the report you want.
- **Change:** when scope or a decision changes, edit the body, and say in a comment what changed and why.
- **Discover:** work outside the scope becomes a new issue with its edges.
- **Stop:** whenever work pauses before the merge, comment with the branch and last commit, which criteria are met, what is left, what failed, and the next step.
- **Finish:** the pull request says `Closes #14`, and carries its changelog line where step 9 asks for one. After the merge, check every criterion, see that the issue closed, and look at what it unblocked. Close the parent when its own outcome holds, then suggest that the user runs `/retro` in this thread, so that repeated mistakes become checks or written rules.

## 9. Release

For projects that make releases. A project's own rules win over these.

- **While building:** a pull request with something a user can notice adds one sentence under `## Next` in `CHANGELOG.md`, about what they notice, in their words and without names of files, libraries or pull requests. Every other pull request leaves the file as it is.
- **At the release:** choose the number by the project's rule and turn `## Next` into that version with its date, above the older ones. Bring it to about five lines by joining what belongs together.
- **No changelog yet:** the next release starts one, at its own version. Older versions are filled in when the owner asks.
