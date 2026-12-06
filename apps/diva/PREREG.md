# Pre-registration: DIVA (Damn Insecure and Vulnerable App)

- Registered: 2026-12-06 (committed before any analysis of this app)
- App pin: commit 2bb63b531ba66c22563ac0911973389e2a0cb723 (source only; APK is built from source and its SHA-256 pinned in phase 3, see DATA/apps.yml)
- Matrix pins: MASVS v2.1.0, MASTG v2.0.0 (matrix/PINNED.yml)
- Source of expected classes: Upstream `README.md` "Current Challenges include" list (13 challenges) at the pinned commit. Challenge titles are the only documented detail; the mapping to MASVS controls below is the pre-registrant's assumption and may be corrected (logged under Deviations).
- Scoring: CVSS v4.0, scored in the context of a deliberately vulnerable training app. Per-finding MASVS control and MASTG test ID.
- Backend: none documented upstream.

## Method (fixed in advance)
1. Static: build APK from the pinned source (Android SDK / Gradle; native library via the upstream `make` step) and record the build environment; decompile with jadx/apktool; manifest and code review; native library strings/disassembly review; MobSF if memory allows.
2. Dynamic (phase 8, human operator): exercise each challenge on a spare phone, adb for storage/log inspection, intent injection, Frida for runtime checks.

## Expected classes and results
| Expected class (from documented list) | MASVS v2.1.0 control | Method | Result |
|---|---|---|---|
| 1. Insecure Logging | MASVS-STORAGE-2 | static+dynamic | pending |
| 2. Hardcoding Issues - Part 1 | MASVS-CRYPTO-2 | static | pending |
| 3. Insecure Data Storage - Part 1 | MASVS-STORAGE-1 | static+dynamic | pending |
| 4. Insecure Data Storage - Part 2 | MASVS-STORAGE-1 | static+dynamic | pending |
| 5. Insecure Data Storage - Part 3 | MASVS-STORAGE-1 | static+dynamic | pending |
| 6. Insecure Data Storage - Part 4 | MASVS-STORAGE-1 | static+dynamic | pending |
| 7. Input Validation Issues - Part 1 | MASVS-CODE-4 | static+dynamic | pending |
| 8. Input Validation Issues - Part 2 | MASVS-CODE-4 | static+dynamic | pending |
| 9. Access Control Issues - Part 1 | MASVS-PLATFORM-1 | static+dynamic | pending |
| 10. Access Control Issues - Part 2 | MASVS-PLATFORM-1 | static+dynamic | pending |
| 11. Access Control Issues - Part 3 | MASVS-PLATFORM-1 | static+dynamic | pending |
| 12. Hardcoding Issues - Part 2 | MASVS-CRYPTO-2 | static+dynamic (Java vs native decided after analysis) | pending |
| 13. Input Validation Issues - Part 3 | MASVS-CODE-4 | static+dynamic | pending |

Result values after testing: `found` / `missed` / `not-testable` (reason) / `not-applicable`. Additional findings are listed separately as `extra` with a triage verdict (true / false positive).

## Rules for this app
- Deliberately vulnerable training app: findings are *reproduced / found-by-method*, never "discovered" or "0-day".
- Methods are fixed before testing. Anything found outside the expected list is hand-triaged (true / false positive) and kept in the results table, labelled `extra`.
- Misses are reported: every expected class ends as `found`, `missed`, `not-testable` (with reason) or `not-applicable`.
- Pre-registration commit must precede any `findings.yml` for this app (checked in CI from Phase 7).
- Tool versions are recorded in `findings.yml` when analysis runs. MobSF is used only if memory allows; otherwise this is disclosed per app.

## AI-assistance disclosure (read this before interpreting results)
- An AI assistant (Claude) drafts the analysis notes, scripts and report text in this repository. The human operator runs and defends the dynamic steps.
- That AI has very likely seen this app's public walkthroughs and write-ups during training. It cannot unsee them.
- Therefore the "expected classes" below are taken **only from the app's own upstream documentation** (see "Source of expected classes" above), not from any walkthrough, and the found/missed table measures **method coverage on a known-vulnerable app, not blind discovery**.
- Walkthrough and spoiler material in the upstream repos is not consulted before testing; if it is consulted later it is logged under Deviations.

## Deviations
Logged 2026-12-06 (phase 3, after the preregistration commit 60d0098/95eec31; the expected list and method are unchanged, only mapping/method notes):
- Method: phase 3 for this app is a **source-code review of the pinned commit**, not analysis of a built APK (no upstream APK; no RAM to build safely). The APK build and SHA-256 pin are still open and are needed for the dynamic phase.
- Rows 2 and 12: MASVS-CRYPTO-2 fits poorly because the hardcoded literals are access credentials, not cryptographic keys. The matrix mapping is left as is; findings carry the closest active MASTG test (0212) and this caveat.
- Row 8: MASVS-PLATFORM-2 (WebView) is arguably a better fit than CODE-4.
- Row 12: decided as native-code after review (the method column said "static+dynamic, Java vs native decided after analysis").
