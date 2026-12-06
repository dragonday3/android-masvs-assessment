# Pre-registration: InsecureBankv2

- Registered: 2026-12-06 (committed before any analysis of this app)
- App pin: commit 3c8cc3a3ce45ed56d0f58f236b541b41f992e51f; SHA-256 b18af2a0e44d7634bbcdf93664d9c78a2695e050393fcfbb5e8b91f902d194a4 (DATA/apps.yml)
- Matrix pins: MASVS v2.1.0, MASTG v2.0.0 (matrix/PINNED.yml)
- Source of expected classes: Upstream `README.markdown` list of included vulnerabilities (25 items) at the pinned commit. The `Spoilers/` and `Walkthroughs/` folders in the upstream repo are NOT read before testing. Items listed upstream as "working on currently" are out of scope. The MASVS control mapping in the table is the pre-registrant's assumption (e.g. "Application Debuggable" to RESILIENCE-4) and may be corrected, logged under Deviations.
- Scoring: CVSS v4.0, scored in the context of a deliberately vulnerable training app. Per-finding MASVS control and MASTG test ID (see matrix/masvs_matrix.yml).
- Backend: Backend (AndroLabServer, Python 2) is **not deployed** in this assessment. Items that need server behaviour are pre-registered as `not-testable`; client-side evidence of the same weakness class may still be recorded as `extra`.

## Method (fixed in advance)
1. Static: fetch pinned APK; decompile with jadx and apktool; manifest review (exported components, debuggable, backup, cleartext, permissions); code search for crypto APIs, hardcoded secrets, logging, WebView settings, storage calls; MobSF if memory allows.
2. Dynamic (phase 8, run by the human operator on a spare physical phone): adb, Frida/objection, Burp interception, component abuse via adb/drozer-style intents, root/emulator-detection bypass, memory inspection.
3. Map each result to a MASVS v2.1.0 control and an active MASTG v2.0.0 test ID, validated by scripts/validate_matrix.py.

## Expected classes and results
| Expected class (from documented list) | MASVS v2.1.0 control | Method | Result |
|---|---|---|---|
| Flawed Broadcast Receivers | MASVS-PLATFORM-1 | static+dynamic | pending |
| Intent Sniffing and Injection | MASVS-PLATFORM-1 | static+dynamic | pending |
| Weak Authorization mechanism | MASVS-AUTH-1 | not-testable: needs backend | pending |
| Local Encryption issues | MASVS-CRYPTO-1 / MASVS-STORAGE-1 | static+dynamic | pending |
| Vulnerable Activity Components | MASVS-PLATFORM-1 | static+dynamic | pending |
| Root Detection and Bypass | MASVS-RESILIENCE-1 | static; bypass is dynamic (phase 8) | pending |
| Emulator Detection and Bypass | MASVS-RESILIENCE-1 | static; bypass is dynamic (phase 8) | pending |
| Insecure Content Provider access | MASVS-PLATFORM-1 | static+dynamic | pending |
| Insecure Webview implementation | MASVS-PLATFORM-2 | static+dynamic | pending |
| Weak Cryptography implementation | MASVS-CRYPTO-1 | static | pending |
| Application Patching | MASVS-RESILIENCE-2 | static; repackaging is dynamic (phase 8) | pending |
| Sensitive Information in Memory | MASVS-STORAGE-2 | dynamic (phase 8) | pending |
| Insecure Logging mechanism | MASVS-STORAGE-2 | static+dynamic | pending |
| Android Pasteboard vulnerability | MASVS-STORAGE-2 | static+dynamic | pending |
| Application Debuggable | MASVS-RESILIENCE-4 | static | pending |
| Android keyboard cache issues | MASVS-PLATFORM-3 | static | pending |
| Android Backup vulnerability | MASVS-STORAGE-2 | static | pending |
| Runtime Manipulation | MASVS-RESILIENCE-4 | dynamic (phase 8) | pending |
| Insecure SDCard storage | MASVS-STORAGE-1 | static+dynamic | pending |
| Insecure HTTP connections | MASVS-NETWORK-1 | static+dynamic | pending |
| Parameter Manipulation | MASVS-AUTH-1 | not-testable: needs backend | pending |
| Hardcoded secrets | MASVS-CRYPTO-2 | static | pending |
| Username Enumeration issue | MASVS-AUTH-1 | not-testable: needs backend | pending |
| Developer Backdoors | MASVS-CODE-4 (weak mapping: no dedicated MASVS control) | static | pending |
| Weak change password implementation | MASVS-AUTH-1 | not-testable: needs backend | pending |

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
Logged 2026-12-06 (phase 3, after the preregistration commit; the expected list and method are unchanged):
- Findings map some classes differently from the table above: the hardcoded AES key/IV finding (IB-06) is filed under MASVS-CRYPTO-2 (hardcoded key) and also covers the CRYPTO-1 rows (weak/local encryption); the external-storage + WebView finding (IB-09) is filed under MASVS-STORAGE-1 but also covers the PLATFORM-2 WebView row.
- Static work done in phase 3 added three findings for rows left `pending`/unmapped at registration: IB-13 (Application Patching: no integrity checks in code), IB-14 (keyboard cache), IB-15 (extra: MODE_WORLD_READABLE flag).
- MobSF was not used (Docker not running, ~2.7 GB RAM free).
