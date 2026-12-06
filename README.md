# android-masvs-assessment

Work in progress. Android security assessment of intentionally vulnerable training apps (InsecureBankv2, DIVA, OWASP MASTG UnCrackable L1-L3), mapped to OWASP MASVS v2.1.0 / MASTG v2.0.0.

## Honesty statement
- These are training apps with public walkthroughs. Results are **reproduced / found-by-method**, not discoveries or 0-days.
- **Pre-registration:** each app's method and expected vulnerability classes are in `apps/<app>/PREREG.md`, committed before any analysis of that app. Found vs missed is reported, including misses. Extra findings are hand-triaged (true / false positive) and kept.
- **AI-assistance disclosure:** an AI assistant drafts analysis notes, scripts and report text. It has very likely seen these apps' public walkthroughs in training, so the expected classes come only from each app's own upstream documentation, and the found/missed table measures *method coverage on a known-vulnerable app*, not blind discovery. The human operator runs and defends the dynamic steps.
- **UnCrackable L1-L3** are reverse-engineering challenges, not vulnerable apps: they map to MASVS-RESILIENCE and are reported as "challenge solved by method X", not with CVSS. CVSS v4.0 is used only for InsecureBankv2 and DIVA weaknesses, scored in the context of a deliberately vulnerable training app.
- App binaries are not redistributed: see `DATA/LICENSES.md` and `scripts/fetch_apps.py`.
- Coverage: `matrix/masvs_matrix.yml` lists every MASVS control as tested / pending / not-testable with a reason; IDs are validated against pinned upstream versions (`matrix/PINNED.yml`).

## Not covered
- iOS (DVIA-v2): planned, deferred.
- InsecureBankv2 backend (AndroLabServer) is not deployed, so server-dependent weaknesses are pre-registered as not-testable.
- No testing of real third-party apps. All credentials/secrets in this repo belong to the training apps.
