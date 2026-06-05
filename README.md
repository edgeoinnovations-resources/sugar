# Sugar Changed the World — Interactive Map & Timeline

An interactive teaching tool that pairs a **timeline** of primary sources from
Marc Aronson & Marina Budhos, *Sugar Changed the World* (Clarion Books, 2010)
with a **world map**. Click any event and the map flies to where it happened and
lights up the region; each event opens the **actual primary source** (the
historical voice itself) with image, citation, and rights.

### ▶ Live site
**https://edgeoinnovations-resources.github.io/sugar/**

## What's here

| File | Role |
|------|------|
| `index.html` | The app — split screen: map on top, timeline below |
| `sugar_timeline.html` | Timeline only (works fully offline) |
| `sugar_timeline.json` | Master dataset: every event with its dated primary source, image, citation, rights, and map location |
| `timeline.js`, `timeline.css` | Shared timeline rendering |
| `mapbridge.js` | Wires timeline ↔ map (fly-to + region glow) |
| `regions.data.js`, `regions.geojson` | Region-glow polygons |
| `images/` | Primary-source images (with citations in the dataset) |
| `build_index.py` | Regenerates `index.html` (Folium map) |
| `flatten.js` | Rich JSON → SIMILE-timeline format |
| `extract_images.py`, `add_transcripts.py` | Re-runnable extraction records |

## Run locally

```bash
python3 -m http.server 8000
# then open http://localhost:8000/index.html
```

(The map needs an internet connection for its basemap tiles.)

## Sources & rights

Each event carries its own citation and a rights note in `sugar_timeline.json`.
Primary-source texts are mostly public-domain originals; images come from the
book's companion deck and are credited to their holding institutions
(Library of Congress, British Library, V&A, National Maritime Museum, Bishop
Museum, and others). The full book and source deck themselves are **not**
included in this repository. Please verify image reuse rights before
redistribution beyond classroom use.

🤖 Built with [Claude Code](https://claude.com/claude-code)
