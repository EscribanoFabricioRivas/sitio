(function () {
  var STORAGE_KEY = 'fr_ads_ctx';
  var TRACK_URL = 'https://aprobala-app.943ari.workers.dev/ir/track';

  function readCtx() {
    try {
      var raw = sessionStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (_) {
      return {};
    }
  }

  function saveCtx(ctx) {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(ctx));
    } catch (_) {}
  }

  function captureParams() {
    var params;
    try {
      params = new URLSearchParams(window.location.search || '');
    } catch (_) {
      return readCtx();
    }
    var keys = ['fr_kw', 'fr_mt', 'gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term'];
    var ctx = readCtx();
    var changed = false;
    for (var i = 0; i < keys.length; i++) {
      var val = params.get(keys[i]);
      if (val) {
        ctx[keys[i]] = String(val).slice(0, 120);
        changed = true;
      }
    }
    if (changed) {
      ctx.landing = window.location.pathname || '/';
      ctx.ts = new Date().toISOString();
      saveCtx(ctx);
    }
    return ctx;
  }

  var initialCtx = captureParams();

  window.frGetAdsCtx = function () {
    return captureParams();
  };

  if (initialCtx && (initialCtx.fr_kw || initialCtx.gclid || initialCtx.utm_source)) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({
      event: 'fr_ads_context',
      fr_kw: initialCtx.fr_kw || '',
      fr_mt: initialCtx.fr_mt || '',
      gclid: initialCtx.gclid || '',
      utm_source: initialCtx.utm_source || '',
      utm_medium: initialCtx.utm_medium || '',
      utm_campaign: initialCtx.utm_campaign || '',
      page_path: window.location.pathname || '/'
    });
  }

  if (window.__frTrackBound) return;
  window.__frTrackBound = true;

  function buildSrc(ctx) {
    if (ctx && ctx.fr_kw) {
      return 'ads:' + ctx.fr_kw + (ctx.fr_mt ? '|' + ctx.fr_mt : '');
    }
    if (ctx && ctx.gclid) {
      return 'ads:gclid';
    }
    if (ctx && ctx.utm_source) {
      return ctx.utm_source;
    }
    var p = (window.location.pathname || '/').replace(/^\/|\/$/g, '');
    return 'web:' + (p || 'home');
  }

  function pingTrack(slug, src) {
    var u = TRACK_URL + '?slug=' + encodeURIComponent(slug) + '&src=' + encodeURIComponent(src);
    try {
      if (navigator.sendBeacon) {
        navigator.sendBeacon(u);
      } else {
        fetch(u, { mode: 'no-cors', keepalive: true });
      }
    } catch (_) {}
  }

  document.addEventListener('click', function (e) {
    var target = e.target;
    if (!target || !target.closest) return;
    var ctx = captureParams();

    var aWa = target.closest('a[href*="whatsapp.com"], a[href*="wa.me"]');
    if (aWa) {
      var cajitaId = aWa.getAttribute('data-cajita') || '';
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({
        event: 'whatsapp_click_tracked',
        page_path: window.location.pathname || '/',
        fr_kw: ctx.fr_kw || '',
        fr_mt: ctx.fr_mt || '',
        gclid: ctx.gclid || '',
        utm_source: ctx.utm_source || '',
        cajita_id: cajitaId
      });
      pingTrack('fabricio-wa', buildSrc(ctx));
      return;
    }

    var aCall = target.closest('a[href^="tel:"]');
    if (aCall) {
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({
        event: 'llamada_click_tracked',
        page_path: window.location.pathname || '/',
        fr_kw: ctx.fr_kw || '',
        fr_mt: ctx.fr_mt || '',
        gclid: ctx.gclid || '',
        utm_source: ctx.utm_source || ''
      });
    }
  });
})();
