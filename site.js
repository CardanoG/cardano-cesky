/* The edition comes from og:locale, or from the address on the 404 page.
   Never read <html lang>: browser extensions and translators rewrite it
   (a Czech page then hid nothing and showed the news under the home view). */
const editionLocale = document.querySelector('meta[property="og:locale"]');
const czech = editionLocale ? editionLocale.content.indexOf('cs') === 0 : !/^\/en(\/|$)/.test(location.pathname);
// The 404 page is Czech; addresses under /en/ get the English version.
const englishErrorPage = document.getElementById('not-found-en');
if (englishErrorPage && !czech) {
  document.getElementById('not-found').replaceChildren(englishErrorPage.content.cloneNode(true));
  document.documentElement.lang = 'en';
  document.title = englishErrorPage.dataset.title;
}
const locale = czech ? 'cs-CZ' : 'en-GB';
const copy = czech ? {
  pages: { zpravy: 'Denní zprávy', jak: 'Technologie', ekonomika: 'Ekonomika', staking: 'Staking', ery: 'Historie', sprava: 'Správa', midnight: 'Midnight', zacit: 'Jak začít', 'o-webu': 'O webu' },
  reward: 'První možná výplata',
  epoch: 'epocha',
  today: 'Dnešní analýza',
  altcoinsToday: 'Dnešní analýza altů',
  cryptoToday: 'Dnešní krypto přehled',
  macroToday: 'Dnešní kryptomakro',
  loading: 'Načítám analýzu…',
  empty: 'Analýza je prázdná.',
  noArchive: 'V archivu zatím nejsou starší analýzy.',
  published: 'Vydáno',
  updated: 'Aktualizováno',
  unavailable: 'Dnešní analýza zatím není k dispozici.',
} : {
  pages: { zpravy: 'Daily news', jak: 'Technology', ekonomika: 'Economics', staking: 'Staking', ery: 'History', sprava: 'Governance', midnight: 'Midnight', zacit: 'Get started', 'o-webu': 'About' },
  reward: 'Earliest possible payout',
  epoch: 'epoch',
  today: 'Today’s briefing',
  altcoinsToday: 'Today’s altcoin briefing',
  cryptoToday: 'Today’s crypto briefing',
  macroToday: 'Today’s crypto macro briefing',
  loading: 'Loading the briefing…',
  empty: 'The briefing is empty.',
  noArchive: 'No older issues are available in the archive yet.',
  published: 'Published',
  updated: 'Updated',
  unavailable: 'Today’s English briefing is not available yet.',
};

// Project the wireframe onto the canvas while keeping the image sharp at each size.
(() => {
  const canvas = document.getElementById('network-art');
  if (!canvas) return;
  const context = canvas.getContext('2d');
  if (!context) return;
  const tau = 2 * Math.PI;

  function drawNetwork(width, height) {
    if (!width || !height) return;
    const density = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * density);
    canvas.height = Math.round(height * density);
    context.scale(density, density);

    const spread = Math.min(width * .325, height * .46);
    const centerX = width * (width > 420 ? .64 : .50);
    const centerY = height * .46;
    const ink = '195, 175, 255';
    const bright = '237, 228, 255';
    const tilt = 1.05;
    const turn = -.49;
    const cosTilt = Math.cos(tilt);
    const sinTilt = Math.sin(tilt);
    const cosTurn = Math.cos(turn);
    const sinTurn = Math.sin(turn);

    function project(u, v, radius = .84, tube = .28) {
      const wave = 1 + .07 * Math.sin(3 * u + .40);
      const ring = radius + tube * wave * Math.cos(v);
      const x = ring * Math.cos(u);
      const y = ring * Math.sin(u);
      const z = tube * wave * Math.sin(v);
      const rotatedY = y * cosTilt - z * sinTilt;
      const depth = y * sinTilt + z * cosTilt;
      const scale = spread * (1 + depth * .15);
      return {
        x: centerX + scale * (x * cosTurn - rotatedY * sinTurn),
        y: centerY + scale * (x * sinTurn + rotatedY * cosTurn),
        depth,
      };
    }

    function line(points, color, opacity, weight) {
      context.beginPath();
      context.moveTo(points[0].x, points[0].y);
      points.slice(1).forEach(point => context.lineTo(point.x, point.y));
      context.lineWidth = weight;
      context.strokeStyle = 'rgba(' + color + ',' + opacity + ')';
      context.stroke();
    }

    function dot(point, radius, color, opacity) {
      context.beginPath();
      context.arc(point.x, point.y, radius, 0, tau);
      context.fillStyle = 'rgba(' + color + ',' + opacity + ')';
      context.fill();
    }

    function curve(steps, position) {
      return Array.from({ length: steps + 1 }, (_, step) => position(tau * step / steps));
    }

    for (const radius of [1.24, 1.37, 1.48]) {
      line(curve(110, u => project(u, 0, radius, 0)), ink, radius === 1.37 ? .31 : .17, .75);
    }
    for (let index = 0; index < 18; index++) {
      const u = tau * index / 18;
      line([project(u, 0, 1.34, 0), project(u, 0, 1.42, 0)], ink, .32, .8);
    }
    for (let index = 0; index < 20; index++) {
      const v = tau * index / 20;
      line(curve(100, u => project(u, v)), ink, .32 + .13 * Math.sin(v), index % 5 === 0 ? 1.15 : .59);
    }
    for (let index = 0; index < 44; index++) {
      const u = tau * index / 44;
      line(curve(26, v => project(u, v)), ink, index % 4 === 0 ? .48 : .25, .67);
    }
    line(curve(130, u => project(u, 2 * u)), bright, .72, 1.2);

    for (let index = 0; index < 120; index++) {
      const u = tau * ((index * 37) % 120) / 120;
      const v = tau * ((index * 19) % 49) / 49;
      const point = project(u, v);
      const strong = index % 13 === 0;
      if (strong) dot(point, 4.8, ink, .21);
      dot(point, strong ? 2.15 : .85, bright, strong ? .94 : .31 + .31 * (point.depth + 1) / 2);
    }
    for (const u of [0, 1.3, 2.9, 4.7, 5.52]) {
      const point = project(u, 0, 1.37, 0);
      dot(point, 5, ink, .19);
      dot(point, 2.05, bright, .89);
    }
  }

  const observer = new ResizeObserver(([entry]) => {
    drawNetwork(entry.contentRect.width, entry.contentRect.height);
  });
  observer.observe(canvas);
})();

(function () {
  var START = 1596059091000, LEN = 432000000, FIRST = 208, DAY = 86400000;
  var $ = function (id) { return document.getElementById(id); };
  var pad = function (n) { return String(n).padStart(2, '0'); };
  var num = function (n) { return n.toLocaleString(locale); };
  var epochOf = function (t) { return FIRST + Math.floor((t - START) / LEN); };
  var startOf = function (n) { return START + (n - FIRST) * LEN; };
  var delegationInput = $('deleg-date');
  var delegationResult = $('delegation-result');
  var delegationError = $('delegation-error');
  var delegationAnnouncement = $('delegation-announcement');
  var epochProgress = $('epoch-progress');
  var delegationStorageKey = '45b.delegationUtc';
  var delegationDateFormat = new Intl.DateTimeFormat(locale, {
    day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'
  });
  var lastPlanEpoch, lastPlanDay;

  function updateClock(now, n) {
    var left = Math.ceil((startOf(n + 1) - now) / 1000);
    /* Whole minutes, rounded up: nothing on the page changes every second, so the clock needs no pause button. */
    var minutes = Math.ceil(left / 60);
    var d = Math.floor(minutes / 1440), h = Math.floor(minutes % 1440 / 60), m = minutes % 60;
    var leftText = d + ' d ' + pad(h) + ':' + pad(m);
    var leftCell = $('epoch-left');
    if (leftCell.textContent !== leftText) leftCell.textContent = leftText;
    $('epoch-number').textContent = n;
    var inEpoch = now - startOf(n), progress = inEpoch / LEN * 100;
    epochProgress.value = progress;
    $('h-slotEpoch').textContent = num(Math.floor(inEpoch / 1000));
    $('h-slotAbs').textContent = num(4492800 + Math.floor((now - START) / 1000));
    var percent = (Math.floor(progress * 10) / 10).toLocaleString(locale, {
      minimumFractionDigits: 1, maximumFractionDigits: 1
    });
    $('h-pct').textContent = percent;
    epochProgress.setAttribute('aria-valuetext', percent + ' %');
  }

  function tick() {
    var now = Date.now(), n = epochOf(now);
    if (epochProgress) updateClock(now, n);
    if (delegationResult && !delegationInput.value && (lastPlanEpoch !== n || lastPlanDay !== Math.floor(now / DAY))) {
      plan(now);
    }
  }

  function fee() {
    var size = Number($('fee-size').value) || 400;
    $('h-feeBytes').textContent = num(size);
    $('h-feeAda').textContent = ((155381 + 44 * size) / 1e6).toLocaleString(locale, {
      minimumFractionDigits: 6, maximumFractionDigits: 6
    });
  }

  function plan(now) {
    var picked = delegationInput.value;
    var t = picked ? Date.parse(picked + 'Z') : now;
    var valid = delegationInput.validity.valid && Number.isFinite(t) && t >= START;
    delegationInput.setAttribute('aria-invalid', String(!valid));
    /* Only an error that is shown belongs to the field's description. */
    delegationInput.setAttribute('aria-describedby', valid ? 'delegation-time-help' : 'delegation-time-help delegation-error');
    delegationResult.hidden = !valid;
    delegationError.hidden = valid;
    lastPlanEpoch = epochOf(now);
    lastPlanDay = Math.floor(now / DAY);
    if (!valid) {
      if (delegationAnnouncement) delegationAnnouncement.textContent = '';
      return;
    }

    var n = epochOf(t);
    [0, 1, 2, 4].forEach(function (offset, i) {
      var milestoneEpoch = n + offset;
      $('d' + (i + 1)).textContent = delegationDateFormat.format(offset ? startOf(milestoneEpoch) : t);
      $('e' + (i + 1)).textContent = milestoneEpoch;
    });
    $('seg1').style.flexGrow = ((startOf(n + 1) - t) / DAY).toFixed(2);
    $('seg2').style.flexGrow = 5;
    $('seg3').style.flexGrow = 10;
    if (delegationAnnouncement) {
      var message = copy.reward + ' ' + delegationDateFormat.format(startOf(n + 4))
        + ', ' + copy.epoch + ' ' + (n + 4) + '.';
      if (delegationAnnouncement.textContent !== message) delegationAnnouncement.textContent = message;
    }
  }

  function restoreDelegation() {
    try {
      delegationInput.value = sessionStorage.getItem(delegationStorageKey) || '';
    } catch (error) {
      // The planner still works when storage is blocked.
    }
    plan(Date.now());
  }

  function updateDelegation() {
    try {
      if (delegationInput.value) {
        sessionStorage.setItem(delegationStorageKey, delegationInput.value);
      } else {
        sessionStorage.removeItem(delegationStorageKey);
      }
    } catch (error) {
      // Keep using the value in the input when storage is blocked.
    }
    plan(Date.now());
  }

  var feeInput = $('fee-size');
  if (feeInput) {
    feeInput.addEventListener('input', fee);
    feeInput.disabled = false;
    fee();
  }
  if (delegationResult) {
    var useCurrentTime = $('delegation-now');
    delegationInput.disabled = false;
    useCurrentTime.disabled = false;
    delegationInput.addEventListener('input', updateDelegation);
    useCurrentTime.addEventListener('click', function () {
      delegationInput.value = '';
      updateDelegation();
    });
    restoreDelegation();
    window.addEventListener('pageshow', function (event) {
      if (event.persisted) restoreDelegation();
    });
  }
  if (!epochProgress && !delegationResult) return;
  /* One update per minute, timed to the moment the countdown changes (epochs start at :51 s).
     Nothing on the page then updates every second, so it needs no pause control (WCAG 2.2.2). */
  var timer;
  function nextMinute() { return 60000 - (Date.now() - START) % 60000 + 50; }
  function restartTimer() {
    clearTimeout(timer);
    if (document.hidden) return;
    tick();
    timer = setTimeout(function loop() {
      tick();
      timer = setTimeout(loop, nextMinute());
    }, nextMinute());
  }
  var epochDetails = $('epoch-details');
  if (epochDetails) epochDetails.addEventListener('toggle', function () { if (epochDetails.open) tick(); });
  if (epochProgress) {
    epochProgress.hidden = false;
    var readout = $('epoch-readout');
    if (readout) readout.hidden = false;
  }
  restartTimer();
  document.addEventListener('visibilitychange', restartTimer);
})();

/* Guide pages navigate normally so the browser can restore position on Back.
   The language homepages still serve the news view and redirect old guide fragments. */
(function () {
  var guide = document.querySelector('main[data-guide-view]');
  if (guide) {
    var navigation = performance.getEntriesByType('navigation')[0];
    var scrollers = Array.from(guide.querySelectorAll('.tblwrap, pre.code'));
    if (scrollers.length) {
      // The browser restores page scroll on Back, but may reset nested scrollers.
      var offsets = history.state && history.state.guideScrollLeft;
      if (navigation && navigation.type === 'back_forward' && offsets) {
        scrollers.forEach(function (scroller, index) { scroller.scrollLeft = offsets[index] || 0; });
      }
      window.addEventListener('pagehide', function () {
        var positions = scrollers.map(function (scroller) { return scroller.scrollLeft; });
        history.replaceState({ ...history.state, guideScrollLeft: positions }, '');
      });
    }
    return;
  }

  var EN = { zpravy: 'news', jak: 'technology', ekonomika: 'economics', staking: 'staking', ery: 'history', sprava: 'governance', midnight: 'midnight', zacit: 'get-started', 'o-webu': 'about' };
  var VIEW = {};
  Object.keys(EN).forEach(function (k) { VIEW[k] = k; VIEW[EN[k]] = k; });
  function viewOf(hash) {
    var h = hash.replace(/^#/, '');
    return Object.prototype.hasOwnProperty.call(VIEW, h) ? VIEW[h] : 'home';
  }
  function hashFor(v, cs) { return v === 'home' ? '' : (cs ? v : EN[v]); }
  window.siteView = function () { return viewOf(location.hash); };

  var siteTitle = document.title;
  var parts = document.querySelectorAll('[data-view]');
  var brand = document.querySelector('.site-brand');
  var newsLink = document.querySelector('.site-nav a[href="' + (czech ? '#zpravy' : '#news') + '"]');
  if (!newsLink) return;
  var languageLinks = document.querySelectorAll('.language-switch a');
  /* Without anchor targets the browser does not jump down; the router shows the view instead. */
  Array.prototype.forEach.call(parts, function (el) { el.removeAttribute('id'); });
  Array.prototype.forEach.call(document.querySelectorAll('.anchor-alias'), function (el) { el.removeAttribute('id'); });
  function route(restoreTop) {
    /* An in-page skip keeps the active view. A fresh #obsah link opens the homepage. */
    if (restoreTop && location.hash === '#obsah') return;
    var fragment = location.hash.slice(1);
    if (czech && !Object.prototype.hasOwnProperty.call(EN, fragment) && Object.prototype.hasOwnProperty.call(VIEW, fragment)) {
      /* English addresses such as /#technology date from the day English was served at /:
         keep them in English, as the links for visitors without JavaScript do. */
      var englishView = VIEW[fragment];
      location.replace('/en/' + (englishView === 'zpravy' ? location.search + '#news' : EN[englishView] + '/' + location.search));
      return;
    }
    var v = viewOf(location.hash);
    if (v !== 'home' && v !== 'zpravy') {
      location.replace((czech ? '/' : '/en/') + hashFor(v, czech) + '/' + location.search);
      return;
    }
    Array.prototype.forEach.call(parts, function (el) { el.hidden = el.getAttribute('data-view') !== v; });
    if (v === 'home') brand.setAttribute('aria-current', 'page'); else brand.removeAttribute('aria-current');
    if (v === 'zpravy') newsLink.setAttribute('aria-current', 'page'); else newsLink.removeAttribute('aria-current');
    Array.prototype.forEach.call(languageLinks, function (link) {
      var target = hashFor(v, link.getAttribute('hreflang') === 'cs');
      link.setAttribute('href', link.pathname + (target ? '#' + target : ''));
    });
    document.title = copy.pages[v] ? copy.pages[v] + ' · ' + siteTitle : siteTitle;
    if (restoreTop) {
      window.scrollTo(0, 0);
      setTimeout(function () { window.scrollTo(0, 0); }, 0);
    }
  }
  window.addEventListener('hashchange', function () { route(true); });
  /* The brand link leads to this same page, so switch to the home view here
     instead of relying on the browser to reload the page without the #hash. */
  brand.addEventListener('click', function (e) {
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (brand.pathname !== location.pathname) return;
    e.preventDefault();
    if (location.hash) {
      history.pushState(null, '', location.pathname + location.search);
      route(true);
    } else {
      window.scrollTo(0, 0);
    }
  });
  window.addEventListener('popstate', function () { route(true); });
  route(false);
})();
(function () {
  if (!document.getElementById('tab-cm')) return;
  var DAYS = 14;
  var $ = function (id) { return document.getElementById(id); };
  var pragueDay = function (t) { return new Date(t).toLocaleDateString('sv-SE', { timeZone: 'Europe/Prague' }); };
  var longDate = function (day) { return new Date(day + 'T12:00:00').toLocaleDateString(locale, { weekday: 'long', day: 'numeric', month: 'long' }); };
  var KEEP = { H1: 1, H2: 1, H3: 1, H4: 1, P: 1, UL: 1, OL: 1, LI: 1, STRONG: 1, B: 1, EM: 1, I: 1, BR: 1, A: 1, BLOCKQUOTE: 1 };
  var DROP = { SCRIPT: 1, STYLE: 1, IFRAME: 1, OBJECT: 1, EMBED: 1, NOSCRIPT: 1, TEMPLATE: 1, SVG: 1, MATH: 1, FORM: 1, INPUT: 1, BUTTON: 1, IMG: 1, VIDEO: 1, AUDIO: 1, LINK: 1, META: 1 };

  function el(tag, css, text, cls) {
    var e = document.createElement(tag);
    if (css) e.style.cssText = css;
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /* Grok's HTML is untrusted: rebuild it from a short list of tags, no attributes except safe links. */
  function cleanInto(src, dst) {
    Array.prototype.forEach.call(src.childNodes, function (n) {
      if (n.nodeType === 3) { dst.appendChild(document.createTextNode(n.nodeValue)); return; }
      if (n.nodeType !== 1 || DROP[n.tagName]) return;
      if (!KEEP[n.tagName]) { cleanInto(n, dst); return; }
      var out = document.createElement(n.tagName);
      if (n.tagName === 'A') {
        var href = (n.getAttribute('href') || '').trim();
        if (!/^https:\/\//i.test(href)) { cleanInto(n, dst); return; }
        out.href = href;
        out.target = '_blank';
        out.rel = 'noopener noreferrer nofollow';
      }
      cleanInto(n, out);
      dst.appendChild(out);
    });
  }

  function pretty(t) {
    t = (t || '').replace(/\s+/g, ' ').trim().replace(/^(?:ČÁST|PART)\s*\d+\s*[—–-]\s*/i, '');
    if (t && t.indexOf(' ') > 0 && t === t.toUpperCase()) t = t.charAt(0) + t.slice(1).toLowerCase();
    return t;
  }

  /* Split into title (h1), intro (before the first h2) and one part per h2. */
  function parse(html) {
    var doc = new DOMParser().parseFromString(html, 'text/html');
    var heading = doc.querySelector('h1[data-issue-date]');
    var date = heading ? heading.getAttribute('data-issue-date') : '';
    var issueDate = /^\d{4}-\d{2}-\d{2}$/.test(date) && !isNaN(Date.parse(date)) ? date : '';
    var frag = document.createDocumentFragment();
    cleanInto(doc.body, frag);
    var res = { title: '', issueDate: issueDate, intro: [], parts: [] }, cur = null;
    Array.prototype.slice.call(frag.childNodes).forEach(function (n) {
      if (n.nodeType === 3 && !n.nodeValue.trim()) return;
      if (n.tagName === 'H1' && !res.title) { res.title = n.textContent.replace(/\s+/g, ' ').trim(); return; }
      if (n.tagName === 'H2') { cur = { title: pretty(n.textContent), nodes: [] }; res.parts.push(cur); return; }
      if (n.nodeType === 3) { var p = el('p'); p.appendChild(n); n = p; }
      (cur ? cur.nodes : res.intro).push(n);
    });
    return res;
  }

  var NO_NEWS = new RegExp('^(?:dnes\\s*:?\\s*|today\\s*:?\\s*|za\\s+posledních\\s+\\d+\\s+hodin\\s*,?\\s*|in\\s+the\\s+(?:last|past)\\s+\\d+\\s+hours\\s*,?\\s*)?' +
    '(?:nic\\s+nového|nic\\s+podstatného|žádn\\S*\\s+(?:\\S+\\s+){0,3}novink\\S*|bez\\s+(?:\\S+\\s+){0,2}novinek' +
    '|nothing\\s+new|no\\s+(?:\\S+\\s+){0,3}(?:news|updates|developments))', 'i');

  function render(target, b) {
    target.textContent = '';
    if (b.intro.length) {
      var box = el('div', '', null, 'brief brief-key');
      b.intro.forEach(function (n) { box.appendChild(n); });
      target.appendChild(box);
    }
    /* A card that opens by saying there is no news is not shown. Same rule as tools/render_news.py. */
    var parts = b.parts.filter(function (part) {
      var text = part.nodes.map(function (n) { return n.textContent; }).join('').replace(/\s+/g, ' ').trim();
      return text && !NO_NEWS.test(text);
    });
    if (parts.length) {
      var grid = el('div', '', null, 'brief-grid');
      parts.forEach(function (part) {
        var dark = /midnight/i.test(part.title);
        var art = el('article', '', null, dark ? 'brief brief-card brief-night' : 'brief brief-card');
        art.appendChild(el('h2', '', part.title));
        part.nodes.forEach(function (n) { art.appendChild(n); });
        grid.appendChild(art);
      });
      target.appendChild(grid);
    }
    if (!b.intro.length && !parts.length) target.appendChild(el('p', '', copy.empty));
  }

  function get(url) {
    return fetch(url, { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.text().then(function (t) { return { text: t, modified: r.headers.get('Last-Modified') }; });
    });
  }

  function archive(px, base, latestText) {
    var box = $(px + '-archive'), note = $(px + '-archive-note'), days = [];
    for (var i = 1; i <= DAYS; i++) days.push(pragueDay(Date.now() - i * 864e5));
    Promise.all(days.map(function (day) {
      return get(base + day + '.html').then(function (r) { return { day: day, text: r.text }; }, function () { return null; });
    })).then(function (items) {
      box.textContent = '';
      items = items.filter(function (x) { return x && x.text.trim() && x.text.trim() !== latestText; });
      items.forEach(function (x) {
        var det = el('details', '', null, 'arch');
        var sum = el('summary', '', longDate(x.day));
        var body = el('div', '', null, 'stack arch-content');
        det.appendChild(sum);
        det.appendChild(body);
        det.addEventListener('toggle', function () { if (det.open && !body.childNodes.length) render(body, parse(x.text)); });
        box.appendChild(det);
      });
      note.textContent = items.length ? '' : copy.noArchive;
      if (!items.length) box.style.borderTop = 'none';
    });
  }

  /* Daily audio (Czech edition only). tools/render_news.py embeds the players at build time;
     this adds them in the browser when the build was late. Same markup as render_audio(). */
  var AUDIO_BASE = 'https://cardanog.github.io/45b-audio/';
  var AUDIO_LABEL = { x: 'Cardano + Midnight', m: 'Makro' };
  var audioManifest = null;

  /* Returns { day: 'YYYY-MM-DD', urls: { x: url, m: url } } or null for an untrusted manifest. */
  function audioFromManifest(m) {
    if (!m || typeof m !== 'object' || m.base !== AUDIO_BASE) return null;
    if (typeof m.day !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(m.day) || isNaN(Date.parse(m.day))) return null;
    var files = m.files && typeof m.files === 'object' ? m.files : {}, urls = {};
    Object.keys(AUDIO_LABEL).forEach(function (px) {
      var rel = Object.prototype.hasOwnProperty.call(files, px) ? files[px] : null;
      if (typeof rel === 'string' && /^(cardano-midnight|makro)\/\d{4}-\d{2}-\d{2}\.m4a$/.test(rel)) urls[px] = AUDIO_BASE + rel;
    });
    return { day: m.day, urls: urls };
  }

  /* True when the player for this tab belongs into the briefing of the given issue day. */
  function audioWanted(audio, px, issueDate, hasAudio) {
    return !!(audio && issueDate && issueDate === audio.day && audio.urls[px] && !hasAudio);
  }

  function placeAudio(px) {
    var target = $(px + '-brief');
    if (!audioManifest || !target) return;
    var url = audioManifest.urls[px];
    if (!audioWanted(audioManifest, px, target.getAttribute('data-issue-date'), !!target.querySelector('audio'))) return;
    var titleId = 'daily-audio-title-' + px;
    var figure = el('figure', 'gap: 8px; margin: 0', null, 'stack');
    var caption = el('figcaption');
    caption.id = titleId;
    caption.appendChild(el('strong', '', 'Poslechnout přehled · ' + AUDIO_LABEL[px]));
    caption.appendChild(document.createElement('br'));
    caption.appendChild(el('span', '', 'Audiopřehled vytvořený pomocí AI v NotebookLM', 'small muted'));
    var audio = el('audio', 'width: 100%; max-width: 32rem');
    audio.controls = true;
    audio.preload = 'none';
    audio.setAttribute('aria-labelledby', titleId);
    var source = document.createElement('source');
    source.src = url;
    source.type = 'audio/mp4';
    var link = el('a', '', 'Stáhnout audio');
    link.href = url;
    audio.appendChild(source);
    audio.appendChild(link);
    figure.appendChild(caption);
    figure.appendChild(audio);
    target.insertBefore(figure, target.firstChild);
  }

  function loadAudio() {
    if (!czech || typeof fetch !== 'function') return;
    fetch(AUDIO_BASE + 'audio.json', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (m) {
        audioManifest = audioFromManifest(m);
        Object.keys(AUDIO_LABEL).forEach(placeAudio);
      })
      .catch(function () {});
  }

  function feed(px, base, fallbackTitle) {
    /* tools/render_news.py already wrote the briefing and archive into the page: keep them. */
    var rendered = $(px + '-brief').getAttribute('data-issue-date');
    if (rendered) {
      $(px + '-stale').hidden = rendered >= pragueDay(Date.now() - 2 * 864e5);
      return;
    }
    $(px + '-today-title').textContent = fallbackTitle;
    $(px + '-brief').appendChild(el('p', '', copy.loading));
    get(base + 'latest.html?h=' + Math.floor(Date.now() / 36e5))
      .then(function (r) {
        var b = parse(r.text);
        render($(px + '-brief'), b);
        if (b.issueDate) $(px + '-brief').setAttribute('data-issue-date', b.issueDate);
        if (czech) placeAudio(px);
        var t = r.modified ? new Date(r.modified) : null;
        if (b.issueDate) {
          $(px + '-updated').textContent = copy.published + ' ' + longDate(b.issueDate);
          $(px + '-stale').hidden = b.issueDate >= pragueDay(Date.now() - 2 * 864e5);
        } else if (t && !isNaN(t)) {
          $(px + '-updated').textContent = copy.updated + ' ' + t.toLocaleString(locale, { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
          $(px + '-stale').hidden = Date.now() - t.getTime() < 48 * 36e5;
        } else {
          $(px + '-updated').textContent = '';
        }
        $(px + '-today-title').textContent = b.title || fallbackTitle;
        archive(px, base, r.text.trim());
      })
      .catch(function () {
        $(px + '-updated').textContent = '';
        $(px + '-brief').textContent = '';
        $(px + '-brief').appendChild(el('p', '', copy.unavailable));
        if (!czech) {
          var link = el('a', '', 'Read the Czech edition');
          link.href = '/#zpravy';
          link.hreflang = 'cs';
          $(px + '-brief').appendChild(link);
        }
        archive(px, base, '');
      });
  }

  /* Tabs: Cardano + Midnight / Alty / Krypto / Makro */
  var tabs = [$('tab-cm'), $('tab-alt'), $('tab-kr'), $('tab-mk')];
  function select(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      $(t.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) tab.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(t); });
    t.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        select(tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length], true);
      } else if (e.key === 'Home' || e.key === 'End') {
        e.preventDefault();
        select(tabs[e.key === 'Home' ? 0 : tabs.length - 1], true);
      }
    });
  });

  Array.prototype.forEach.call(document.querySelectorAll('[data-placeholder]'), function (n) { n.remove(); });
  select(tabs[0]);
  /* Load the briefings and their archive only once someone opens the news page. */
  var started = false;
  function startFeeds() {
    if (started || window.siteView() !== 'zpravy') return;
    started = true;
    window.removeEventListener('hashchange', startFeeds);
    feed('x', czech ? '/briefing/' : '/briefing/en/', copy.today);
    feed('a', czech ? '/briefing/alty/' : '/briefing/en/altcoins/', copy.altcoinsToday);
    feed('k', czech ? '/briefing/krypto/' : '/briefing/en/crypto/', copy.cryptoToday);
    feed('m', czech ? '/briefing/makro/' : '/briefing/en/macro/', copy.macroToday);
    loadAudio();
  }
  window.addEventListener('hashchange', startFeeds);
  startFeeds();
})();
