/**
 * crypto-key-hook.js
 *
 * Provenance: ORIGINAL. Generic javax.crypto.Cipher/SecretKeySpec hook,
 * written for this assessment; the pattern (hook Cipher.init/doFinal to log
 * keys and plaintext/ciphertext) is common Frida practice, but no specific
 * published script was copied.
 *
 * Status: DRAFTED BY AI, NOT YET DEVICE-VERIFIED.
 *   -> becomes "verified on device on <date>" only after Phase 8.
 *
 * Purpose: confirm at runtime what Phase 3 found by reading the code —
 * InsecureBankv2 IB-06 (CryptoClass.java: hardcoded AES key "This is the
 * super secret key 123", all-zero IV, AES/CBC/PKCS5Padding) — by logging
 * every Cipher.init() key and every doFinal() input/output while the app
 * runs, instead of trusting the static key/IV literals alone.
 *
 * MASVS-CRYPTO-2, MASTG-TEST-0212 (Hardcoded Cryptographic Keys).
 *
 * Usage:
 *   frida -U -f com.android.insecurebankv2 -l frida/crypto-key-hook.js --no-pause
 */
'use strict';

function log(tag, msg) { console.log('[crypto-key-hook][' + tag + '] ' + msg); }

function bytesToHex(bytes) {
  var jBytes = Java.array('byte', bytes);
  var hex = '';
  for (var i = 0; i < jBytes.length; i++) {
    var b = jBytes[i] & 0xff;
    hex += (b < 16 ? '0' : '') + b.toString(16);
  }
  return hex;
}

Java.perform(function () {
  try {
    var SecretKeySpec = Java.use('javax.crypto.spec.SecretKeySpec');
    SecretKeySpec.$init.overload('[B', 'java.lang.String').implementation = function (keyBytes, algo) {
      log('SecretKeySpec', algo + ' key = ' + bytesToHex(keyBytes));
      return this.$init(keyBytes, algo);
    };
    log('SecretKeySpec', 'constructor hook installed');
  } catch (e) { log('SecretKeySpec', 'not hooked: ' + e); }

  try {
    var IvParameterSpec = Java.use('javax.crypto.spec.IvParameterSpec');
    IvParameterSpec.$init.overload('[B').implementation = function (ivBytes) {
      log('IvParameterSpec', 'iv = ' + bytesToHex(ivBytes));
      return this.$init(ivBytes);
    };
    log('IvParameterSpec', 'constructor hook installed');
  } catch (e) { log('IvParameterSpec', 'not hooked: ' + e); }

  try {
    var Cipher = Java.use('javax.crypto.Cipher');
    Cipher.doFinal.overload('[B').implementation = function (input) {
      var output = this.doFinal(input);
      log('Cipher', this.getAlgorithm() + ' doFinal: in=' + bytesToHex(input) + ' out=' + bytesToHex(output));
      return output;
    };
    log('Cipher', 'doFinal([B]) hook installed');
  } catch (e) { log('Cipher', 'not hooked: ' + e); }

  log('status', 'crypto key/IV/doFinal logger installed');
});
