(function () {
  var STORAGE_KEY = 'fr_ads_ctx';
  var TRACK_URL = 'https://aprobala-app.943ari.workers.dev/ir/track';
  var dlClickStart = 0;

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

  function detectAiRef(referrer) {
    if (!referrer) return '';
    var host = '';
    try {
      host = (new URL(referrer)).hostname.toLowerCase();
    } catch (_) {
      host = String(referrer).toLowerCase();
    }
    if (host.indexOf('chatgpt.com') !== -1 || host.indexOf('chat.openai.com') !== -1) return 'chatgpt';
    if (host.indexOf('perplexity.ai') !== -1) return 'perplexity';
    if (host.indexOf('claude.ai') !== -1) return 'claude';
    if (host.indexOf('gemini.google.com') !== -1) return 'gemini';
    if (host.indexOf('copilot.microsoft.com') !== -1) return 'copilot';
    return '';
  }

  function captureParams() {
    var params;
    var ctx = readCtx();
    var changed = false;
    try {
      params = new URLSearchParams(window.location.search || '');
    } catch (_) {
      params = null;
    }
    if (params) {
      var keys = ['fr_kw', 'fr_mt', 'gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term'];
      for (var i = 0; i < keys.length; i++) {
        var val = params.get(keys[i]);
        if (val) {
          ctx[keys[i]] = String(val).slice(0, 120);
          changed = true;
        }
      }
    }
    if (!ctx.ai_ref && typeof document !== 'undefined' && document.referrer) {
      var ai = detectAiRef(document.referrer);
      if (ai) {
        ctx.ai_ref = ai;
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

  if (initialCtx && (initialCtx.fr_kw || initialCtx.gclid || initialCtx.utm_source || initialCtx.ai_ref)) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({
      event: 'fr_ads_context',
      fr_kw: initialCtx.fr_kw || '',
      fr_mt: initialCtx.fr_mt || '',
      gclid: initialCtx.gclid || '',
      utm_source: initialCtx.utm_source || '',
      utm_medium: initialCtx.utm_medium || '',
      utm_campaign: initialCtx.utm_campaign || '',
      ai_ref: initialCtx.ai_ref || '',
      page_path: window.location.pathname || '/'
    });
  }

  if (window.__frTrackBound) return;
  window.__frTrackBound = true;

  function getPageLang() {
    try {
      var lang = (document.documentElement && document.documentElement.lang) || '';
      return lang ? String(lang).slice(0, 16) : 'es';
    } catch (_) {
      return 'es';
    }
  }

  function buildSrc(ctx, cajitaId) {
    var suf = cajitaId ? '|' + cajitaId : '';
    if (ctx && ctx.fr_kw) {
      return 'ads:' + ctx.fr_kw + (ctx.fr_mt ? '|' + ctx.fr_mt : '') + suf;
    }
    if (ctx && ctx.gclid) {
      return 'ads:gclid' + suf;
    }
    if (ctx && ctx.utm_source) {
      return ctx.utm_source + suf;
    }
    if (ctx && ctx.ai_ref) {
      return 'ai:' + ctx.ai_ref + suf;
    }
    var p = (window.location.pathname || '/').replace(/^\/|\/$/g, '');
    return 'web:' + (p || 'home') + suf;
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

  function alreadyPushedCajita(startIdx) {
    var dl = window.dataLayer || [];
    for (var i = Math.max(0, startIdx); i < dl.length; i++) {
      if (dl[i] && dl[i].event === 'whatsapp_cajita_especifica') {
        return true;
      }
    }
    return false;
  }

  document.addEventListener('click', function () {
    dlClickStart = (window.dataLayer || []).length;
  }, true);

  document.addEventListener('click', function (e) {
    var target = e.target;
    if (!target || !target.closest) return;
    var ctx = captureParams();
    var pageLang = getPageLang();

    var aWa = target.closest('a[href*="whatsapp.com"], a[href*="wa.me"]');
    if (aWa) {
      var cajitaId = aWa.getAttribute('data-cajita') || '';
      window.dataLayer = window.dataLayer || [];
      if (cajitaId && !alreadyPushedCajita(dlClickStart)) {
        window.dataLayer.push({
          event: 'whatsapp_cajita_especifica',
          cajita_id: cajitaId,
          page_language: pageLang,
          page_path: window.location.pathname || '/',
          fr_kw: ctx.fr_kw || '',
          fr_mt: ctx.fr_mt || '',
          gclid: ctx.gclid || '',
          utm_source: ctx.utm_source || '',
          ai_ref: ctx.ai_ref || ''
        });
      }
      window.dataLayer.push({
        event: 'whatsapp_click_tracked',
        page_path: window.location.pathname || '/',
        page_language: pageLang,
        fr_kw: ctx.fr_kw || '',
        fr_mt: ctx.fr_mt || '',
        gclid: ctx.gclid || '',
        utm_source: ctx.utm_source || '',
        ai_ref: ctx.ai_ref || '',
        cajita_id: cajitaId
      });
      pingTrack('fabricio-wa', buildSrc(ctx, cajitaId));
      return;
    }

    var aCall = target.closest('a[href^="tel:"]');
    if (aCall) {
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({
        event: 'llamada_click_tracked',
        page_path: window.location.pathname || '/',
        page_language: pageLang,
        fr_kw: ctx.fr_kw || '',
        fr_mt: ctx.fr_mt || '',
        gclid: ctx.gclid || '',
        utm_source: ctx.utm_source || '',
        ai_ref: ctx.ai_ref || ''
      });
    }
  });
})();
