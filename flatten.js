#!/usr/bin/env node
/*
 * flatten.js — Sugar Changed the World timeline flattener
 * ------------------------------------------------------
 * Collapses the RICH superset schema (sugar_timeline.json) down to the
 * SIMILE Timeline native format consumed by Timeline.loadJSON().
 *
 *   node flatten.js [input.json] [output.json]
 *   defaults: sugar_timeline.json -> sugar_timeline.simile.json
 *
 * WHY THIS IS SAFE FOR BCE / ANCIENT DATES
 * ----------------------------------------
 * SIMILE's default `iso8601` date parser can't represent BCE or sub-1000
 * years. Its `Gregorian` parser CAN: it accepts a bare year ("77", "1731")
 * and a "BC" suffix ("325 BC", "1000 BC"), building the date via
 * setUTCFullYear. So we emit `dateTimeFormat: "Gregorian"` and format every
 * date as one of those forms. The host HTML page MUST set the same format:
 *
 *     Timeline.loadJSON("sugar_timeline.simile.json", function (json, url) {
 *         eventSource.loadJSON(json, url);   // json.dateTimeFormat === "Gregorian"
 *     });
 *
 * Note: SIMILE stores "X BC" as astronomical year (1 - X), a <=1-year offset
 * that is invisible on a multi-millennium scale. The human-readable
 * display_date is carried into the bubble text regardless.
 *
 * The rich fields that the native bubble can't render (sources[], citation,
 * rights, created, date_certainty) are intentionally dropped here but PRESERVED
 * in sugar_timeline.json for a richer Tier-2/3 pop-up later.
 */

'use strict';
const fs = require('fs');
const path = require('path');

const inPath = path.resolve(process.argv[2] || 'sugar_timeline.json');
const outPath = path.resolve(process.argv[3] || 'sugar_timeline.simile.json');

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

function escapeHtml(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

/*
 * Format a SIMILE-Gregorian date string from a signed year, optionally
 * promoting to month/day precision when the rich `start`/`end` ISO string
 * carries it (only used for CE dates — the BCE entries are all single years).
 */
function toGregorian(year, isoString) {
  if (year == null) return undefined;
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(isoString || '');
  if (m && year >= 1) {
    return `${MONTHS[parseInt(m[2], 10) - 1]} ${parseInt(m[3], 10)} ${m[1]}`;
  }
  return year < 1 ? `${-year} BC` : String(year);
}

/* Build the bubble body (HTML allowed): framing line, then the ACTUAL primary
 * source as the centerpiece, its attribution, then provenance. */
function buildDescription(ev) {
  const parts = [];
  if (ev.what_it_is) parts.push(`<p>${escapeHtml(ev.what_it_is)}</p>`);
  if (ev.primary_quote) {
    parts.push(`<blockquote class="source">${escapeHtml(ev.primary_quote).replace(/\n/g, '<br>')}</blockquote>`);
    if (ev.primary_quote_attr) parts.push(`<p class="attr">&mdash; ${escapeHtml(ev.primary_quote_attr)}</p>`);
  }
  const primary = (ev.sources && ev.sources[0]) || {};
  const cite = primary.citation || ev.source_origin || '';
  const meta = [];
  if (ev.display_date) meta.push(escapeHtml(ev.display_date));
  if (ev.book_pages) meta.push('Book ' + escapeHtml(ev.book_pages));
  if (cite) meta.push('Source: ' + escapeHtml(cite));
  if (meta.length) parts.push(`<p class="src-meta">${meta.join(' &middot; ')}</p>`);
  return parts.join('');
}

/* First DIRECT image-file URL across sources[] (full/thumb/image_url only).
 * A bare `url` on an image source is treated as a landing page, NOT an <img src>. */
function firstImage(ev) {
  if (!Array.isArray(ev.sources)) return undefined;
  for (const s of ev.sources) {
    const url = s.full || s.thumb || s.image_url;
    if (url) return url;
  }
  return undefined;
}

/* First clickable source/landing URL across sources[]. */
function firstUrl(ev) {
  if (!Array.isArray(ev.sources)) return undefined;
  for (const s of ev.sources) if (s.url) return s.url;
  return undefined;
}

function flattenEvent(ev) {
  const start = toGregorian(ev.year_start, ev.start);
  const end = toGregorian(ev.year_end, ev.end);
  const out = {
    start,
    title: ev.title,
    description: buildDescription(ev),
    durationEvent: ev.year_end != null,
  };
  if (end) out.end = end;
  const img = firstImage(ev);
  if (img) out.image = img;
  const link = ev.source_url || firstUrl(ev);
  if (link) out.link = link;
  return out;
}

function main() {
  const rich = JSON.parse(fs.readFileSync(inPath, 'utf8'));
  const events = (rich.events || [])
    .map(flattenEvent)
    .filter((e) => e.start)               // an event with no parseable start can't be placed
    .sort((a, b) => 0);                   // SIMILE sorts internally; keep source order

  const wrapper = {
    dateTimeFormat: 'Gregorian',          // REQUIRED for the BCE/year parsing above
    wikiURL: '',
    wikiSection: '',
    events,
  };

  fs.writeFileSync(outPath, JSON.stringify(wrapper, null, 2) + '\n');

  const dropped = (rich.events || []).length - events.length;
  console.log(`Flattened ${events.length} event(s) -> ${path.basename(outPath)}`);
  if (dropped > 0) console.log(`  (${dropped} dropped for missing start date)`);
  const durations = events.filter((e) => e.durationEvent).length;
  console.log(`  ${durations} duration band(s), ${events.length - durations} point event(s)`);
  console.log(`  dateTimeFormat: "Gregorian"  <-- set the same on your Timeline band`);
}

main();
