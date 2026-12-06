/**
 * uncrackable-root-debug-bypass.js
 *
 * Provenance: ADAPTED. The technique of hooking the MASTG UnCrackable apps'
 * known root/debug-check helper classes is extremely well documented (it is
 * the worked example behind MASTG-TEST-0324/0325 "Root Detection" and the
 * debugger-detection tests in the OWASP MASTG itself, CC BY-SA 4.0,
 * https://github.com/OWASP/mastg). The class/method names and hook logic
 * below were taken directly from Phase 3's own decompilation (read in
 * D:\Kairu\mobile-tools\out\l{1,2,3}\jadx\sources on 2026-12-06), not copied
 * from any third-party write-up or solution script.
 *
 * Status: DRAFTED BY AI, NOT YET DEVICE-VERIFIED.
 *   -> becomes "verified on device on <date>" only after Phase 8.
 *
 * MASVS-RESILIENCE-1 (root detection) / MASVS-RESILIENCE-4 (anti-debugging),
 * MASTG-TEST-0324, MASTG-TEST-0325, MASTG-TEST-0352.
 *
 * Class layout differs per level (confirmed by reading the decompiled source,
 * not assumed):
 *   L1 (sg.vantagepoint.uncrackable1, package owasp.mstg.uncrackable1):
 *     - sg.vantagepoint.a.b.a(Context)      -> debuggable-flag check
 *     - sg.vantagepoint.a.c.a()/.b()/.c()   -> root checks (PATH su, test-keys, known paths)
 *   L2 (sg.vantagepoint.uncrackable2, package owasp.mstg.uncrackable2):
 *     - sg.vantagepoint.a.a.a(Context)      -> debuggable-flag check (class "a", not "b" here)
 *     - sg.vantagepoint.a.b.a()/.b()/.c()   -> root checks (class "b", not "c" here)
 *     - MainActivity polls android.os.Debug.isDebuggerConnected() directly
 *     - native fork()/ptrace self-attach anti-debug (NOT covered, see below)
 *   L3 (sg.vantagepoint.uncrackable3, package owasp.mstg.uncrackable3):
 *     - sg.vantagepoint.util.RootDetection.checkRoot1()/checkRoot2()/checkRoot3()
 *     - sg.vantagepoint.util.IntegrityCheck.isDebuggable(Context)
 *     - MainActivity polls android.os.Debug.isDebuggerConnected() directly
 *     - native fork()/ptrace self-attach + /proc/self/maps "frida"/"xposed"
 *       scan thread (NOT covered, see below)
 *
 * Note the class names "a"/"b"/"c" are reused for different checks between
 * L1 and L2 (obfuscation by javac/proguard-style renaming, not by design) —
 * this script hooks each level's classes explicitly, it does not assume the
 * naming is consistent across apps.
 *
 * Does NOT cover: the native fork()/ptrace self-attach anti-debug in L2/L3,
 * or L3's background thread that scans /proc/self/maps for "frida" and
 * "xposed" — those run before/outside what a Java-level Frida hook reaches,
 * and detecting Frida's own presence needs a native-level approach (a
 * renamed/stealth Frida gadget, or hooking the native fork/fopen/strstr calls
 * directly). To extend in Phase 8 if the Java-level
 * bypass alone does not reach the input UI.
 *
 * Usage (pick the package under test):
 *   frida -U -f owasp.mstg.uncrackable1 -l frida/uncrackable-root-debug-bypass.js --no-pause
 *   frida -U -f owasp.mstg.uncrackable2 -l frida/uncrackable-root-debug-bypass.js --no-pause
 *   frida -U -f owasp.mstg.uncrackable3 -l frida/uncrackable-root-debug-bypass.js --no-pause
 */
'use strict';

function log(msg) { console.log('[uncrackable-bypass] ' + msg); }

function hookStaticBoolean(className, methodName, overloadSig) {
  try {
    var cls = Java.use(className);
    var m = overloadSig ? cls[methodName].overload.apply(cls[methodName], overloadSig) : cls[methodName];
    m.implementation = function () {
      log(className + '.' + methodName + '() -> forcing false');
      return false;
    };
    log('hooked ' + className + '.' + methodName);
  } catch (e) {
    log('skip: ' + className + '.' + methodName + ' not present in this app (' + e.message + ')');
  }
}

Java.perform(function () {
  // --- L1 ---
  hookStaticBoolean('sg.vantagepoint.a.b', 'a', ['android.content.Context']); // debuggable flag
  hookStaticBoolean('sg.vantagepoint.a.c', 'a', []); // su in PATH
  hookStaticBoolean('sg.vantagepoint.a.c', 'b', []); // Build.TAGS test-keys
  hookStaticBoolean('sg.vantagepoint.a.c', 'c', []); // known su/Superuser paths

  // --- L2 (same package sg.vantagepoint.a, different split of a/b) ---
  hookStaticBoolean('sg.vantagepoint.a.a', 'a', ['android.content.Context']); // debuggable flag
  hookStaticBoolean('sg.vantagepoint.a.b', 'a', []); // su in PATH
  hookStaticBoolean('sg.vantagepoint.a.b', 'b', []); // Build.TAGS test-keys
  hookStaticBoolean('sg.vantagepoint.a.b', 'c', []); // known su/Superuser paths

  // --- L3 (own named classes, not sg.vantagepoint.a) ---
  hookStaticBoolean('sg.vantagepoint.util.RootDetection', 'checkRoot1', []);
  hookStaticBoolean('sg.vantagepoint.util.RootDetection', 'checkRoot2', []);
  hookStaticBoolean('sg.vantagepoint.util.RootDetection', 'checkRoot3', []);
  hookStaticBoolean('sg.vantagepoint.util.IntegrityCheck', 'isDebuggable', ['android.content.Context']);

  // --- Shared across L2/L3: MainActivity polls this directly in a loop ---
  try {
    Java.use('android.os.Debug').isDebuggerConnected.implementation = function () {
      return false;
    };
    log('hooked android.os.Debug.isDebuggerConnected (generic)');
  } catch (e) { log('Debug.isDebuggerConnected hook failed: ' + e); }

  log('Java-level bypass hooks installed for whichever level is loaded. ' +
      'Native anti-debug/anti-hook (L2/L3) is NOT covered — see file header.');
});
