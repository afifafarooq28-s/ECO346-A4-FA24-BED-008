# ECO346-A4-FA24-BED-008


Language: Python. Code: `code/a4_remittances.py`

Focus district: N = 8, k = ((8 − 1) mod 126) + 1 = 8, so the 8th district in the code list: **D. I. Khan (code 108)**.
Projection on all maps: Albers equal-area conic (lat1 24, lat2 36, lat0 30, lon0 70, WGS84).

## Q1. District shares and the join
- Map units: 133. Map units that receive a value: **126** (7 units have no data: 5 Balochistan districts, AJK, Gilgit-Baltistan).
- Districts with fewer than 50 households: **7**
- Districts with a share of exactly zero: **43**

## Q2. When quantiles break down
**2.1 Five-class quantile breaks (upper bounds, % of households):** 0, 0.77, 3.62, 9.57, 37.68.
Districts per class: 43, 8, 25, 25, 25. 43 of 126 districts (34%) have a share of exactly zero, which is more than one fifth of the data. The first break therefore lands on zero, one class is just a pile of ties, and the next class is squeezed into only 8 districts. The classes are not "equal count" any more, and the legend suggests a difference between classes 1 and 2 that is mostly an accident of where the ties fall.

**2.2 Maps:** `figures/q2_district_maps.svg` (left: my own classification, right: Fisher–Jenks). Gray = not surveyed, red x = fewer than 50 households.
- Own classification (zero as its own class, then quartiles of the positive shares), upper bounds in %: 0, 1.98, 5.26, 11.80, 37.68. Districts per class: 43, 21, 21, 20, 21.
- Fisher–Jenks (5 classes), upper bounds in %: 2.75, 8.39, 15.84, 25.89, 37.68. Districts per class: 71, 28, 16, 6, 5.

**2.3 Defence of my classification (≤ 80 words):**
Zero is a different kind of value from a small positive share, and a third of districts sit there, so it deserves its own colour. The remaining districts are split into four groups of about equal size, so every colour appears on the map and the ranking among recipient districts stays visible. Fisher–Jenks puts 71 districts in one pale class, which hides the gap between zero and 2.7%, while a few extreme districts in the north drive its breaks.

## Q3. Province against district
**3.1 Weighted provincial shares:** Khyber Pakhtunkhwa **12.7%**, Punjab (incl. Islamabad) **5.6%**, Sindh **0.3%**, Balochistan **0.4%**.

**3.2 Figure:** `figures/q3_province_vs_district.svg` (common colour scale 0–37.7%).

**3.3 What the province map hides (≤ 80 words):**
It shows Khyber Pakhtunkhwa as one even colour, yet district shares there run from 1.8% to 37.7% (Hangu). Punjab's 5.6% hides Gujrat at 29.1%, next to 19 districts below 5%. In Sindh and Balochistan the averages hide that almost every district is at or near zero, so the real variation is not visible at all. Provincial averages are dominated by the largest districts and give the same colour to very different places.

## Q4. Focus district: D. I. Khan
**4.1** Share: **1.93%**; households in the file: **145**; Fisher–Jenks class: **1** (lowest).

**4.2 (≤ 80 words):**
No. A zero only says that none of the sampled households reported money from abroad. In a small sample, some recipients can easily be missed, so the true share can be above zero. D. I. Khan is not a zero district: 3 of its 145 sampled households receive remittances. But three households is a thin base, so the true share could well be a bit lower or higher than 1.9%, and it should not be read as precise.

## Q5. Critique and redesign
**Three weaknesses of my Fisher–Jenks map (Chapter 7 checklist):**
1. *Classification:* 71 of 126 districts fall in the first class (0–2.7%), including the 43 zeros. The map cannot separate "none in the sample" from "a few", and the breaks are pulled by a handful of extreme districts.
2. *Sample sizes:* every district gets the same solid colour, whether it rests on 37 or 280 households. Only 7 districts are flagged with a small x, and 3 recipients in D. I. Khan are treated as exact.
3. *Visual weight:* large, thinly populated districts in Balochistan dominate the map while small high-share districts in the north are hard to see and cannot be identified by name.

**Redesign:** `figures/q5_redesign_intervals.svg`, a ranked dot plot of all 126 districts with approximate 95% intervals.

**What it shows and gives up (≤ 150 words):**
The redesign shows how much each estimate can be trusted. Districts at zero are not truly zero: their intervals reach up to about 4% on average (up to 12.9% at most). Many middle-ranking districts overlap, so their order is largely noise, and small-sample districts have wider intervals. All districts have equal visual weight, and the focus district is labelled. The classes disappear; the ranking and the size of the top districts remain visible. What it gives up is geography: the reader can no longer see where the high-share districts are or notice regional clustering in the north. The intervals are also rough, since they ignore survey weights and clustering, so they are likely too narrow.
