#!/usr/bin/env python3
"""Adds the actual primary-source text (primary_quote + attribution) to every
event in sugar_timeline.json. Verbatim book quotes where the book quotes the
source; verified public-domain originals where it only references the source."""
import json

# id -> (primary_quote, attribution, key_quote_override_or_None)
Q = {
"atharva-veda": (
"[The Atharva Veda] tells of growing a circle of sugar cane as a kind of sweet "
"protection for a lover… To worship and request help from Durga, the most "
"important goddess, you lie down and face a three-cornered fire pot. Then, as you "
"speak the sacred words, you place your offerings in the fire.",
"Atharva Veda / Asuri-Kalpa ritual, as rendered in the book, p. 12 (after Magoun, 1889)",
"Sugar cane is called ikshu — “something that people want, or desire, because of its sweetness.”"),

"nearchus": (
"He too found the “reeds” that “produce honey, although there are no bees.”",
"Nearchus (c. 325 BCE), as reported by Strabo — rendered in the book, p. 10",
"reeds that “produce honey, although there are no bees”"),

"virgil-georgics": (
"Some say that unto bees a share is given\nOf the Divine Intelligence…",
"Virgil, Georgics, Book IV (29 BCE) — as quoted in the book, p. 7",
None),

"strabo-geography": (
"He states also concerning the reeds, that they produce honey, although there are "
"no bees; and in fact that there is a fruit-bearing tree from the fruit of which "
"honey is compounded, but that those who eat the fruit raw become intoxicated.",
"Strabo, Geography 15.1.20 (trans. Hamilton & Falconer); Fordham Ancient History Sourcebook",
None),

"pliny-natural-history": (
"Arabia, too, produces sugar; but that of India is the most esteemed. This "
"substance is a kind of honey, which collects in reeds, white, like gum, and "
"brittle to the teeth… It is used only as a medicine.",
"Pliny the Elder, Natural History 12.17 (trans. Bostock & Riley, public domain)",
None),

"marco-polo": (
"[Marco Polo] noted that while the Chinese had known how to grow cane and produce "
"brown sugar for over a thousand years, it was “certain Egyptians at the Khan’s "
"court” who explained how to make the dazzling white sugar.",
"Marco Polo, The Travels (trans. Latham, p. 233) — quoted in the book, p. 18",
"“certain Egyptians at the Khan’s court”"),

"joinville-louis-ix": (
"[The spices come from the Garden of Eden, where] people “cast their nets "
"outspread into the river, at night; and when morning comes, they find in their "
"nets such goods as … ginger, rhubarb, wood of aloes, and cinnamon.”",
"Jean de Joinville (c. 1309) — quoted in the book, p. 23",
None),

"tabernaemontanus": (
"Nice white sugar … when taken moderately cleans the blood, strengthens body and "
"mind, especially chest, lungs and throat. [But it] makes the teeth blunt and makes them decay.",
"A physician writing in the 1500s (Tabernaemontanus) — quoted in the book, p. 23",
None),

"wickham-tea-letter": (
"In 1615, Mr. Wickham, an Englishman, wrote to Mr. Eaton … asking if he would be "
"so kind as to buy him “a pot of the best sort of chaw.”",
"Richard Wickham’s letter, 1615 (first European mention of tea) — quoted in the book, pp. 64–65",
"“a pot of the best sort of chaw”"),

"diligent-diary": (
"With the help of God, we are undertaking to go from Vannes, whence we were "
"outfitted, to the coast of Guinea in the ship Diligent… and from thence to "
"Martinique to sell our blacks and make our return to Vannes.",
"Robert Durand, journal of the slave ship Diligent, 1731 (opening entry; in Harms, The Diligent)",
None),

"thistlewood-diary": (
"[He] gagged him; locked his hands together; rubbed him with molasses & exposed "
"him naked to the flies all day, and to the mosquitoes all night.",
"Thomas Thistlewood’s diary — quoted in the book, p. 59",
"He called it “pickling,” and did it often."),

"landon-carter-diary": (
"Last night after going to bed, Moses, my son’s man, Joe, Billy, Postillion John, "
"Mulatto Peter, Tom, Panticove, Manuel and Lancaster Sam, ran away, to be sure, to Ld. Dunmore.",
"Landon Carter’s diary, 26 June 1776 (The Diary of Colonel Landon Carter of Sabine Hall)",
None),

"equiano-narrative": (
"We were conducted immediately to the merchant’s yard, where we were all pent up "
"together, like so many sheep in a fold… On a signal given (as the beat of a drum), "
"the buyers rush at once into the yard where the slaves are confined, and make "
"choice of that parcel that they like best.",
"Olaudah Equiano, The Interesting Narrative (1789) — quoted in the book, p. 36",
"Montserrat “requires 20,000 new Negroes annually, to fill up the vacant places of the dead.”"),

"jamaica-insurrection-scare": (
"At our tables (where … every Person has his own waiting man behind him) we have I "
"am afraid been too careless of Expressions, especially when the topic of American "
"rebellion has been … brandished with strains of Virtuous Heroism.",
"Rev. John Lindsay, Jamaica, 1776 — quoted in the book, p. 86",
None),

"declaration-rights-of-man": (
"Men are born and remain free and equal in rights.\n[… and yet] property is an "
"inviolable and sacred right.",
"Declaration of the Rights of Man and of the Citizen, August 1789 — quoted in the book, p. 81",
"“Men are born and remain free and equal in rights.”"),

"abolition-sugar-boycott": (
"A thought came into my mind, that if the contents of the Essay were true, it was "
"time some person should see these calamities to their end… In the day-time I was "
"uneasy. In the night I had little rest. I sometimes never closed my eye-lids for grief.",
"Thomas Clarkson — quoted in the book, pp. 77–78",
"Boycott sugar loaves were labelled “Produced by the labour of FREEMEN.”"),

"haitian-revolution": (
"[The commanders swore to rise up] “and listen to the voice of liberty which "
"speaks in the hearts of all of us.”\n\nToussaint Louverture: “We are fighting "
"that liberty — that most precious of all earthly possessions — may not perish.”",
"Alligator Woods oath (14 Aug 1791) & Toussaint Louverture — quoted in the book, pp. 83, 87",
"“a rain of fire composed of burning bits of cane-straw which whirled like thick snow.”"),

"bomba": (
"♪ Aural source — no lyric. Bomba is a wordless conversation in rhythm: a woman "
"dances and the drummers “speak” back in their beats, following her movements. "
"Hear recordings at sugarchangedtheworld.com.",
"Afro–Puerto Rican drum-and-dance tradition of the sugar workers — book, p. 54",
None),

"drums-of-defiance": (
"♪ Aural source — no lyric. Drumming recorded in surviving Jamaican Maroon "
"communities, descendants of those who escaped sugar slavery. Overseers feared such "
"drums carried messages of rebellion. Listen via Smithsonian Folkways.",
"Jamaican Maroon drumming — “Drums of Defiance,” Smithsonian Folkways — book, p. 86",
None),

"rumba": (
"The boss does not want me to play the drum.",
"Afro-Cuban rumba lyric — quoted in the book, p. 54",
None),

"wpa-ex-slave-narratives": (
"Ellen Betts: “Hour in, hour out, them sugar cane fields sure stretch from one end "
"of the earth to the other.”\n\nCeceil George: “I come up in hard times — slavery "
"times… Everybody worked, young an’ ole’, if you could carry two or three sugar "
"cane you worked. Sunday, Monday, it all de same… it like a heathen part o’ de country.”",
"Ellen Betts & Ceceil George, WPA ex-slave narratives (recorded 1930s) — book, p. 92",
None),

"indian-indenture-testimony": (
"“E no tell e I go chinedad you know … e no tell e no come back, e no greet mumma "
"ladder again.”\n(“He did not tell me I was going to Trinidad, you know. He didn’t "
"tell me I would never come back, or never see my mother and father again.”)",
"Bharath, indentured worker bound for Trinidad — book, p. 106",
None),

"indian-indenture-song": (
"SHIP BROTHERS\nListen my dear, listen\nCome along with me\nI will get you a good job\n"
"Will make you meth [rich], sardar [boss], sahib [master]\nCome, I am taking you to a "
"country named Sitiram\nThis country is by the side of Calcutta\nThere are mines of gold\n"
"There you will get food in utensils of gold",
"“Ship Brothers” (jahaji-bhai) indenture song — book, p. 108",
None),

"holehole-bushi": (
"Earthquakes and thunder\nDo not scare me\nBut a sound from the overseer\nLeaves me "
"quaking\n\nHawaii, Hawaii\nI came seeking the dream\nBut my tears now flow\nIn the "
"canefields\n\nMy husband cuts the cane\nI carry the stalks from the field\nTogether, "
"the two of us\nWe get by",
"Holehole bushi, Japanese cane workers in Hawaii (trans. Dr. Franklin Odo) — book, p. 98",
None),

"lord-acton-quote": (
"Power tends to corrupt, and absolute power corrupts absolutely.",
"Lord Acton, letter to Bishop Creighton, 1887 — quoted in the book, p. 61",
None),

"bechu-testimony": (
"There are lots of indentured men who work by time and have drivers at their backs "
"all day long. [Yet even then, they] do not earn [the amount specified in their contracts].",
"Bechu, letters & testimony, British Guiana, 1896–97 — book, p. 112",
None),

"barrett-sugar-song": (
"One, two, tree,\nAll de same;\nBlack, white, brown,\nAll de same;\nAll de same.\n"
"One, two, tree,\nAll de same!",
"Song sung by enslaved people in Jamaica, c. 1790s (J. Marks, The Family of the Barrett) — book, p. 84",
None),
}

data = json.load(open("sugar_timeline.json", encoding="utf-8"))
ids = {e["id"] for e in data["events"]}
missing = set(Q) - ids
if missing:
    raise SystemExit(f"Unknown ids in Q (fix these): {missing}")
covered = 0
for e in data["events"]:
    if e["id"] in Q:
        pq, attr, kq = Q[e["id"]]
        e["primary_quote"] = pq
        e["primary_quote_attr"] = attr
        if kq:
            e["key_quote"] = kq
        covered += 1
gap = ids - set(Q)
json.dump(data, open("sugar_timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"Added primary_quote to {covered}/{len(data['events'])} events")
if gap:
    print("NO primary_quote for:", gap)
