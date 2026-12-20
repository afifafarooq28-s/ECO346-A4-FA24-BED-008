# ECO346 Assignment 4- FA24-BED-008


import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify as mc
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib import cm, colors
import os, io, requests

REG = "FA24-BED-008"
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
SRC = "PSLM 2019-20, Pakistan Bureau of Statistics"
CRS = "+proj=aea +lat_1=24 +lat_2=36 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m"
CRS_NAME = "Albers equal-area conic (lat1 24, lat2 36, lat0 30, lon0 70, WGS84)"
os.makedirs("figures", exist_ok=True)
log = []
def say(text=""):
    print(text); log.append(str(text))

# ------------------------------------------------------------------ data
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
# the map is fetched from the link and read from memory (nothing saved locally)
gdf = gpd.read_file(io.BytesIO(requests.get(BASE + "geo/pak_districts_pslm2019.gpkg").content))

# focus district
N = int(REG[-3:])
k = ((N - 1) % 126) + 1
focus_code = int(codes.dist_code.iloc[k - 1])
focus_name = codes.pslm_name.iloc[k - 1]
say(f"Registration {REG}: N={N}, k={k}, focus district = {focus_name} (code {focus_code})")

# ------------------------------------------------------------------ Q1
# receives remittances if hh_inc_remit_for > 0; missing values dropped from shares
ok = hh[hh.hh_inc_remit_for.notna()].copy()
ok["recv"] = (ok.hh_inc_remit_for > 0).astype(float)
ok["w_recv"] = ok.recv * ok.hhweight

g = ok.groupby("dist_code")
dist = pd.DataFrame({"share": g.w_recv.sum() / g.hhweight.sum(),
                     "n_recv": g.recv.sum()}).reset_index()
dist["n_hh"] = dist.dist_code.map(hh.groupby("dist_code").size())  # all households in file
dist["n_ok"] = dist.dist_code.map(g.size())                        # non-missing households
dist["share"] = dist.share * 100                                   # in percent
dist["small"] = dist.n_hh < 50

m = gdf.merge(dist, on="dist_code", how="left")
m = m.to_crs(CRS)
m["dist_code"] = m.dist_code.astype("Int64")

say("\n--- Q1 ---")
say(f"Districts in PSLM code list: {len(codes)}; districts with a share: {len(dist)}")
say(f"Map units: {len(m)}; map units that receive a value: {m.share.notna().sum()}")
say(f"Districts with fewer than 50 households: {int(dist.small.sum())}")
say(f"Districts with a share of exactly zero: {int((dist.share == 0).sum())}")

shares = dist.share.values
surveyed = m.share.notna()

# ------------------------------------------------------------------ Q2
say("\n--- Q2 ---")
q5 = mc.Quantiles(shares, k=5)
say("Five-class quantile breaks (upper bounds, %): " + str(np.round(q5.bins, 3)))
say("Districts per quantile class: " + str(q5.counts))
say(f"Share of districts at exactly zero: {(shares == 0).mean():.1%} (more than one class worth, 20%)")

# own classification: zero is its own class, then quartiles of the positive shares
pos = shares[shares > 0]
own_bins = [0] + list(np.quantile(pos, [0.25, 0.5, 0.75, 1.0]))
own = mc.UserDefined(shares, bins=own_bins)
jenks = mc.FisherJenks(shares, k=5)
say("Own classification (zero + quartiles of positive shares), upper bounds %: " + str(np.round(own.bins, 3)))
say("Districts per own class: " + str(own.counts))
say("Fisher-Jenks breaks (upper bounds, %): " + str(np.round(jenks.bins, 3)))
say("Districts per Jenks class: " + str(jenks.counts))

dist["own_class"] = own.yb
dist["jenks_class"] = jenks.yb   # 0..4 internally (class 1 = 0)
m = m.merge(dist[["dist_code", "own_class", "jenks_class"]].assign(dist_code=lambda d: d.dist_code.astype("Int64")),
            on="dist_code", how="left")

palette = cm.YlGnBu(np.linspace(0.15, 0.95, 5))
GRAY = "#bdbdbd"

def class_labels(bins, zero_class=False):
    labels, lo = [], 0.0
    for i, hi in enumerate(bins):
        if zero_class and i == 0:
            labels.append("0 (no recipient in sample)")
        else:
            labels.append((">0" if zero_class and i == 1 else f"{lo:.1f}") + f" to {hi:.1f}%")
        lo = hi
    return labels

def class_map(ax, col, bins, title, zero_class=False):
    m.loc[surveyed].plot(ax=ax, color=palette[m.loc[surveyed, col].astype(int)],
                         edgecolor="white", linewidth=0.2)
    m.loc[~surveyed].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.2)
    for _, r in m.loc[~surveyed].iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), fontsize=4.5, ha="center", style="italic")
    small = m.loc[m.small == True]
    ax.scatter(small.geometry.representative_point().x, small.geometry.representative_point().y,
               s=14, marker="x", color="red", linewidths=0.8)
    handles = [Patch(color=palette[i], label=l) for i, l in enumerate(class_labels(bins, zero_class))]
    handles += [Patch(color=GRAY, label="not surveyed (no data)"),
                Line2D([], [], marker="x", color="red", linestyle="", label="fewer than 50 households")]
    ax.legend(handles=handles, title="% of households receiving\nforeign remittances", fontsize=6,
              title_fontsize=6.5, loc="upper left", frameon=False)
    ax.set_title(title, fontsize=8)
    ax.text(0.99, 0.01, "Projection: " + CRS_NAME, transform=ax.transAxes, fontsize=4.5, ha="right")
    ax.axis("off")

fig, axes = plt.subplots(1, 2, figsize=(13, 7))
class_map(axes[0], "own_class", own.bins,
          f"Own classification: zero as its own class\nHouseholds receiving foreign remittances, 2019-20. Source: {SRC}",
          zero_class=True)
class_map(axes[1], "jenks_class", jenks.bins,
          f"Fisher-Jenks, 5 classes\nHouseholds receiving foreign remittances, 2019-20. Source: {SRC}")
plt.tight_layout()
plt.savefig("figures/q2_district_maps.svg")
plt.show()

# ------------------------------------------------------------------ Q3
say("\n--- Q3 ---")

province_by_dist = (
    gdf.drop_duplicates("dist_code")
    .set_index("dist_code")["pslm_prov"]
)

ok["pslm_prov"] = ok["dist_code"].map(province_by_dist)

prov = pd.DataFrame({
    "share": (
        ok.groupby("pslm_prov")["w_recv"].sum()
        / ok.groupby("pslm_prov")["hhweight"].sum()
    ) * 100
})

prov_names = {
    1: "Khyber Pakhtunkhwa",
    2: "Punjab (incl. Islamabad)",
    3: "Sindh",
    4: "Balochistan"
}

for pc, r in prov.iterrows():
    say(f"{prov_names[pc]}: {r.share:.1f}%")


# province polygons: dissolve the surveyed districts by pslm_prov
pmap = m.loc[surveyed].dissolve(by="pslm_prov").reset_index()
pmap["share"] = pmap.pslm_prov.astype(int).map(prov.share)

vmax = shares.max()
norm = colors.Normalize(vmin=0, vmax=vmax)
cmap = cm.YlGnBu

fig, axes = plt.subplots(1, 2, figsize=(13, 7))
for ax, data, ttl in [(axes[0], pmap, "Provinces"), (axes[1], m.loc[surveyed], "Districts")]:
    data.plot(ax=ax, column="share", cmap=cmap, norm=norm, edgecolor="white", linewidth=0.3)
    m.loc[~surveyed].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.2)
    for _, r in m.loc[~surveyed].iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), fontsize=4.5, ha="center", style="italic")
    ax.set_title(f"{ttl}: households receiving foreign remittances, 2019-20\nSource: {SRC}", fontsize=8)
    ax.text(0.99, 0.01, "Projection: " + CRS_NAME, transform=ax.transAxes, fontsize=4.5, ha="right")
    ax.axis("off")
for _, r in pmap.iterrows():
    p = r.geometry.representative_point()
    axes[0].annotate(f"{prov_names[int(r.pslm_prov)]}\n{r.share:.1f}%", (p.x, p.y),
                     fontsize=7, ha="center", color="black")
sm = cm.ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=axes, shrink=0.6, location="bottom", pad=0.03)
cb.set_label("% of households receiving foreign remittances (same scale on both maps; gray = not surveyed)")
plt.savefig("figures/q3_province_vs_district.svg")
plt.show()

# district shares inside each province, to find misrepresented districts
dd = dist.copy()
dd["prov"] = (dd.dist_code // 100).map(prov_names)
named = gdf.dropna(subset=["dist_code"])
dd["name"] = dd.dist_code.map(dict(zip(named.dist_code.astype(int), named.district)))
say("Highest district shares per province (%):")
for pn, d in dd.groupby("prov"):
    top = d.sort_values("share", ascending=False).head(3)
    say(f"  {pn}: " + ", ".join(f"{r['name']} {r.share:.1f}% (n={r.n_hh})" for _, r in top.iterrows()))

# ------------------------------------------------------------------ Q4
say("\n--- Q4 (focus district) ---")
f = dist[dist.dist_code == focus_code].iloc[0]
f_class = int(jenks.yb[dist.index[dist.dist_code == focus_code][0]]) + 1
say(f"Focus district: {focus_name} (code {focus_code})")
say(f"Share: {f.share:.2f}%  | households in file: {int(f.n_hh)} | households with a recipient: {int(f.n_recv)}")
say(f"Fisher-Jenks class (1 = lowest): {f_class}")

# ------------------------------------------------------------------ Q5 redesign
# Sorted dot plot with approximate 95% Wilson intervals: shows uncertainty and small samples
z = 1.96
p = dist.share.values / 100
n = dist.n_ok.values
centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
dist["lo"] = np.maximum(centre - half, 0) * 100
dist["hi"] = (centre + half) * 100
dist["prov"] = (dist.dist_code // 100).map(prov_names)
dist = dist.sort_values("share").reset_index(drop=True)

fig, ax = plt.subplots(figsize=(13, 5.5))
pcol = dict(zip(prov_names.values(), ["#1b9e77", "#d95f02", "#7570b3", "#e7298a"]))
for i, r in dist.iterrows():
    c = pcol[r.prov]
    ax.plot([i, i], [r.lo, r.hi], color=c, alpha=0.5, lw=1.2)
    ax.plot(i, r.share, "o", color=c, mfc="white" if r.n_hh < 50 else c, ms=4)
fi = dist.index[dist.dist_code == focus_code][0]
ax.annotate(focus_name + " (focus)", (fi, dist.share[fi]), xytext=(fi - 25, 25), fontsize=8,
            arrowprops=dict(arrowstyle="->"))
ax.set_xlabel("Districts, ranked by share (126 PSLM districts)")
ax.set_ylabel("% of households receiving foreign remittances")
ax.set_title(f"Households receiving foreign remittances by district, 2019-20, with approximate 95% intervals\n"
             f"Source: {SRC}. Hollow dot = fewer than 50 households; vertical line = Wilson interval "
             f"(ignores survey weights and clustering)", fontsize=9)
ax.legend(handles=[Line2D([], [], marker="o", color=c, linestyle="", label=pn) for pn, c in pcol.items()],
          title="Province", frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("figures/q5_redesign_intervals.svg")
plt.show()

say("\n--- Q5 numbers ---")
z0 = dist[dist.share == 0]
say(f"Zero-share districts: {len(z0)}; median upper bound of their 95% interval: {z0.hi.median():.1f}%; max {z0.hi.max():.1f}%")
say(f"Median interval width, districts with n<50: {(dist[dist.n_hh<50].hi-dist[dist.n_hh<50].lo).median():.1f} points; n>=50: {(dist[dist.n_hh>=50].hi-dist[dist.n_hh>=50].lo).median():.1f} points")

with open("results.txt", "w") as fh:
    fh.write("\n".join(log))

