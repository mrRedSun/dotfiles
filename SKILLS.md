# AI Skills

These are the reusable, project-independent skills included in this repository.

| Skill | Use it for |
| --- | --- |
| `architect` | Design types, signatures, and module boundaries before implementation. |
| `arena` | Generate parallel solutions, select a base, and merge the strongest parts. |
| `blast-radius` | Find what a change could break outside the diff and verify its key safety assumption. |
| `bro` | Re-pitch the previous response with enough context and plain language. |
| `code-review` | Review committed and uncommitted changes for bugs, against the originating spec, and against documented coding standards, with parallel sub-agents. |
| `delegated-work` | Prove that delegated agents started, watch them, and clear stalls and rate-limit holds. |
| `diagnosing-bugs` | Reproduce, narrow, instrument, fix, and verify difficult bugs. |
| `domain-modeling` | Challenge terminology, keep `GLOSSARY.md` current, and record hard-to-reverse decisions as ADRs. |
| `grill-me` | Manually start a grilling session (`/grill-me`). |
| `grill-with-docs` | Grill a design while recording terms in `GLOSSARY.md` and decisions in ADRs (`/grill-with-docs`). |
| `grilling` | Stress-test a plan through focused rounds of questions. |
| `handoff` | Turn the current work into a continuation document for another agent. |
| `how` | Explain runtime flow, ownership, and architecture in an unfamiliar codebase. |
| `interrogate` | Run independent adversarial reviews and synthesize their findings. |
| `plan-issues` | Grill a feature, get its ticket list approved, and plan it as GitHub issues that anyone can pick up. |
| `protective-coding` | Write and review code with strict lints, discriminated unions, a functional core, and parsing at boundaries. |
| `resolving-merge-conflicts` | Resolve Git merge or rebase conflicts while preserving intent. |
| `retro` | Review a finished session and propose environment fixes: checks, navigation pointers, standards (`/retro`). |
| `review-guide` | Publish a redrop review guide for a PR or MR, give its link to the developer, and read their answers. |
| `show-me-your-work` | Keep a decision log for long-running or unattended work. |
| `swarm` | Split work across parallel agents and combine their findings. |
| `tdd` | Build features and fix bugs test-first, one slice at a time, at agreed seams. |
| `teach` | Combine how and why into one clear explanation. |
| `technical-writing` | Write and review concise, structured technical documentation. |
| `why` | Investigate the historical reason for code or design decisions using available evidence. |
| `wizard` | Generate an interactive script that walks a person through steps only they can do, such as dashboards and secrets. |
| `work-mode` | Choose between fast iteration and production mode, and move work from one to the other. |
| `writing-for-agents` | Write skills and other agent-facing instructions, including `AGENTS.md`. |

## Using the Skills

The `redrop` skill is not in this repository: the redrop CLI ships and updates it (`redrop skill install`, refreshed by `redrop self-update`). `./scripts/common/ai-skills.sh` installs it when the CLI is present.

Run `./install.sh` to sync the skills as part of the normal dotfiles setup. It links each `skills/<name>` directory into Claude Code and into the shared Codex/OpenCode skill directory. To sync only the skills, run `./scripts/common/ai-skills.sh`.

Each skill's full instructions and any supporting files live under `skills/<name>/`.
