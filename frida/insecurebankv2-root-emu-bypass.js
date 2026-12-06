/**
 * insecurebankv2-root-emu-bypass.js
 *
 * Provenance: ORIGINAL. Written directly against the decompiled
 * InsecureBankv2 code reviewed in Phase 3 (see apps/insecurebankv2/findings.yml
 * IB-11), not adapted from any public script.
 *
 * Status: DRAFTED BY AI, NOT YET DEVICE-VERIFIED.
 *   -> becomes "verified on device on <date>" only after Phase 8.
 *
 * Target: com.android.insecurebankv2
 * MASVS-RESILIENCE-1 / MASTG-TEST-0324, 0325 (Root Detection)
 *
 * Static basis (IB-11, PostLogin.java:55-92):
 *   showRootStatus() calls doesSuperuserApkExist("/system/app/Superuser.apk")
 *   || doesSUexist(); the result only sets a TextView label ("Rooted
 *   Device!!" / "Device not Rooted!!") — it does not gate any feature. This
 *   script forces the "not rooted" path anyway, both to (a) demonstrate the
 *   bypass technique described in the pre-registration and (b) cover any
 *   related binary you may later discover that *does* branch on it.
 *
 * Usage:
 *   frida -U -f com.android.insecurebankv2 -l frida/insecurebankv2-root-emu-bypass.js --no-pause
 */
'use strict';

function log(msg) { console.log('[ib2-root-bypass] ' + msg); }

Java.perform(function () {
  try {
    var PostLogin = Java.use('com.android.insecurebankv2.PostLogin');

    PostLogin.doesSUexist.implementation = function () {
      log('doesSUexist() called -> forcing false');
      return false;
    };

    PostLogin.doesSuperuserApkExist.overload('java.lang.String').implementation = function (path) {
      log('doesSuperuserApkExist(' + path + ') called -> forcing false');
      return false;
    };

    log('PostLogin root-check hooks installed');
  } catch (e) {
    log('ERROR: could not hook PostLogin — class/method names may differ from the reviewed version: ' + e);
  }

  // Defensive: also neutralise Runtime.exec("which su") at the Runtime level,
  // in case a future build moves the check out of PostLogin.
  try {
    var Runtime = Java.use('java.lang.Runtime');
    var execOverload = Runtime.exec.overload('[Ljava.lang.String;');
    execOverload.implementation = function (cmdArray) {
      var cmd = cmdArray.join(' ');
      if (cmd.indexOf('su') !== -1 || cmd.indexOf('which') !== -1) {
        log('Runtime.exec(' + cmd + ') intercepted -> returning exec of a harmless no-op command');
        return execOverload.call(this, ['/system/bin/echo', '']);
      }
      return execOverload.call(this, cmdArray);
    };
    log('Runtime.exec(String[]) hook installed');
  } catch (e) {
    log('Runtime.exec hook not installed: ' + e);
  }
});
