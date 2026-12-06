# Dynamic testing runbook (Phase 8)

Everything in this repo up to here is static analysis and drafted Frida
scripts, none device-verified. This runbook is the manual procedure for the
dynamic phase: running the apps and scripts on a real device and recording
what actually happens, including negative results.

## Device setup

- Use a spare physical Android phone. Never a daily-use phone.
- Factory reset it first. Do not sign in with a personal Google account, do
  not insert a personal SIM.
- Install only the training APKs listed in `DATA/apps.yml` (fetched via
  `scripts/fetch_apps.py`). Install nothing else that is not part of this
  assessment.

### Root vs. no-root

- Unlocking the bootloader and rooting the device gives the most reliable
  `frida-server` setup, but wipes the device and may void its warranty.
  Decide this per-device before continuing.
- **No-root fallback:** patch each APK with `objection patchapk` (embeds a
  Frida gadget) or inject a Frida gadget manually, then install and run the
  patched APK. This works without root or an unlocked bootloader, at the
  cost of repackaging each target app once.

## Tooling

1. Install `frida-tools` and `objection` on the host (`py -3.10 -m pip
   install frida-tools objection`).
2. Root device: push `frida-server` matching the device's Android/ABI,
   `chmod +x`, run as root, confirm `frida-ps -U` lists processes.
   No-root device: run `objection patchapk -s <apk>`, install the patched
   APK, launch it once to let the gadget start.
3. Install a CA-trusted root certificate in Burp (or mitmproxy) and
   configure the device's Wi-Fi proxy to point at it, for every app that
   makes network calls (InsecureBankv2).

## Per-app procedure

For each app, follow its `apps/<app>/findings.yml` `prereg_results` rows
marked `pending`/`pending dynamic`/`found (static)` needing confirmation.

1. Install the app (patched or unmodified, per the setup chosen above).
2. Launch with the relevant Frida script(s) from `frida/`, per
   `frida/README.md`'s table (e.g. `frida -U -f <package> -l
   frida/<script>.js --no-pause`).
3. Exercise the flow the finding describes (login, transfer, challenge
   input, etc.).
4. Record the actual console output of each script, and anything observed
   in the UI, Burp, or `adb logcat`.
5. Update that finding's `dynamic_confirmation` field in `findings.yml` from
   `pending (phase 8, dynamic)` to the actual outcome — confirmed, partially
   confirmed, or not reproduced — with the evidence (a log excerpt or
   screenshot path). A negative result (a script that did not work as
   drafted, or a protection it did not fully defeat) is recorded exactly as
   it happened, not omitted.
6. For the pinning-bypass demo (the one tied to the SSL-pinning finding):
   capture a short screen recording of the before/after Burp traffic, per
   the plan's "demo GIF/video" deliverable.

## Known gaps going into this phase

- `uncrackable-root-debug-bypass.js` does not cover UnCrackable L2/L3's
  native `fork()`/`ptrace` self-attach anti-debug, or L3's background thread
  that scans `/proc/self/maps` for "frida"/"xposed". If the Java-level
  bypass alone does not reach the input UI on these apps, a native-level
  approach is needed (Frida Stalker, a renamed/stealth Frida gadget, or
  hooking the native functions directly) — not provided by this library yet.
- `storage-prefs-sqlite-logger.js`'s `SharedPreferences.Editor` hook may not
  fire if Frida cannot patch the interface directly on the test device's
  Android version; the script also tries the concrete AOSP implementation
  class as a fallback and logs a warning if neither hooks. Check its console
  output on the very first run before relying on it.
- DIVA has no prebuilt APK upstream; it must be built from the pinned source
  (`DATA/apps.yml`) before any of its findings or scripts can be run, and the
  resulting APK's SHA-256 should be recorded in `DATA/apps.yml` once built.
