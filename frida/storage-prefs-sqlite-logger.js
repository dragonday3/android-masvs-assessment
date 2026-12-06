/**
 * storage-prefs-sqlite-logger.js
 *
 * Provenance: ORIGINAL. A straightforward API-hooking logger, written for
 * this assessment; not adapted from a specific published script (this
 * pattern — hooking SharedPreferences.Editor.put* and SQLiteDatabase.execSQL
 * — is common/generic Frida practice, but no particular source was copied).
 *
 * Status: DRAFTED BY AI, NOT YET DEVICE-VERIFIED.
 *   -> becomes "verified on device on <date>" only after Phase 8.
 *
 * Purpose: log every value written to SharedPreferences and every raw SQL
 * statement executed, to confirm at runtime what Phase 3's static review
 * found by reading the code (e.g. InsecureBankv2 IB-06 AES-encrypted creds in
 * "mySharedPreferences"; DIVA DV-03/04/16 plaintext SharedPreferences/SQLite).
 *
 * MASVS-STORAGE-1/2, MASTG-TEST-0207 (Runtime Storage of Unencrypted Data),
 * MASTG-TEST-0287 (Runtime Storage via SharedPreferences).
 *
 * Open question (flagged in review, to settle in Phase 8, not resolved by
 * static review alone): `android.content.SharedPreferences$Editor` is a
 * Java interface. Frida's Java bridge can sometimes not patch an
 * interface's own method body and needs the concrete implementing class
 * instead. If the interface hook below turns out to never fire at runtime,
 * try hooking `android.app.ContextImpl$SharedPreferencesImpl$EditorImpl`
 * (the AOSP-internal class name, which can vary by Android version) in its
 * place — this is why the code below tries both.
 *
 * Usage:
 *   frida -U -f <package> -l frida/storage-prefs-sqlite-logger.js --no-pause
 */
'use strict';

function log(tag, msg) { console.log('[storage-logger][' + tag + '] ' + msg); }

function hookEditorClass(className) {
  var hookedAny = false;
  try {
    var Editor = Java.use(className);
    ['putString', 'putBoolean', 'putInt', 'putLong', 'putFloat'].forEach(function (method) {
      try {
        var overloads = Editor[method].overloads;
        overloads.forEach(function (ov) {
          ov.implementation = function () {
            var args = Array.prototype.slice.call(arguments);
            log('SharedPreferences', className + '.' + method + '(' + args.join(', ') + ')');
            return ov.apply(this, args);
          };
        });
        log('SharedPreferences', 'hooked ' + className + '.' + method);
        hookedAny = true;
      } catch (e) { log('SharedPreferences', className + '.' + method + ' not hooked: ' + e); }
    });
  } catch (e) { log('SharedPreferences', className + ' not loaded: ' + e); }
  return hookedAny;
}

Java.perform(function () {
  var interfaceHooked = hookEditorClass('android.content.SharedPreferences$Editor');
  // Belt-and-suspenders: also try the concrete AOSP implementation class, in
  // case the interface hook above does not actually fire at runtime (see
  // the "Open question" note in the file header). Harmless if it also works,
  // or if this class name does not exist on the test device's Android version.
  var implHooked = hookEditorClass('android.app.ContextImpl$SharedPreferencesImpl$EditorImpl');
  if (!interfaceHooked && !implHooked) {
    log('SharedPreferences', 'WARNING: neither the interface nor the known impl class hooked — ' +
        'confirm the real class name on this Android version before relying on this logger');
  }

  // SQLiteDatabase.execSQL / rawQuery — catches both writes and raw reads,
  // including concatenated/injectable queries (relevant to DIVA DV-07/DV-15).
  try {
    var SQLiteDatabase = Java.use('android.database.sqlite.SQLiteDatabase');
    ['execSQL', 'rawQuery', 'query', 'insert'].forEach(function (method) {
      if (!SQLiteDatabase[method]) return;
      SQLiteDatabase[method].overloads.forEach(function (ov) {
        ov.implementation = function () {
          var args = Array.prototype.slice.call(arguments);
          log('SQLite', method + '(' + args.map(String).join(' | ') + ')');
          return ov.apply(this, args);
        };
      });
      log('SQLite', 'hooked ' + method);
    });
  } catch (e) { log('SQLite', 'not hooked: ' + e); }

  // Context.getExternalFilesDir / Environment.getExternalStorageDirectory —
  // flags any write to external/shared storage (InsecureBankv2 IB-09, DIVA DV-06).
  try {
    var Environment = Java.use('android.os.Environment');
    Environment.getExternalStorageDirectory.implementation = function () {
      var result = this.getExternalStorageDirectory();
      log('ExternalStorage', 'getExternalStorageDirectory() -> ' + result + ' (check call stack if unexpected)');
      return result;
    };
    log('ExternalStorage', 'hooked getExternalStorageDirectory');
  } catch (e) { log('ExternalStorage', 'not hooked: ' + e); }

  log('status', 'storage/SQL logger installed');
});
