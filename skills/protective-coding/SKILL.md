---
name: protective-coding
description: Protective coding rules - strict lints as errors, discriminated unions, functional core, parsing at boundaries. Use before writing or changing code in any language, when designing types or errors, when reviewing a diff, and when setting up or changing a repository's linter, type checker, or CI checks.
---

# Protective coding

These rules hold in both modes of the `work-mode` skill. Fast iteration only shortens the tests and the check command, as described there.

Make the wrong program fail to compile, then fail to lint, then fail a test, and only then fail at runtime. Put each rule at the **earliest** of those gates that can hold it. A rule that lives only in prose or in someone's memory is a gap to close.

Read the section for your language in [`LANGUAGES.md`](LANGUAGES.md) before the first edit: it names the settings, lints, and idioms that carry these rules.

**Precedence.** A rule the repository has written down (its standards, ADRs, linter config) wins over this skill. Surrounding code that merely happens to be loose does not: write new code to these rules, and convert what you touch when the behavior stays the same.

## Lints

- **Strictest mode, zero warnings.** The type checker runs in strict mode, the linter with type-aware rules, and every finding is an error, locally and in CI. The formatter is a check too.
- **One command.** The repository has a single check command that runs format, lint, types, and tests. CI runs that same command, and it is a required check. Run it before you call any change done.
- **Fix the code, keep the rule.** A finding is resolved in the code. When the rule is truly wrong for one line, suppress that one rule in the smallest scope that covers it, with the reason beside it. Turning a rule down for a file or the whole repository is the user's decision: ask, with the finding and the cost of fixing it.
- **Turn lessons into lints.** When a review or a bug shows a mechanical mistake (a banned call, an import across a layer, a missing case), add the lint rule that catches it in the same change.
- **Adopt with a ratchet.** A new repository gets the full setup in its first commit. In an existing one with many findings, record the present findings in the linter's baseline, or apply the strict rules to new and changed files, so the count can only fall. That setup is its own pull request, apart from feature work.

## Types

- **Make illegal states unrepresentable.** Alternatives are a **discriminated union** whose cases each carry exactly the data valid in that case. Two booleans, or several optional fields that are only valid together, are a union waiting to be written:

  ```typescript
  // Allows loading with an error, and success without data
  type Load = { loading: boolean; error?: LoadError; data?: User };

  // Four states, each complete
  type Load =
    | { kind: "idle" }
    | { kind: "loading" }
    | { kind: "failed"; error: LoadError }
    | { kind: "loaded"; data: User };
  ```

- **Match exhaustively.** Handle every case by name and let the compiler or a lint prove that none is missing, so a new case breaks the build at each place that must decide. A catch-all branch is for input that is open by nature, such as a foreign status code.
- **Name the domain.** Ids, money, units, and validated strings get their own types (branded type, newtype, value class) with one constructor that validates. Swapping two arguments should fail to compile.
- **Absence is explicit.** Use the optional type only where absence means something, and handle it where it arises. Use narrowing in place of casts, non-null assertions, and `any`.

## Functional core

- **Pure core, thin shell.** Decisions are pure functions from values to values. I/O, time, randomness, and global state live in a thin outer layer that reads, calls the core, and performs what the core decided. The core takes the clock and ids as arguments.
- **Immutable by default.** Values, fields, and parameters are read-only; a change produces a new value. Local mutation inside a function is fine when it is clearer or measurably faster and no caller can see it.
- **Transform, compose.** Prefer mapping, filtering, and folding small named functions over accumulating state in loops, and composition over inheritance. Use what the language and the project already offer: a plain loop beats an imported functional library or a clever point-free chain.
- **State machines are data.** Model a workflow as a union of states and a function `(state, event) -> state`.

## Boundaries and errors

- **Parse, don't validate.** Everything from outside (requests, responses, environment, files, database rows, messages, model output) enters as unknown and goes through one schema or parser that returns a domain type or an error. Types generated from a schema describe a hope until something checks them at runtime.
- **Trust inside.** After parsing, the core relies on its types. A second null check or a fallback deep inside hides the broken invariant: move the guarantee into the type.
- **Expected failures are values.** What a caller can act on (not found, conflict, invalid input, timeout) is part of the return type, as a result or error union in the language's own idiom, and is matched exhaustively. Bugs and broken invariants crash loudly with context.
- **Every error is handled or passed on.** Handling means a decision: recover, translate, or report. Keep the cause when you wrap.
- **Bound the outside world.** Every external call has a timeout and a cancellation path. Retries are limited, and only for idempotent operations. Queues, page sizes, and input sizes have limits.
- **Let the database protect itself.** Not-null, unique, foreign-key, and check constraints state the invariants. Changes that belong together share a transaction.

## Tests

Test the pure core with plain values and no mocks. Where a rule holds for all inputs (round trips, ordering, idempotence, totals), write a property test. Give each parser malformed input as well as valid input. The `tdd` skill covers the loop.

## Done

Go through the diff once more. The work is done when all of these hold:

- The repository's check command passes with zero warnings, and the diff weakens no rule, except where the user decided so.
- Each new suppression, cast, and catch-all branch has its reason beside it.
- Each new set of alternatives is a union and is matched exhaustively.
- Each new external input is parsed at the edge, and each new external call has a timeout.
- Each new business decision can be called in a test without I/O.

If the repository has no lint, type, or CI gate, say so in the report and propose the setup.
