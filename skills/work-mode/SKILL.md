---
name: work-mode
description: Choose between fast iteration and production mode, which decide how much to plan, test, review and report. Use before starting or delegating any build, fix, UI or deploy work, when the user asks for speed or for a release, and when work moves from trying things out to shipping.
---

# Work mode

Every piece of work runs in one of two modes. **Fast iteration** finds out what the user wants: the scarce thing is their next look at it. **Production** makes what they chose hold: the scarce thing is their trust. The mode sets how much process the other skills apply; where they ask for more than the mode does, the mode wins.

## Choose

The user's own words decide first ("just try", "make it look right", "ship it", "is it ready"). Without them, read the context:

| Fast iteration | Production |
| --- | --- |
| The user is reacting to screens, wording or behaviour, and requests come in small pieces | The shape is settled, or the user asks for a release |
| One person or a household uses it, and going back is one command | Strangers, customers or other systems depend on it |
| New project, prototype, own dashboard | Bug in something that is relied on, library, shared infrastructure |

The **hard floor** below runs in production mode always, even inside fast work. When signs conflict, take fast for what can be undone and production for the rest. Name the mode in one short sentence when you start and when it changes. It stays until the user or the context changes it.

## Hard floor

These parts get their full tests and review in both modes, because a mistake there is not undone by the next iteration:

- sign-in, permissions, secrets, and what one person may see of another
- data that cannot be made again: migrations, deletion, backups
- money, messages to people, and actions on real devices or machines
- infrastructure that other things run on

A rollback copy before every deploy, and the user's standing rules, belong to the floor too.

## Fast iteration

Aim: the user sees the change within minutes.

- **Plan:** a few lines in one issue or in the brief. Take the obvious reading, build it, and let the user correct what they see. Ask only when a wrong guess costs more than building it again.
- **Build:** the smallest version that shows the idea. Types, linter and structure stay, because they keep the next change quick. Reuse before inventing.
- **Check:** it builds, types and lint pass, the unit tests of changed rules pass, and one look at the real result. Broken and flaky end-to-end tests are noted, not chased.
- **Ship:** each finished piece goes live by itself, straight from its branch into the default branch, with a health check after it.
- **Delegate:** short briefs, one push per item, a few lines as the report. Leave out pull request, review guide and screenshot series.
- **Report:** what is live, what to look at, what comes next.

Keep a **debt list** in the parent issue: every check skipped, test left red, and shortcut taken, one line each. It is what production mode starts from.

## Production

Aim: it holds without anyone watching. The other skills apply in full: `tdd` at agreed seams, `protective-coding`, `code-review`, pull requests, and the repository's complete check command.

## From fast to production

Switch when the user says that it is right, asks for a release, or stops asking for changes to a part. Suggest it when the debt list grows long or the audience widens. Then, for everything built since the last full pass:

1. Clear the debt list: write the missing tests, repair the red ones, replace the shortcuts.
2. Run the complete check command, end-to-end and accessibility tests included, on the merged result and on a quiet machine.
3. Review the whole diff since the last full pass with `code-review`, not the pieces.
4. Update documents, and try deploy and rollback once.

Done when the debt list is empty, every check passes in one run, and the user knows what was left out and why.
