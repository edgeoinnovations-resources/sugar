/* Map <-> timeline bridge. Runs after the Folium map script and timeline.js.
 * - draws an event marker per event and the region-glow polygons on the Folium map
 * - window.SugarMap.focus(id)/reset() flies to + highlights a region
 * - clicking a map marker selects the event in BOTH panes; clicking a timeline
 *   marker (via SUGAR_ON_SELECT) flies the map. No feedback loop between them. */
(function () {
  function boot() {
    var L = window.L;
    // Prefer the captured map; never window[name] (that's the same-id <div>).
    var map = window.SUGAR_LEAFLET_MAP;
    if (!L || !map || typeof map.addLayer !== 'function') { return setTimeout(boot, 50); }

    var EVENTS = (window.SUGAR_TIMELINE && window.SUGAR_TIMELINE.events) || [];
    var REGIONS = window.SUGAR_REGIONS || { type: 'FeatureCollection', features: [] };
    var eraColor = (window.SugarTimeline && window.SugarTimeline.eraColor) || function () { return '#9d2235'; };

    var HIDDEN = { opacity: 0, fillOpacity: 0, weight: 0 };
    var GLOW = { color: '#bf360c', weight: 2.5, opacity: 1, fillColor: '#ff3d00', fillOpacity: 0.5 };

    // --- region polygons (hidden until a matching event is focused) ----------
    var regionLayers = {};
    L.geoJSON(REGIONS, {
      style: function () { return HIDDEN; },
      interactive: false,
      onEachFeature: function (f, layer) { regionLayers[f.properties.region_id] = layer; }
    }).addTo(map);

    // --- one marker per event ------------------------------------------------
    var markersById = {};
    EVENTS.forEach(function (e) {
      if (!e.geo) return;
      var col = eraColor(e);
      var mk = L.circleMarker([e.geo.lat, e.geo.lon], {
        radius: 6, color: '#fff', weight: 1.5, fillColor: col, fillOpacity: 0.95
      }).addTo(map);
      mk._baseColor = col;
      mk.bindTooltip(e.display_date + ' — ' + e.title, { direction: 'top', offset: [0, -6] });
      mk.on('click', function () { selectEvent(e.id); });
      markersById[e.id] = mk;
    });

    var activeId = null, pulse = null;

    function resetHighlight() {
      if (activeId) {
        var prevRegion = regionById(activeId);
        if (prevRegion && regionLayers[prevRegion]) regionLayers[prevRegion].setStyle(HIDDEN);
        var pm = markersById[activeId];
        if (pm) pm.setStyle({ radius: 6, fillColor: pm._baseColor, weight: 1.5 }).setStyle({ color: '#fff' });
      }
      if (pulse) { map.removeLayer(pulse); pulse = null; }
      activeId = null;
    }
    function regionById(id) {
      var e = window.SugarTimeline ? window.SugarTimeline.get(id) : null;
      return e && e.geo ? e.geo.region_id : null;
    }

    var SugarMap = {
      focus: function (id) {
        var e = window.SugarTimeline ? window.SugarTimeline.get(id) : null;
        if (!e || !e.geo) return;
        resetHighlight();
        activeId = id;
        var g = e.geo, region = regionLayers[g.region_id];

        // vibrant pulse at the point, always (draws the eye)
        pulse = L.marker([g.lat, g.lon], {
          icon: L.divIcon({ className: 'sugar-pulse', html: '<span></span>', iconSize: [22, 22] }),
          interactive: false, zIndexOffset: 1000
        }).addTo(map);

        // enlarge + recolour the event marker
        var mk = markersById[id];
        if (mk) { mk.setStyle({ radius: 10, fillColor: '#ff3d00', weight: 3, color: '#bf360c' }); mk.bringToFront(); }

        if (region) {                                   // region glow + fly to its bounds
          region.setStyle(GLOW).bringToFront();
          if (mk) mk.bringToFront();
          map.flyToBounds(region.getBounds(), { maxZoom: g.zoom, padding: [40, 40], duration: 1.1 });
        } else {                                         // no polygon (e.g. Barbados): fly to the point
          map.flyTo([g.lat, g.lon], g.zoom, { duration: 1.1 });
        }
      },
      reset: function () { resetHighlight(); map.flyTo([20, 5], 2, { duration: 0.8 }); }
    };
    window.SugarMap = SugarMap;

    // selecting from the MAP drives both panes
    function selectEvent(id) {
      SugarMap.focus(id);
      if (window.SugarTimeline) window.SugarTimeline.focus(id);   // opens bubble + scrolls band
    }
    // selecting from the TIMELINE (user click) just flies the map (bubble already opened)
    window.SUGAR_ON_SELECT = function (id) { SugarMap.focus(id); };

    // keep Leaflet sized to its pane
    function fix() { map.invalidateSize(); }
    window.addEventListener('resize', fix);
    setTimeout(fix, 200);
    window.SUGAR_MAP_FIX = fix;   // index.html calls this after divider drags
  }
  boot();
})();
