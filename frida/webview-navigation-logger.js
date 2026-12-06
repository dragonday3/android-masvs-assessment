/**
 * webview-navigation-logger.js
 *
 * Provenance: ORIGINAL. Generic WebViewClient/WebView hook, written for
 * this assessment; the pattern (log every URL a WebView loads, and whether
 * JS is enabled) is common Frida practice, no specific source copied.
 *
 * Status: DRAFTED BY AI, NOT YET DEVICE-VERIFIED.
 *   -> becomes "verified on device on <date>" only after Phase 8.
 *
 * Purpose: confirm at runtime what Phase 3 found by reading the code —
 * InsecureBankv2 IB-09 (ViewStatement loads "file://" + external-storage path
 * with JS enabled; MyWebViewClient.loadUrl(url) accepts any URL) and DIVA
 * DV-08 (InputValidation2URISchemeActivity loads any user-supplied URI with
 * JS enabled) — by logging every URL actually passed to WebView.loadUrl()
 * and every WebSettings.setJavaScriptEnabled() call while the app runs,
 * instead of trusting the static code review alone. This does NOT bypass or
 * fix anything; it is an observation script, like storage-prefs-sqlite-logger.js.
 *
 * MASVS-PLATFORM-2, MASTG-TEST-0320 (WebViews Not Cleaning Up Sensitive Data)
 * — closest active test in the pinned release for runtime WebView behaviour;
 * the static findings themselves map to MASTG-TEST-0252/0253 (local file
 * access) and MASTG-TEST-0202 (external storage), which are static-only tests.
 *
 * Usage:
 *   frida -U -f <package> -l frida/webview-navigation-logger.js --no-pause
 */
'use strict';

function log(tag, msg) { console.log('[webview-logger][' + tag + '] ' + msg); }

Java.perform(function () {
  try {
    var WebView = Java.use('android.webkit.WebView');
    WebView.loadUrl.overload('java.lang.String').implementation = function (url) {
      log('WebView', 'loadUrl("' + url + '")');
      return this.loadUrl(url);
    };
    log('WebView', 'loadUrl(String) hook installed');
  } catch (e) { log('WebView', 'loadUrl not hooked: ' + e); }

  try {
    var WebSettings = Java.use('android.webkit.WebSettings');
    WebSettings.setJavaScriptEnabled.implementation = function (enabled) {
      log('WebSettings', 'setJavaScriptEnabled(' + enabled + ')');
      return this.setJavaScriptEnabled(enabled);
    };
    log('WebSettings', 'setJavaScriptEnabled hook installed');
  } catch (e) { log('WebSettings', 'not hooked: ' + e); }

  try {
    var WebViewClient = Java.use('android.webkit.WebViewClient');
    WebViewClient.shouldOverrideUrlLoading.overload(
      'android.webkit.WebView', 'java.lang.String'
    ).implementation = function (view, url) {
      log('WebViewClient', 'shouldOverrideUrlLoading("' + url + '")');
      return this.shouldOverrideUrlLoading(view, url);
    };
    log('WebViewClient', 'shouldOverrideUrlLoading(String) hook installed');
  } catch (e) { log('WebViewClient', 'not hooked (app may not override this method): ' + e); }

  log('status', 'WebView navigation/JS logger installed');
});
