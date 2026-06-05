#!/usr/bin/env python3
"""Extract primary-source images from 'Sugar Primary Sources Deck.pdf' and wire
them into sugar_timeline.json so they render inline in the correct pop-ups.

Mapping is by book page + subject. Each deck page (2-50) holds exactly one
embedded image plus an MLA citation. We render each mapped image to images/<id>.png
(via Pixmap so CMYK/masks are handled) and attach it as the event's image source."""
import fitz, json, os

DECK = "Sugar Primary Sources Deck.pdf"
os.makedirs("images", exist_ok=True)

# event_id -> deck PAGE (1-based), caption, MLA citation, rights, color_url(or None), book_page
M = {
"virgil-georgics":            (3,  "Two Boys Eating Sugar Cane (1901)", "Two Boys Eating Sugar Cane. 1901. Library of Congress.", "Library of Congress — public domain", None, "p. 7"),
"atharva-veda":               (4,  "Preparing an Image of Durga for a Festival", "Rahman, Ram. Preparing an Image of Durga for a Festival. Photograph, India.", "Courtesy of Ram Rahman", "http://www.hindutempleofmichiana.org/Durga2.jpg", "p. 12"),
"nearchus":                   (2,  "Saccharum officinarum (sugar cane), botanical plate", "Bentley, Robert, and Henry Trimen. “Saccharum officinarum.” Medicinal Plants, 1880.", "History & Special Collections, UCLA — public domain", None, "p. x"),
"strabo-geography":           (5,  "Elephants Plowing a Sugar-Cane Field in India (1854)", "Elephants Plowing a Sugar-Cane Field in India. 1854. Library of Congress.", "Library of Congress — public domain", None, "p. 13"),
"joinville-louis-ix":         (11, "Collecting Aloe Wood (c. 1490), Platearius, Book of Simple Medicines", "Testard, Robinet. Collecting Aloe Wood. c. 1490. National Library of Russia, MS Fr. F. v. VI, fol. 143.", "National Library of Russia, St. Petersburg", None, "p. 25"),
"tabernaemontanus":           (10, "Wild Boar’s Head Prepared from a 1420 Recipe", "Wild Boar’s Head Prepared from a 1420 Recipe. Modern photograph of a medieval Italian recipe.", "Courtesy of Claude Huyghens", None, "p. 22"),
"wickham-tea-letter":         (32, "Richard Collins, A Family of Three at Tea (1727)", "Collins, Richard. A Family of Three at Tea. 1727. Victoria and Albert Museum, London.", "© Victoria and Albert Museum, London", "https://collections.vam.ac.uk/item/O56103", "p. 66"),
"thistlewood-diary":          (30, "Slave Chained by the Neck, Master Holding a Whip (late 1700s)", "Campe, Friedrich. Slave Chained by the Neck, with Master Holding a Whip. Lithograph, late 1700s. Der Neger in Westindien.", "Prints & Photographs, Howard University Library", None, "p. 60"),
"equiano-narrative":          (38, "Instruments Used to Punish and Torture Slaves — from Equiano’s Narrative", "Instruments Used to Punish and Torture Slaves. Illustration from Olaudah Equiano, The Interesting Narrative. British Library, 522.f.23, vol. I.", "© British Library", None, "p. 78"),
"abolition-sugar-boycott":    (39, "Anti-Slavery Pamphlet: “Use Sugar Only from India”", "Peckham Ladies’ African and Anti-Slavery Association. Anti-Slavery Pamphlet. British Library, 8155.l.21.", "© British Library", None, "p. 79"),
"declaration-rights-of-man":  (41, "Abolition & French Revolution imagery (Declaration era)", "Abolition and French Revolution Imagery. Victoria and Albert Museum, London.", "© Victoria and Albert Museum, London", None, "p. 81"),
"haitian-revolution":         (43, "Toussaint Louverture Accepts the Constitution (7 July 1801)", "Toussaint Louverture Accepts the Constitution Giving Him Control of Hispaniola, 7 July 1801. Library of Congress.", "Library of Congress", None, "p. 85"),
"drums-of-defiance":          (44, "Trelawny Town, Jamaica — a Maroon Village", "Trelawny Town, Jamaica. National Maritime Museum, Greenwich, Repro ID E9983.", "© National Maritime Museum, Greenwich", None, "p. 86"),
"bomba":                      (25, "Farmers Playing Music at a Holiday Party, Guánica, Puerto Rico", "Delano, Jack. Farmers Playing Music at a Holiday Party, Guanica, Puerto Rico. Library of Congress.", "Library of Congress", None, "p. 54"),
"rumba":                      (26, "Stick Fighting, Dominica (1779)", "Stick Fighting. Painted on the island of Dominica, 1779.", "Public domain", None, "p. 55"),
"wpa-ex-slave-narratives":    (47, "Sugar Harvest in Louisiana (1875 engraving)", "Sugar Harvest in Louisiana. 1875. Library of Congress.", "Library of Congress — public domain", None, "p. 93"),
"indian-indenture-testimony": (50, "Indentured Indian Workers in British Guiana (series)", "Eight Images of Indentured Indian Workers in British Guiana. National Maritime Museum, Greenwich.", "© National Maritime Museum, Greenwich", None, "p. 105"),
"holehole-bushi":             (49, "Asian Sugar Workers in Hawaii", "Asian Sugar Workers in Hawaii. Bishop Museum, Honolulu.", "© Bishop Museum, Honolulu", None, "p. 97"),
}

doc = fitz.open(DECK)

def extract(page_1based, out_png):
    page = doc[page_1based - 1]
    imgs = page.get_images(full=True)
    if not imgs:
        raise RuntimeError(f"no image on deck page {page_1based}")
    # largest image on the page (by pixel area)
    best = max(imgs, key=lambda im: (im[2] or 0) * (im[3] or 0)) if len(imgs) > 1 else imgs[0]
    xref = best[0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n >= 5 or (pix.colorspace and pix.colorspace.name not in ("DeviceRGB", "DeviceGray")):
        pix = fitz.Pixmap(fitz.csRGB, pix)   # normalize CMYK / odd colorspaces
    pix.save(out_png)
    return pix.width, pix.height

data = json.load(open("sugar_timeline.json", encoding="utf-8"))
ids = {e["id"] for e in data["events"]}
assert not (set(M) - ids), f"unknown ids: {set(M)-ids}"

# 1) extract every mapped image
dims = {}
for eid, (pg, *_rest) in M.items():
    path = f"images/{eid}.png"
    dims[eid] = extract(pg, path)

# 2) rewrite image sources: drop old type:image entries, attach the deck image
for e in data["events"]:
    e["sources"] = [s for s in e.get("sources", []) if s.get("type") != "image"]
    if e["id"] in M:
        pg, caption, citation, rights, color_url, book_p = M[e["id"]]
        e["sources"].append({
            "type": "image",
            "caption": caption,
            "citation": citation,
            "rights": rights,
            "url": color_url,                       # online colour version, if any
            "full": f"images/{e['id']}.png",        # local file -> renders inline
            "thumb": None,
            "book_page": book_p,
            "from": "Sugar Primary Sources Deck",
        })

json.dump(data, open("sugar_timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

imaged = sum(1 for e in data["events"] if any(s.get("type") == "image" for s in e["sources"]))
print(f"Extracted {len(M)} images -> images/ ; {imaged}/{len(data['events'])} events now have an inline image")
for eid in M:
    w, h = dims[eid]
    print(f"  {eid:30} {w}x{h}")
print("\nEvents WITHOUT an image (no fitting deck source):")
print("  " + ", ".join(e["id"] for e in data["events"] if not any(s.get("type") == "image" for s in e["sources"])))
