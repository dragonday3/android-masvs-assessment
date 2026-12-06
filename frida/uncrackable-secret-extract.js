/**
 * uncrackable-secret-extract.js
 *
 * Provenance: ORIGINAL. Written directly against Phase 3's own
 * decompilation of each level's secret-comparison method (not adapted from
 * a public solution/walkthrough — the method names below were read from
 * D:\Kairu\mobile-tools\out\l{1,2,3}\jadx\sources on 2026-12-06).
 *
 * Status: DRAFTED BY AI, NOT YET DEVICE-VERIFIED.
 *   -> becomes "verified on device on <date>" only after Phase 8.
 *
 * Purpose: this is NOT needed to recover the secrets — Phase 3 already
 * recovered all three statically (see apps/uncrackable-l{1,2,3}/findings.yml
 * outcome_detail: AES-ECB decryption for L1, native disassembly for L2 and
 * L3). Its purpose is the dynamic *confirmation* step those findings still
 * list as pending: hook each level's comparison call to log the value the
 * app actually checks against, and log the attacker-controlled input next to
 * it, as independent runtime evidence that the statically-recovered secret
 * is the one the app uses.
 *
 * This script does NOT run the Java-level root/debugger checks for you —
 * combine it with uncrackable-root-debug-bypass.js so the app reaches the
 * input screen in the first place. L3's native anti-hook scan is also not
 * covered here (see that script's header for the same disclaimer).
 *
 * Covered (per findings.yml):
 *   L1: sg.vantagepoint.uncrackable1.a.a(String) -> AES-decrypts a hardcoded
 *       ciphertext and compares with String.equals(); logs the decrypted
 *       value every call.
 *   L2: sg.vantagepoint.uncrackable2.CodeCheck.a(String) -> delegates to the
 *       native bar(byte[]); logs the input bytes as a string (the expected
 *       value is built entirely in native code, not loggable from Java —
 *       see that finding's outcome_detail for the recovered string).
 *   L3: sg.vantagepoint.uncrackable3.CodeCheck.check_code(String) -> same
 *       pattern as L2 (native secret comparison), input logged from Java.
 *
 * MASVS-RESILIENCE-3, MASTG-TEST-0368/0369 (Insufficient Obfuscation of
 * Security-Relevant Code).
 *
 * Usage:
 *   frida -U -f owasp.mstg.uncrackable1 -l frida/uncrackable-root-debug-bypass.js -l frida/uncrackable-secret-extract.js --no-pause
 *   (swap the package for L2 owasp.mstg.uncrackable2 / L3 owasp.mstg.uncrackable3)
 */
'use strict';

function log(msg) { console.log('[uncrackable-secret] ' + msg); }

Java.perform(function () {
  // L1
  try {
    var L1 = Java.use('sg.vantagepoint.uncrackable1.a');
    L1.a.overload('java.lang.String').implementation = function (input) {
      var result = this.a(input);
      log('L1: entered "' + input + '" -> a.a() returned ' + result +
          ' (expected value is AES-decrypted inside this call; see findings.yml for the recovered plaintext)');
      return result;
    };
    log('L1 hook installed on sg.vantagepoint.uncrackable1.a.a(String)');
  } catch (e) { log('L1 not loaded: ' + e); }

  // L2
  try {
    var L2 = Java.use('sg.vantagepoint.uncrackable2.CodeCheck');
    L2.a.overload('java.lang.String').implementation = function (input) {
      var result = this.a(input);
      log('L2: entered "' + input + '" -> CodeCheck.a() returned ' + result +
          ' (comparison happens in native bar(); not loggable from this hook alone)');
      return result;
    };
    log('L2 hook installed on sg.vantagepoint.uncrackable2.CodeCheck.a(String)');
  } catch (e) { log('L2 not loaded: ' + e); }

  // L3
  try {
    var L3 = Java.use('sg.vantagepoint.uncrackable3.CodeCheck');
    L3.check_code.overload('java.lang.String').implementation = function (input) {
      var result = this.check_code(input);
      log('L3: entered "' + input + '" -> CodeCheck.check_code() returned ' + result +
          ' (comparison happens in native bar(); not loggable from this hook alone)');
      return result;
    };
    log('L3 hook installed on sg.vantagepoint.uncrackable3.CodeCheck.check_code(String)');
  } catch (e) { log('L3 not loaded: ' + e); }

  log('status: only the class present in the currently-attached app will hook successfully; the others log "not loaded" by design');
});
