/**
 * universal-ssl-pinning-bypass.js
 *
 * Provenance: ADAPTED. Based on the public technique long documented in the
 * OWASP MASTG (MASTG-TECH-0062 "Bypassing SSL Pinning" / MASTG-TEST-0244
 * class of tests) and the widely-shared "frida-multiple-unpinning" community
 * script pattern (e.g. httptoolkit/frida-android-unpinning, MIT-licensed
 * prior art). Rewritten here from scratch, not copy-pasted, to hook the
 * specific APIs our target apps use (see matrix row below), with no
 * attribution string removed from upstream because none was reused verbatim.
 *
 * Status: DRAFTED BY AI, NOT YET DEVICE-VERIFIED.
 *   -> becomes "verified on device on <date>" only after Phase 8.
 *
 * Targets (per static findings):
 *   - InsecureBankv2: plain HttpClient over http:// (IB-07) — no TLS to bypass,
 *     but this script is kept generic for the android app set and for any
 *     later HTTPS-based check.
 *   - Generic Android TrustManager / OkHttp / WebView SSL error handling,
 *     for any app added later that does use TLS pinning.
 *
 * MASVS-NETWORK-2 / MASTG-TEST-0244 (Missing Certificate Pinning in Network Traffic)
 * — this script REMOVES pinning so traffic can be inspected in Burp; it does
 * not test for pinning itself (that is MASTG-TEST-0242/0243, a static check).
 *
 * Usage:
 *   frida -U -f <package> -l frida/universal-ssl-pinning-bypass.js --no-pause
 *   objection -g <package> explore -s frida/universal-ssl-pinning-bypass.js
 */
'use strict';

function log(tag, msg) { console.log('[ssl-bypass][' + tag + '] ' + msg); }

Java.perform(function () {
  // 1. Trust-all X509TrustManager (javax.net.ssl) — covers HttpsURLConnection,
  //    most hand-rolled SSLContext setups, and apps calling setSSLSocketFactory.
  try {
    var TrustManager = Java.registerClass({
      name: 'org.wooyun.hack.TrustManager', // deliberately non-colliding class name
      implements: [Java.use('javax.net.ssl.X509TrustManager')],
      methods: {
        checkClientTrusted: function () {},
        checkServerTrusted: function () {},
        getAcceptedIssuers: function () { return []; },
      },
    });
    var SSLContext = Java.use('javax.net.ssl.SSLContext');
    var TrustManagers = [TrustManager.$new()];
    var SSLContext_init = SSLContext.init.overload(
      '[Ljavax.net.ssl.KeyManager;', '[Ljavax.net.ssl.TrustManager;', 'java.security.SecureRandom'
    );
    SSLContext_init.implementation = function (keyManager, trustManager, secureRandom) {
      log('SSLContext', 'init() intercepted, trust managers replaced');
      SSLContext_init.call(this, keyManager, TrustManagers, secureRandom);
    };
    log('SSLContext', 'hook installed');
  } catch (e) { log('SSLContext', 'not hooked: ' + e); }

  // 2. OkHttp3 CertificatePinner.check(String, List) -> no-op (covers apps that
  //    bundle OkHttp and pin via CertificatePinner, the most common Android case).
  try {
    var CertificatePinner = Java.use('okhttp3.CertificatePinner');
    CertificatePinner.check.overload('java.lang.String', 'java.util.List').implementation = function (host, certs) {
      log('OkHttp3', 'CertificatePinner.check(List) bypassed for ' + host);
    };
    log('OkHttp3', 'List overload hooked');
  } catch (e) { log('OkHttp3', 'List overload not present: ' + e); }
  try {
    var CertificatePinner2 = Java.use('okhttp3.CertificatePinner');
    CertificatePinner2.check.overload('java.lang.String', '[Ljava.security.cert.Certificate;').implementation = function (host, certs) {
      log('OkHttp3', 'CertificatePinner.check(Certificate[]) bypassed for ' + host);
    };
  } catch (e) { /* overload not present on this OkHttp version */ }

  // 3. WebViewClient.onReceivedSslError — proceed instead of cancel.
  try {
    var WebViewClient = Java.use('android.webkit.WebViewClient');
    WebViewClient.onReceivedSslError.implementation = function (view, handler, error) {
      log('WebView', 'onReceivedSslError -> proceed() for ' + error);
      handler.value.proceed();
    };
    log('WebView', 'hook installed');
  } catch (e) { log('WebView', 'not hooked: ' + e); }

  // 4. HostnameVerifier — accept everything (covers manual HttpsURLConnection
  //    setHostnameVerifier usage, separate from the TrustManager hook above).
  //    No hook on the setter itself: that would intercept its own call below
  //    (an earlier draft did this and silently no-opped the real call).
  //    Just install the accept-all verifier directly as the JVM-wide default.
  try {
    var HttpsURLConnection = Java.use('javax.net.ssl.HttpsURLConnection');
    var HostnameVerifierClass = Java.registerClass({
      name: 'org.wooyun.hack.HostnameVerifier',
      implements: [Java.use('javax.net.ssl.HostnameVerifier')],
      methods: { verify: function () { return true; } },
    });
    HttpsURLConnection.setDefaultHostnameVerifier(HostnameVerifierClass.$new());
    log('HostnameVerifier', 'default verifier replaced with accept-all');
  } catch (e) { log('HostnameVerifier', 'not hooked: ' + e); }

  log('status', 'all available hooks installed (per-app coverage varies; check logs above)');
});
