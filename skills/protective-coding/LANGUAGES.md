# Language settings

Read only the sections you need. The settings are the target for a new repository and the direction of the ratchet for an existing one. Keep the linter the project already uses and turn on its equivalent of these rules. Check names against the current docs of the installed version, since rules get renamed.

## TypeScript

**Compiler:** `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitReturns`, `noImplicitOverride`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`.

**ESLint:** typescript-eslint's `strictTypeChecked` and `stylisticTypeChecked`, run with `--max-warnings 0 --report-unused-disable-directives`. Add what those presets leave out:

- `switch-exhaustiveness-check`, with `requireDefaultForNonUnion: true` and `allowDefaultCaseForExhaustiveSwitch: false`
- `consistent-type-assertions` with `assertionStyle: "never"` (`as const` stays allowed)
- `strict-boolean-expressions`
- `no-param-reassign` with `props: true`, and `prefer-const`
- `@eslint-community/eslint-comments/require-description`
- `no-restricted-imports` or a boundaries plugin, to keep I/O out of the core

**Idioms:** unions discriminated on a literal `kind`, over `enum`. `readonly` fields and `ReadonlyArray`. `satisfies` to check a literal without widening it. `unknown` in `catch` and at every edge, parsed with the project's schema library (Zod, Valibot), with the type inferred from the schema. Branded types for ids, created only by their parser. Return `{ ok: true; value: T } | { ok: false; error: E }` for expected failures.

**React:** one union for each piece of view state. Derive during render what can be derived. Reducers and selectors are pure and tested without rendering.

## Go

**golangci-lint**, beyond its defaults: `exhaustive`, `gochecksumtype`, `errorlint`, `nilerr`, `nilnil`, `wrapcheck`, `forcetypeassert`, `exhaustruct` (for domain types), `gochecknoglobals`, `bodyclose`, `noctx`, `contextcheck`, `gosec`, `revive`, and `nolintlint` with `require-explanation` and `require-specific`. Turn on `check-type-assertions` and `check-blank` for `errcheck`. Use `depguard` for the layer boundaries. Tests run with `-race`.

**Idioms:** a union is an interface with an unexported marker method, one struct per case, and `//sumtype:decl` above it, so that `gochecksumtype` proves each type switch complete. Defined types for ids and units (`type UserID string`) with a `ParseUserID` constructor. Keep fields unexported where the zero value is invalid. Pass values, and copy slices and maps at package boundaries. Typed or sentinel errors, wrapped with `%w`, matched with `errors.Is` and `errors.As`, and mapped to transport codes in one place. `context.Context` comes first in every call that does I/O. Plain loops are idiomatic.

## Rust

**Lints:** in `[workspace.lints]`, `unsafe_code = "forbid"` and Clippy `pedantic`, plus `unwrap_used`, `expect_used`, `panic`, `indexing_slicing`, `wildcard_enum_match_arm`, `as_conversions`, `let_underscore_must_use`, and `allow_attributes_without_reason`. CI runs Clippy with `--all-targets -- -D warnings`; tests may unwrap.

**Idioms:** enums with data, newtypes with private fields and `TryFrom`, one error enum per module or crate, `#[must_use]` on results that matter, and `match` without `_` on your own enums. Typestate where calling methods in the wrong order would be a bug.

## Python

**Checks:** pyright in `strict` mode or `mypy --strict`, with unnecessary ignores reported. Ruff with a broad selection, at least `E,F,W,I,B,UP,SIM,RUF,ANN,ASYNC,S,BLE,TRY,PGH,PT,RET,ARG`. Suppressions name their code.

**Idioms:** `@dataclass(frozen=True, slots=True)` cases joined as `A | B`, handled with `match` and closed with `assert_never`. `NewType` for ids, `Literal` for closed sets of strings, `Sequence` and `Mapping` for parameters. Pydantic or msgspec at the edges, and plain dataclasses in the core. Catch specific exceptions. In async code, use `TaskGroup` and `asyncio.timeout`.

## Kotlin

**Checks:** `allWarningsAsErrors`, detekt with type resolution (`UnsafeCallOnNullableType`, `UnsafeCast`, `TooGenericExceptionCaught`, `SwallowedException`), ktlint, and Android Lint with `warningsAsErrors`. Libraries use explicit API mode.

**Idioms:** `sealed interface` with data classes and data objects, `when` without `else`, `@JvmInline value class` for ids, `val` and read-only collections, and `copy` for changes. UI state is one sealed type exposed as a `StateFlow`. Rethrow `CancellationException`.

## Dart and Flutter

**Checks:** `strict-casts`, `strict-inference`, and `strict-raw-types` in `analysis_options.yaml`, on top of a strict lint set, with `dart analyze --fatal-infos` or `flutter analyze` in CI.

**Idioms:** `sealed class` with `final` subclasses and `switch` expressions without a wildcard. `final` fields and `const` constructors. Extension types for ids. JSON is parsed into domain types in the data layer, and `dynamic` ends there.

## Shell

**Checks:** ShellCheck on every script, with `external-sources=true` and all severities failing. `bash -n` catches syntax only.

**Idioms:** `set -euo pipefail`, quoted expansions, arrays for argument lists, `local` with the assignment on its own line when its exit status matters, `case` with an explicit error for unknown input, `mktemp` with a cleanup `trap`, and required inputs as `${NAME:?message}`. When a script needs data structures or real error handling, write it in one of the languages above.

## Other languages

Find the same things: the compiler's strictest mode, the linter with type-aware rules, the construct for a closed set of alternatives, and the check that proves a match complete. When the language has no such check, close the match with a branch that fails loudly.
