/* Shared timeline logic. Renders the time band + source bubble, and exposes:
 *   window.SugarTimeline.focus(id)   -> scroll to + open an event (no select callback; used by the map)
 *   window.SugarTimeline.events      -> the event array
 *   window.SugarTimeline.get(id)     -> one event
 *   window.SugarTimeline.eraColor(e) -> the era colour (so the map markers match)
 * and calls window.SUGAR_ON_SELECT(id, event) when the USER clicks a timeline marker
 * (so the host page can react — e.g. fly the map there). */
(function () {
  var EVENTS = (window.SUGAR_TIMELINE && window.SUGAR_TIMELINE.events) || [];
  var eventsById = {}, markersById = {}, activeId = null;
  EVENTS.forEach(function (e) { eventsById[e.id] = e; });

  // --- Era -> bucket -> colour (drives marker colour + legend) -------------
  var BUCKETS = [
    [/tradition/i,                  'Music & oral tradition', '#6a4c93'],
    [/Abolition|revolution/i,       'Abolition & revolution', '#e76f51'],
    [/Indenture/i,                  'Indenture & migration',  '#2d6a4f'],
    [/slave|slavery|Emancipation/i, 'Atlantic slavery',       '#9d2235'],
    [/Medieval|Early modern/i,      'Medieval & early modern','#2a9d8f'],
    [/Ancient/i,                    'Ancient world',          '#b5651d'],
    [/.*/,                          'Modern reflection',      '#495867']
  ];
  function bucket(era) {
    for (var i = 0; i < BUCKETS.length; i++) if (BUCKETS[i][0].test(era || '')) return BUCKETS[i];
    return BUCKETS[BUCKETS.length - 1];
  }
  function yearLabel(y) {
    if (y < 0) return Math.abs(y) + ' BCE';
    if (y < 1000) return y + ' CE';
    return String(y);
  }
  function escapeHtml(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function firstUrl(e) {
    var ss = e.sources || [];
    for (var i = 0; i < ss.length; i++) if (ss[i].url) return ss[i].url;
    return null;
  }

  // --- Layout state --------------------------------------------------------
  var canvas = document.getElementById('canvas');
  var scroller = document.getElementById('scroller');
  var PAD = 70, LANE_H = 34, LANE_TOP = 40;
  var pxPerYear = 3;
  var minYear = Math.min.apply(null, EVENTS.map(function (e) { return e.year_start; }));
  var maxYear = Math.max.apply(null, EVENTS.map(function (e) { return e.year_end != null ? e.year_end : e.year_start; }));
  function x(year) { return PAD + (year - minYear) * pxPerYear; }

  function assignLanes(items) {
    var laneEnds = [];
    items.forEach(function (it) {
      for (var l = 0; l < laneEnds.length; l++) {
        if (it.x0 > laneEnds[l] + 6) { it.lane = l; laneEnds[l] = it.x1; return; }
      }
      it.lane = laneEnds.length; laneEnds.push(it.x1);
    });
    return laneEnds.length;
  }
  function niceStep() {
    var steps = [10, 25, 50, 100, 250, 500, 1000, 2000];
    for (var i = 0; i < steps.length; i++) if (steps[i] * pxPerYear >= 95) return steps[i];
    return 2000;
  }

  function render() {
    canvas.innerHTML = '';
    markersById = {};
    canvas.style.width = (x(maxYear) + PAD) + 'px';

    var step = niceStep();
    var first = Math.ceil(minYear / step) * step;
    for (var y = first; y <= maxYear; y += step) {
      if (y === 0) continue;
      var gl = document.createElement('div');
      gl.className = 'gridline'; gl.style.left = x(y) + 'px'; canvas.appendChild(gl);
      var gt = document.createElement('div');
      gt.className = 'gridlabel'; gt.style.left = x(y) + 'px'; gt.textContent = yearLabel(y);
      canvas.appendChild(gt);
    }

    var items = EVENTS.map(function (e) {
      var isDur = e.year_end != null;
      var x0 = x(e.year_start);
      var x1 = isDur ? x(e.year_end) : x0 + 26;
      return { e: e, isDur: isDur, x0: x0, x1: Math.max(x1, x0 + 26) };
    }).sort(function (a, b) { return a.x0 - b.x0; });

    var laneCount = assignLanes(items);
    canvas.style.minHeight = (LANE_TOP + laneCount * LANE_H + 30) + 'px';

    items.forEach(function (it) {
      var e = it.e, b = bucket(e.era);
      var m = document.createElement('button');
      m.className = 'marker ' + (it.isDur ? 'duration' : 'point');
      m.style.left = it.x0 + 'px';
      m.style.top = (LANE_TOP + it.lane * LANE_H) + 'px';
      m.style.background = b[2];
      if (it.isDur) {
        m.style.width = Math.max(it.x1 - it.x0, 26) + 'px';
        m.innerHTML = '<span class="lbl">' + escapeHtml(e.title) + '</span>';
      } else {
        m.innerHTML = '<span class="dot"></span><span class="lbl">' + escapeHtml(e.title) + '</span>';
      }
      m.title = e.display_date + ' — ' + e.title;
      m.addEventListener('click', function (ev) {
        ev.stopPropagation();
        openBubble(e, m);
        if (typeof window.SUGAR_ON_SELECT === 'function') { try { window.SUGAR_ON_SELECT(e.id, e); } catch (_) {} }
      });
      markersById[e.id] = m;
      if (e.id === activeId) m.classList.add('active');
      canvas.appendChild(m);
    });
  }

  // --- Source bubble -------------------------------------------------------
  var bubble = document.getElementById('bubble');
  var scrim = document.getElementById('scrim');
  var content = document.getElementById('bubble-content');

  function openBubble(e, marker) {
    var b = bucket(e.era);
    var src = (e.sources && e.sources[0]) || {};
    var img = '';
    (e.sources || []).some(function (s) {
      var u = s.full || s.thumb || s.image_url;
      if (u) { img = '<img src="' + escapeHtml(u) + '" alt="' + escapeHtml(s.caption || e.title) +
              '" onerror="this.style.display=\'none\'">'; return true; }
      return false;
    });
    var link = e.source_url || firstUrl(e);
    var title = link
      ? '<a href="' + escapeHtml(link) + '" target="_blank" rel="noopener">' + escapeHtml(e.title) + '</a>'
      : escapeHtml(e.title);
    var isAudio = /^\s*♪/.test(e.primary_quote || '');
    var place = e.geo && e.geo.place ? '<span class="map-place">📍 ' + escapeHtml(e.geo.place) + '</span>' : '';

    var html = ''
      + '<span class="era-chip" style="background:' + b[2] + '">' + escapeHtml(b[1]) + '</span>' + place
      + img
      + '<h2 id="bubble-title">' + title + '</h2>'
      + '<p class="when">' + escapeHtml(e.display_date) + '</p>'
      + '<div class="body"><p class="framing">' + escapeHtml(e.what_it_is) + '</p>';
    if (e.primary_quote) {
      html += '<blockquote class="source' + (isAudio ? ' audio' : '') + '">' + escapeHtml(e.primary_quote) + '</blockquote>';
      if (e.primary_quote_attr) html += '<p class="attr">— ' + escapeHtml(e.primary_quote_attr) + '</p>';
    }
    if (e.key_quote) html += '<blockquote>&ldquo;' + escapeHtml(e.key_quote) + '&rdquo;</blockquote>';
    html += '</div><div class="meta">';
    if (e.book_pages) html += '<div><strong>In the book:</strong> ' + escapeHtml(e.book_pages) + '</div>';
    if (src.citation || e.source_origin) html += '<div><strong>Source:</strong> ' + escapeHtml(src.citation || e.source_origin) + '</div>';
    if (src.rights) html += '<div><strong>Rights:</strong> ' + escapeHtml(src.rights) + '</div>';
    (e.sources || []).filter(function (s) { return s.type === 'image'; }).forEach(function (s) {
      var c = escapeHtml(s.caption || 'Image');
      html += '<div><strong>Color image:</strong> ' + (s.url
        ? '<a href="' + escapeHtml(s.url) + '" target="_blank" rel="noopener">' + c + '</a>'
        : c) + (s.citation ? ' — ' + escapeHtml(s.citation) : '') + '</div>';
    });
    html += '</div>';
    if (link) html += '<a class="src-link" href="' + escapeHtml(link) + '" target="_blank" rel="noopener">View the source &rarr;</a>';
    content.innerHTML = html;

    // mark the active marker
    if (activeId && markersById[activeId]) markersById[activeId].classList.remove('active');
    activeId = e.id;
    if (marker) marker.classList.add('active');

    bubble.style.display = scrim.style.display = 'block';
    var r = (marker || canvas).getBoundingClientRect();
    var bw = bubble.offsetWidth, bh = bubble.offsetHeight;
    var left = Math.min(Math.max(8, r.left), window.innerWidth - bw - 8);
    var top = r.bottom + 8 + bh > window.innerHeight ? Math.max(8, r.top - bh - 8) : r.bottom + 8;
    bubble.style.left = left + 'px';
    bubble.style.top = Math.max(8, top) + 'px';
    document.getElementById('bubble-close').focus();
  }
  function closeBubble() { bubble.style.display = scrim.style.display = 'none'; }
  document.getElementById('bubble-close').addEventListener('click', closeBubble);
  scrim.addEventListener('click', closeBubble);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeBubble(); });

  // --- Drag-to-pan ---------------------------------------------------------
  var down = false, sx, sl;
  scroller.addEventListener('mousedown', function (e) {
    if (e.target.closest('.marker')) return;
    down = true; sx = e.pageX; sl = scroller.scrollLeft; scroller.classList.add('dragging');
  });
  window.addEventListener('mouseup', function () { down = false; scroller.classList.remove('dragging'); });
  window.addEventListener('mousemove', function (e) { if (down) scroller.scrollLeft = sl - (e.pageX - sx); });

  // --- Zoom ----------------------------------------------------------------
  var zoomEl = document.getElementById('zoom');
  if (zoomEl) zoomEl.addEventListener('input', function (e) {
    var anchorYear = minYear + (scroller.scrollLeft + scroller.clientWidth / 2 - PAD) / pxPerYear;
    pxPerYear = parseFloat(e.target.value);
    render();
    scroller.scrollLeft = x(anchorYear) - scroller.clientWidth / 2;
  });

  // --- Legend --------------------------------------------------------------
  var seen = {};
  EVENTS.forEach(function (e) { var b = bucket(e.era); seen[b[1]] = b[2]; });
  var legendEl = document.getElementById('legend');
  if (legendEl) legendEl.innerHTML = Object.keys(seen).map(function (name) {
    return '<span><i style="background:' + seen[name] + '"></i>' + name + '</span>';
  }).join('');

  // --- Public API (used by the map bridge) ---------------------------------
  function focusEvent(id) {
    var e = eventsById[id], m = markersById[id];
    if (!e || !m) return;
    // centre the marker in the band, then open its bubble (no select callback -> no loop)
    var mx = parseFloat(m.style.left) || 0;
    scroller.scrollLeft = mx - scroller.clientWidth / 2 + m.offsetWidth / 2;
    openBubble(e, m);
  }
  window.SugarTimeline = {
    focus: focusEvent,
    events: EVENTS,
    get: function (id) { return eventsById[id]; },
    eraColor: function (e) { return bucket(e.era)[2]; }
  };

  if (!EVENTS.length) {
    canvas.innerHTML = '<p style="padding:30px;color:#9d2235">No data — is sugar_timeline.data.js present next to this file?</p>';
  } else {
    render();
  }
})();
