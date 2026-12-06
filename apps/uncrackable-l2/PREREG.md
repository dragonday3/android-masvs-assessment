# Pre-registration: MASTG UnCrackable App for Android Level 2

- Registered: 2026-12-06 (committed before any analysis of this app)
- App pin: OWASP/mastg commit 6ebc1aa2b280bffbf5832e0849f079ce44146b6e; see DATA/apps.yml for SHA-256
- Matrix pins: MASVS v2.1.0, MASTG v2.0.0 (matrix/PINNED.yml)
- Source of expected classes: the MASTG app description, verbatim: "This app holds a secret inside. May include traces of native code." (MASTG-APP-0004), nothing else. Only the first row below comes from that text and L2's mention of native code and of an anti-tampering mechanism in the MASTG credits line. **All other rows are AI-prior hypotheses** about what a crackme of this kind carries, not documentation. They are to be confirmed or refuted by analysis; a refuted row is reported as `missed`/`not-applicable`, not hidden.
- Scoring: **No CVSS.** UnCrackable apps are reverse-engineering challenges, not vulnerable applications. Outcome is recorded as `challenge solved by method X` (or `not solved`, with what was tried), mapped to MASVS-RESILIENCE (+ MASVS-CODE where relevant).
- Backend: No backend.

## Method (fixed in advance)
1. Static: jadx/apktool decompile, manifest review, string/constant review, native library review if a native library is present, with a free disassembler. Record whether the secret can be recovered statically.
2. Dynamic (phase 8, human operator): Frida-based bypass of whichever checks are found; record the method that finally yields the secret.

## Expected classes and results
| Hypothesised class | MASVS v2.1.0 control | Method | Result |
|---|---|---|---|
| Secret string recovered from the app (documented objective) | MASVS-RESILIENCE-3 | static first; dynamic if static alone fails | pending |
| Root / environment checks present (AI-prior hypothesis) | MASVS-RESILIENCE-1 | static; bypass is dynamic (phase 8) | pending |
| Debugger / dynamic-analysis detection present (AI-prior hypothesis) | MASVS-RESILIENCE-4 | static; bypass is dynamic (phase 8) | pending |
| Anti-tampering mechanism present (named in MASTG credits line) | MASVS-RESILIENCE-2 | static; bypass is dynamic (phase 8) | pending |
| Security-relevant logic in native code (documented: "traces of native code") | MASVS-RESILIENCE-3 | static (native library review) | pending |

Result values after testing: `found` / `missed` / `not-testable` (reason) / `not-applicable`. Additional findings are listed separately as `extra` with a triage verdict (true / false positive).

## Rules for this app
- Training crackme: outcome is `solved by method X` or `not solved` (with what was tried); nothing here is a "discovery" or "0-day".
- Methods are fixed before testing. Anything found outside the expected list is hand-triaged (true / false positive) and kept in the results table, labelled `extra`.
- Misses are reported: every expected class ends as `found`, `missed`, `not-testable` (with reason) or `not-applicable`.
- Pre-registration commit must precede any `findings.yml` for this app (checked in CI from Phase 7).
- Tool versions are recorded in `findings.yml` when analysis runs. MobSF is used only if memory allows; otherwise this is disclosed per app.

## AI-assistance disclosure (read this before interpreting results)
- An AI assistant (Claude) drafts the analysis notes, scripts and report text in this repository. The human operator runs and defends the dynamic steps.
- That AI has very likely seen this app's public walkthroughs and write-ups during training. It cannot unsee them.
- Therefore the "expected classes" below are taken **only from the app's own upstream documentation** (see "Source of expected classes" above), not from any walkthrough. For this crackme only the first row is documentation-derived; the other rows are AI-prior hypotheses and are labelled as such, and the found/missed table measures **method coverage on a known-vulnerable app, not blind discovery**.
- Walkthrough and spoiler material in the upstream repos is not consulted before testing; if it is consulted later it is logged under Deviations.

## Deviations
_None yet. Any change to the expected list or method after this commit is logged here with the date and reason._
