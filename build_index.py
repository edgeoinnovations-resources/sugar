#!/usr/bin/env python3
"""Builds index.html: a split-screen page with a Folium (Leaflet) world map on
top and the Sugar timeline on the bottom, wired so clicking an event flies the
map to its region and lights it up. Also writes regions.data.js.

Run with a Python that has folium installed, e.g. the kit venv:
  ".../Python OS Map Kits/Folium/venv/bin/python" build_index.py
"""
import folium, json, os

HERE = os.path.dirname(os.path.abspath(__file__)) or "."
os.chdir(HERE)

# 1) base world map (CartoDB Positron, clean + legible)
m = folium.Map(location=[20, 5], zoom_start=2, tiles="CartoDB positron",
               world_copy_jump=True, control_scale=True, min_zoom=2)
name = m.get_name()
root = m.get_root()
root.render()                      # MUST render the whole figure first to populate the subtrees
header = root.header.render()
body   = root.html.render()
script = root.script.render()

# 2) regions as a JS global (no fetch -> works when served and avoids CORS)
regions = json.load(open("regions.geojson"))
with open("regions.data.js", "w", encoding="utf-8") as f:
    f.write("window.SUGAR_REGIONS = " + json.dumps(regions, separators=(",", ":")) + ";\n")

# 3) assemble the page (token replacement, so CSS/JS braces stay literal)
TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sugar Changed the World — Map &amp; Timeline</title>
%%HEADER%%
<link rel="stylesheet" href="timeline.css">
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; }
  #app { display: flex; flex-direction: column; height: 100%; }
  #map-pane { position: relative; flex: 1 1 56%; min-height: 120px; }
  #map-pane .folium-map { height: 100%; width: 100%; }
  #divider { flex: none; height: 9px; cursor: row-resize; background: #e7ddcc;
             border-top: 1px solid #d8cdbe; border-bottom: 1px solid #d8cdbe; }
  #divider::after { content: ""; display: block; width: 38px; height: 3px; margin: 3px auto;
             background: #b9a987; border-radius: 2px; }
  #divider:hover { background: #dccdb0; }
  #timeline-pane { flex: 1 1 44%; min-height: 120px; position: relative; }
  #map-hint { position: absolute; z-index: 500; left: 10px; bottom: 10px;
             background: rgba(255,253,249,.92); border: 1px solid #d8cdbe; border-radius: 6px;
             padding: 5px 9px; font: 12px/1.4 -apple-system, sans-serif; color: #6b5f52; }
  /* vibrant pulse highlight dropped at a focused location */
  .sugar-pulse span { display: block; width: 22px; height: 22px; border-radius: 50%;
             background: rgba(255,61,0,.55); animation: sugarpulse 1.4s ease-out infinite; }
  @keyframes sugarpulse {
    0%   { transform: scale(.5); box-shadow: 0 0 0 0 rgba(255,61,0,.55); }
    70%  { transform: scale(1);  box-shadow: 0 0 0 16px rgba(255,61,0,0); }
    100% { transform: scale(.5); box-shadow: 0 0 0 0 rgba(255,61,0,0); }
  }
</style>
</head>
<body>
<div id="app">
  <div id="map-pane">
    %%BODY%%
    <div id="map-hint">Click a timeline event below to fly here · click a dot to read its source</div>
  </div>
  <div id="divider" title="Drag to resize"></div>
  <div id="timeline-pane">
    <div class="timeline-app">
      <header>
        <h1>Sugar Changed the World — Map &amp; Timeline</h1>
        <p>Scroll through time; click an event to read its primary source and light up where it happened.
           <span class="hint">Drag the band to pan; slider zooms.</span></p>
        <div class="controls">
          <label>Zoom <input id="zoom" type="range" min="1" max="28" value="3"></label>
          <div class="legend" id="legend"></div>
        </div>
      </header>
      <div id="scroller"><div id="canvas"></div></div>
    </div>
  </div>
</div>

<div id="scrim"></div>
<div id="bubble" role="dialog" aria-modal="true" aria-labelledby="bubble-title">
  <button class="close" id="bubble-close" aria-label="Close">&times;</button>
  <div id="bubble-content"></div>
</div>

<!-- Folium's script body (root.script.render() does NOT include <script> tags). -->
<script>
%%SCRIPT%%
</script>
<!-- Capture the Leaflet map via its BARE identifier (resolves to Folium's global
     `var`, not the same-id <div> that shadows window["map_..."]). -->
<script>try { window.SUGAR_LEAFLET_MAP = %%NAME%%; } catch (e) {}
window.SUGAR_MAP_NAME = "%%NAME%%";</script>
<script src="regions.data.js"></script>
<script src="sugar_timeline.data.js"></script>
<script src="timeline.js"></script>
<script src="mapbridge.js"></script>
<script>
  /* draggable divider between map and timeline */
  (function () {
    var div = document.getElementById('divider'), app = document.getElementById('app'),
        mapPane = document.getElementById('map-pane'), tlPane = document.getElementById('timeline-pane'), drag = false;
    div.addEventListener('mousedown', function (e) { drag = true; e.preventDefault(); document.body.style.userSelect = 'none'; });
    window.addEventListener('mouseup', function () { if (drag) { drag = false; document.body.style.userSelect = ''; if (window.SUGAR_MAP_FIX) window.SUGAR_MAP_FIX(); } });
    window.addEventListener('mousemove', function (e) {
      if (!drag) return;
      var rect = app.getBoundingClientRect(), pct = Math.min(Math.max((e.clientY - rect.top) / rect.height * 100, 18), 82);
      mapPane.style.flex = '0 0 ' + pct + '%'; tlPane.style.flex = '1 1 auto';
      if (window.SUGAR_MAP_FIX) window.SUGAR_MAP_FIX();
    });
  })();
</script>
</body>
</html>
"""

page = (TEMPLATE.replace("%%HEADER%%", header)
                .replace("%%BODY%%", body)
                .replace("%%SCRIPT%%", script)
                .replace("%%NAME%%", name))
with open("index.html", "w", encoding="utf-8") as f:
    f.write(page)

print("wrote index.html  (Leaflet map var = %s)" % name)
print("wrote regions.data.js  (%d region polygons)" % len(regions["features"]))
