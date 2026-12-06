# Frida script library

**Status: all scripts below are DRAFTED BY AI. None are device-verified.**
A script's status changes to "verified on device on &lt;date&gt;"
only in Phase 8 (after 2026-12-12), once it has actually been run on a
device. Until then, treat every "bypass" claim here as
untested code, not a confirmed result — the written analysis they are based
on (`apps/<app>/findings.yml`) is static only.

## Usage

```
frida -U -f <package> -l frida/<script>.js --no-pause
# or
objection -g <package> explore -s frida/<script>.js
```

Requires: frida-server running on the target device (root or Frida-gadget
injected per `docs/dynamic-testing-runbook.md`, Phase 6), `frida-tools` on the host.

## Scripts

| Script | Target(s) | Provenance | MASVS / MASTG | Status |
|---|---|---|---|---|
| `universal-ssl-pinning-bypass.js` | generic (any app using TrustManager/OkHttp/WebView/HostnameVerifier) | Adapted — technique documented in OWASP MASTG MASTG-TECH-0062 and the public frida-multiple-unpinning pattern (CC BY-SA 4.0 / MIT prior art); hooks rewritten from scratch | MASVS-NETWORK-2, MASTG-TEST-0244 | not device-verified |
| `insecurebankv2-root-emu-bypass.js` | InsecureBankv2 | Original — written against IB-11's decompiled code | MASVS-RESILIENCE-1, MASTG-TEST-0324/0325 | not device-verified |
| `uncrackable-root-debug-bypass.js` | UnCrackable L1, L2, L3 | Adapted — technique documented in OWASP MASTG root/debugger-detection tests (CC BY-SA 4.0); class/method names taken from this project's own Phase 3 decompilation | MASVS-RESILIENCE-1/4, MASTG-TEST-0324/0325/0352 | not device-verified; native anti-debug/anti-hook in L2/L3 explicitly NOT covered (see file header) |
| `storage-prefs-sqlite-logger.js` | generic (InsecureBankv2, DIVA) | Original — generic SharedPreferences/SQLite hook, no specific source copied | MASVS-STORAGE-1/2, MASTG-TEST-0207/0287 | not device-verified |
| `diva-access-control-bypass.js` | DIVA (APICreds2Activity) | Original — written against DV-10's source review | MASVS-PLATFORM-1, MASTG-TEST-0364 | not device-verified; DIVA's APK is not even built yet (Phase 3 limit), so this cannot run until then |
| `crypto-key-hook.js` | generic (InsecureBankv2) | Original — generic Cipher/SecretKeySpec hook, no specific source copied | MASVS-CRYPTO-2, MASTG-TEST-0212 | not device-verified |
| `uncrackable-secret-extract.js` | UnCrackable L1, L2, L3 | Original — written against each level's own comparison-method decompilation | MASVS-RESILIENCE-3, MASTG-TEST-0368/0369 | not device-verified; does not bypass root/debug checks itself (pair with `uncrackable-root-debug-bypass.js`), and does not log L2/L3's native comparison values (those secrets were already recovered statically, see findings.yml) |
| `webview-navigation-logger.js` | generic (InsecureBankv2, DIVA) | Original — generic WebView/WebSettings/WebViewClient hook, no specific source copied | MASVS-PLATFORM-2, MASTG-TEST-0320 | not device-verified; observation only, no bypass |

## What these scripts do NOT prove yet

Every "bypass" or "confirmed" claim in `apps/*/findings.yml` for anything
these scripts touch stays `dynamic_confirmation: pending (phase 8, dynamic)`
until they are run on the spare physical phone and the actual
result — including negative results (a script that does not work as drafted,
or a protection it does not fully defeat, e.g. the native anti-hook scan in
UnCrackable L3).

No script in this library attempts the native-level bypasses noted above
(UnCrackable L2/L3 fork/ptrace self-attach anti-debug, L3's `/proc/self/maps`
frida/xposed scan). Those need a native-level approach (stalker, a renamed
Frida gadget, or hooking the native functions directly), to add in Phase 8 if the Java-level scripts alone are not enough.

## Linting

`py -3.10 scripts/lint_frida.py` checks every `.js` file here has the
required header fields (Provenance, Status, MASVS/MASTG reference) before
CI passes.
