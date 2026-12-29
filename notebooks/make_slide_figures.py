"""Presentation charts: re-runs the notebook's code, then draws large-font versions sized for the slides."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import matplotlib.dates as mdates

NB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NYC_Collisions_EDA.ipynb")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures", "presentation")
os.makedirs(OUT, exist_ok=True)

# --- run the notebook's code to get the same data frames -------------------------------------
os.chdir(os.path.dirname(NB))
ns = {}
plt.show = lambda *a, **k: plt.close("all")
for cell in json.load(open(NB))["cells"]:
    if cell["cell_type"] == "code":
        src = "".join(cell["source"])
        if "plotly" in src:
            continue
        exec(src, ns)
df, daily, borough_stats = ns["df"], ns["daily"], ns["borough_stats"]

# --- shared slide style ---------------------------------------------------------------------
INK, RED, AMBER, BLUE, GREY, LIGHT = "#1B2433", "#C44E52", "#DD8452", "#4C72B0", "#8C8C8C", "#B0BCD6"
plt.rcdefaults()
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 17, "axes.titlesize": 19, "axes.labelsize": 17,
    "xtick.labelsize": 16, "ytick.labelsize": 16, "legend.fontsize": 16,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 12,
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.grid": True, "grid.color": "#E4E4E4", "grid.linewidth": 1, "axes.axisbelow": True,
    "figure.dpi": 100, "savefig.dpi": 200,
})

def datefmt(ax):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

# 1. Hour x weekday heatmap (full width) ----------------------------------------------------
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
hd = (df.dropna(subset=["hour"]).pivot_table(index="day_of_week", columns="hour", values="collision_id", aggfunc="size").reindex(days))
fig, ax = plt.subplots(figsize=(16, 5.2))
im = ax.imshow(hd.values, aspect="auto", cmap="rocket_r" if False else "magma_r")
ax.set_yticks(range(7), [d[:3] for d in days])
ax.set_xticks(range(0, 24, 2), [f"{h:02d}:00" for h in range(0, 24, 2)])
ax.grid(False)
cb = fig.colorbar(im, ax=ax, pad=0.01)
cb.set_label("crashes (Jan 2024 – Nov 2026)")
ax.set_title("Crashes by hour and day of week")
save(fig, "s_q1_heatmap")

# 2. Volume vs deadliness by hour (split) ------------------------------------------------------
hourly = df.dropna(subset=["hour"]).groupby("hour").agg(crashes=("collision_id", "size"),
                                                      fatal=("persons_killed", lambda s: (s > 0).mean() * 1000))
fig, ax1 = plt.subplots(figsize=(10, 5.6))
ax1.bar(hourly.index, hourly["crashes"] / 1000, color=LIGHT, label="Crashes (thousands)")
ax1.set_ylabel("Crashes (thousands)")
ax1.set_xlabel("Hour of day")
ax1.set_xticks(range(0, 24, 3))
ax2 = ax1.twinx()
ax2.plot(hourly.index, hourly["fatal"], color=RED, lw=3.5, marker="o", ms=7, label="Fatal per 1,000 crashes")
ax2.set_ylabel("Fatal crashes per 1,000", color=RED)
ax2.tick_params(axis="y", colors=RED)
ax2.grid(False); ax2.spines["right"].set_visible(True)
ax2.annotate("6.6 at 3 AM", (3, hourly.loc[3, "fatal"]), xytext=(6.2, 6.4), color=RED, fontsize=17, fontweight="bold",
             arrowprops=dict(arrowstyle="->", color=RED))
ax2.annotate("1.4 at 4 PM", (16, hourly.loc[16, "fatal"]), xytext=(12.5, 3.6), color=RED, fontsize=17, fontweight="bold",
             arrowprops=dict(arrowstyle="->", color=RED))
ax1.set_title("Bars: how many crashes · Line: how deadly")
save(fig, "s_q1_night")

# 3. Where: map + per-resident bars (full width, two panels) ----------------------------------------
geo = df.dropna(subset=["latitude"]); fatal = geo[geo["severity"] == "Fatal"]
fig, (axm, axb) = plt.subplots(1, 2, figsize=(16, 6.2), gridspec_kw={"width_ratios": [1, 1.25]})
axm.hexbin(geo["longitude"], geo["latitude"], gridsize=90, bins="log", cmap="Greys", mincnt=1)
axm.scatter(fatal["longitude"], fatal["latitude"], s=9, color=RED, label="Fatal crash")
axm.set_aspect(1.3); axm.set_xticks([]); axm.set_yticks([]); axm.grid(False)
for sp in axm.spines.values(): sp.set_visible(False)
axm.legend(loc="upper left", frameon=False)
axm.set_title("Every crash (grey) and every fatal crash (red)")
order = ["MANHATTAN", "BRONX", "BROOKLYN", "QUEENS", "STATEN ISLAND"]
b = borough_stats.set_index("borough").reindex(order)
y = np.arange(len(order))
axb.barh(y - 0.2, b["crashes_per_1k_residents_yr"], height=0.4, color=BLUE, label="Crashes per 1,000 residents")
axb.barh(y + 0.2, b["killed_per_100k_yr"], height=0.4, color=RED, label="Deaths per 100,000 residents")
for i, (c, k) in enumerate(zip(b["crashes_per_1k_residents_yr"], b["killed_per_100k_yr"])):
    axb.text(c + 0.15, i - 0.2, f"{c:.1f}", va="center", fontsize=16)
    axb.text(k + 0.15, i + 0.2, f"{k:.1f}", va="center", fontsize=16, color=RED)
axb.set_yticks(y, [o.title() for o in order]); axb.invert_yaxis()
axb.set_xlim(0, 12.5); axb.grid(axis="y", visible=False)
axb.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2, frameon=False)
axb.set_title("Per resident, per year (Census 2020)")
fig.tight_layout(w_pad=3)
save(fig, "s_q1_where")

# 4. Victims: killed vs injured composition (split) -------------------------------------------------
vic = pd.DataFrame({"Injured": [df.pedestrians_injured.sum(), df.cyclist_injured.sum(), df.motorist_injured.sum()],
                    "Killed": [df.pedestrians_killed.sum(), df.cyclist_killed.sum(), df.motorist_killed.sum()]},
                   index=["Pedestrians", "Cyclists", "Motorists"])
share = vic / vic.sum()
fig, ax = plt.subplots(figsize=(10, 5.2))
left = np.zeros(2); cols = [RED, AMBER, GREY]
for (name, row), c in zip(share.iterrows(), cols):
    vals = row[["Killed", "Injured"]].values
    ax.barh([0, 1], vals, left=left, color=c, height=0.6, label=name)
    for i, v in enumerate(vals):
        if v > 0.07:
            ax.text(left[i] + v / 2, i, f"{v:.0%}", ha="center", va="center", color="white", fontsize=19, fontweight="bold")
    left += vals
ax.set_yticks([0, 1], ["Killed\n(622)", "Injured\n(141,629)"])
ax.xaxis.set_major_formatter(mtick.PercentFormatter(1)); ax.set_xlim(0, 1)
ax.invert_yaxis(); ax.grid(False)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False)
ax.set_title("Who are the victims? (road-user group recorded)")
save(fig, "s_q2_victims")

# 5. Factors: deadliness (split) ------------------------------------------------------------
fs = ns["factor_stats"].sort_values("fatal_per_1000", ascending=False).head(8).iloc[::-1]
short = {"Pedestrian/Bicyclist/Other Pedestrian Error/Confusion": "Pedestrian/cyclist error",
         "Failure to Yield Right-of-Way": "Failure to yield", "Traffic Control Disregarded": "Ran a red light / sign",
         "Driver Inattention/Distraction": "Driver inattention", "Passing or Lane Usage Improper": "Improper lane use",
         "View Obstructed/Limited": "View obstructed"}
labels = [short.get(i, i) for i in fs.index]
fig, ax = plt.subplots(figsize=(10, 5.6))
colors = [RED if l == "Unsafe Speed" else ("#E8A5A7") for l in labels]
ax.barh(labels, fs["fatal_per_1000"], color=colors)
for i, v in enumerate(fs["fatal_per_1000"]):
    ax.text(v + 0.2, i, f"{v:.1f}", va="center", fontsize=17)
ax.set_xlabel("Fatal crashes per 1,000 crashes"); ax.grid(axis="y", visible=False)
ax.set_xlim(0, fs["fatal_per_1000"].max() * 1.15)
ax.set_title("Deadliest reported causes (≥500 crashes each)")
save(fig, "s_q2_factors")

# 6. E-micromobility: Jan–Nov by year, grouped bars (full width) ----------------------------------
sm = df[df["month"] <= 11]
yearly = sm.groupby("year").agg(escooter=("involves_escooter", "sum"), ebike=("involves_ebike", "sum"))
monthly = df.groupby("year_month").agg(n=("collision_id", "size"), es=("involves_escooter", "sum"), eb=("involves_ebike", "sum"))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 5.0), gridspec_kw={"width_ratios": [1, 1.6]})
x = np.arange(3)
a1.bar(x - 0.2, yearly["escooter"], width=0.4, color=RED, label="E-scooter")
a1.bar(x + 0.2, yearly["ebike"], width=0.4, color=GREY, label="E-bike")
for i, (s, e) in enumerate(zip(yearly["escooter"], yearly["ebike"])):
    a1.text(i - 0.2, s + 25, f"{s:,}", ha="center", fontsize=15, color=RED, fontweight="bold")
    a1.text(i + 0.2, e + 25, f"{e:,}", ha="center", fontsize=15)
a1.set_xticks(x, ["2024", "2025", "2026"]); a1.set_ylim(0, 2400); a1.grid(axis="x", visible=False)
a1.legend(frameon=False, loc="upper center", ncol=2); a1.set_title("Crashes, January–November")
a2.plot(monthly.index, monthly["es"] / monthly["n"], color=RED, lw=3, label="E-scooter")
a2.plot(monthly.index, monthly["eb"] / monthly["n"], color=GREY, lw=3, label="E-bike")
a2.yaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=1))
a2.legend(frameon=False, loc="upper left"); a2.set_title("Share of all crashes, by month"); datefmt(a2)
fig.tight_layout(w_pad=3)
save(fig, "s_q3_micromobility")

# 7. Congestion zone: index lines + change bars (full width) ------------------------------------
located = df[df["area"] != "No location"]
zm = located.groupby(["year_month", "area"]).size().unstack()
idx = (zm / zm.loc["2024"].mean() * 100).rolling(3, center=True).mean()
did = located[located["month"] <= 11].pivot_table(index="area", columns="year", values="collision_id", aggfunc="size")
chg = pd.DataFrame({"2025": did[2025] / did[2024] - 1, "2026": did[2026] / did[2024] - 1}).loc[["Congestion zone", "Rest of Manhattan", "Rest of NYC"]]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 5.6), gridspec_kw={"width_ratios": [1.7, 1]})
for area, c, lw in [("Congestion zone", RED, 4), ("Rest of Manhattan", AMBER, 2.5), ("Rest of NYC", GREY, 2.5)]:
    a1.plot(idx.index, idx[area], color=c, lw=lw, label=area)
a1.axvline(pd.Timestamp("2025-01-05"), color=INK, ls="--", lw=1.5)
a1.text(pd.Timestamp("2025-01-20"), 109.5, "Toll starts", fontsize=16)
a1.axhline(100, color="#999999", lw=1)
a1.set_ylabel("Index (2024 average = 100)")
a1.legend(frameon=False, loc="lower right", fontsize=15); a1.set_title("Monthly crashes, 3-month average"); datefmt(a1)
y = np.arange(3)
a2.barh(y - 0.2, chg["2025"], height=0.4, color=LIGHT, label="2025 vs 2024")
a2.barh(y + 0.2, chg["2026"], height=0.4, color=BLUE, label="2026 vs 2024")
for i in range(3):
    for off, col in [(-0.2, "2025"), (0.2, "2026")]:
        v = chg[col].iloc[i]
        a2.text(v + (0.002 if v >= 0 else -0.002), i + off, f"{v:+.1%}", va="center", ha="left" if v >= 0 else "right", fontsize=15)
a2.set_yticks(y, ["Zone", "Rest of\nManhattan", "Rest of\nNYC"]); a2.invert_yaxis()
a2.axvline(0, color=INK, lw=1); a2.set_xlim(-0.06, 0.06)
a2.xaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0)); a2.grid(axis="y", visible=False)
a2.legend(frameon=False, loc="lower right", fontsize=14); a2.set_title("Change, Jan–Nov")
fig.tight_layout(w_pad=3)
save(fig, "s_q4_zone")

# 8. Weather: effect bars + z-score seasonality (full width) ------------------------------------
dly = daily.copy()
inj_base = dly.groupby(["month", "day_of_week"])["injured"].transform("mean")
dly["inj_vs"] = dly["injured"] / inj_base - 1
groups = {"Rain\n1–10 mm": dly["rain_category"] == "Rain (1-10 mm)",
          "Heavy rain\n>10 mm": dly["rain_category"] == "Heavy rain (>10 mm)",
          "Snow\n≥1 cm": dly["snow_day"],
          "Hot day\n>24 °C": dly["temperature_mean_c"] > 24}
eff = pd.DataFrame({k: [dly.loc[m, "crashes_vs_typical"].mean(), dly.loc[m, "inj_vs"].mean(), m.sum()] for k, m in groups.items()},
                   index=["crashes", "injured", "days"]).T
fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 5.6), gridspec_kw={"width_ratios": [1, 1.45]})
x = np.arange(len(eff))
a1.bar(x - 0.2, eff["crashes"], width=0.4, color=BLUE, label="Crashes")
a1.bar(x + 0.2, eff["injured"], width=0.4, color=AMBER, label="People injured")
for i in range(len(eff)):
    for off, col in [(-0.2, "crashes"), (0.2, "injured")]:
        v = eff[col].iloc[i]
        a1.text(i + off, v + (0.005 if v >= 0 else -0.005), f"{v:+.0%}", ha="center", va="bottom" if v >= 0 else "top", fontsize=14)
a1.set_xticks(x, [f"{k}\n({int(d)} days)" for k, d in zip(eff.index, eff["days"])], fontsize=14)
a1.axhline(0, color=INK, lw=1); a1.yaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0))
a1.set_ylim(-0.16, 0.16); a1.grid(axis="x", visible=False)
a1.legend(frameon=False, loc="upper left"); a1.set_title("vs. a typical day (same weekday, month)")
mw = dly.set_index("date")[["injured", "crashes", "temperature_mean_c"]].resample("MS").mean()
z = (mw - mw.mean()) / mw.std()
a2.plot(z.index, z["temperature_mean_c"], color=RED, lw=3, label="Temperature")
a2.plot(z.index, z["injured"], color=AMBER, lw=3, label="Injured per day")
a2.plot(z.index, z["crashes"], color=BLUE, lw=2, ls="--", label="Crashes per day")
a2.axhline(0, color="#999999", lw=1); a2.set_ylabel("z-score")
a2.legend(frameon=False, loc="lower center", ncol=3, fontsize=14, bbox_to_anchor=(0.5, -0.32))
a2.set_title("Monthly means on one scale (StandardScaler)"); datefmt(a2)
fig.tight_layout(w_pad=3)
save(fig, "s_q5_weather")
print(eff.round(3))

# 9. Challenges: two small charts ------------------------------------------------------------
raw = pd.read_parquet("../data/processed/crashes_renamed.parquet")
q = raw["crash_date"].str[:4] + "Q" + ((raw["crash_date"].str[5:7].astype(int) - 1) // 3 + 1).astype(str)
f1 = raw["contributing_factor_1"]
known = (~f1.isin(["Unspecified", "Does Not Apply"]) & f1.notna()).groupby(q).mean()
fig, ax = plt.subplots(figsize=(7.4, 3.4))
ax.plot(range(len(known)), known.values, color=RED, lw=3.5, marker="o", ms=7)
ax.set_xticks(range(0, len(known), 2), known.index[::2], fontsize=14)
ax.yaxis.set_major_formatter(mtick.PercentFormatter(1)); ax.set_ylim(0, 0.9)
ax.axvline(4.5, color=INK, ls="--", lw=1.2); ax.text(4.65, 0.8, "Apr 2025", fontsize=14)
ax.set_title("Crashes with a known cause, per quarter", fontsize=17)
save(fig, "s_chal_cause")
lat = pd.to_numeric(raw["latitude"]); nolat = lat.isna() | (lat == 0)
yr = raw["crash_date"].str[:4]
miss = pd.DataFrame({"No borough": raw["borough"].isna().groupby(yr).mean(), "No location at all": (raw["borough"].isna() & nolat).groupby(yr).mean()})
fig, ax = plt.subplots(figsize=(7.4, 3.4))
x = np.arange(3)
ax.bar(x - 0.2, miss["No borough"], width=0.4, color=AMBER, label="No borough")
ax.bar(x + 0.2, miss["No location at all"], width=0.4, color=RED, label="No location at all")
for i in range(3):
    ax.text(i - 0.2, miss["No borough"].iloc[i] + 0.008, f"{miss['No borough'].iloc[i]:.1%}", ha="center", fontsize=14)
    ax.text(i + 0.2, miss["No location at all"].iloc[i] + 0.008, f"{miss['No location at all'].iloc[i]:.1%}", ha="center", fontsize=14)
ax.set_xticks(x, miss.index); ax.yaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0)); ax.set_ylim(0, 0.34)
ax.legend(frameon=False, fontsize=14); ax.grid(axis="x", visible=False)
ax.set_title("Crashes with missing location, by year", fontsize=17)
save(fig, "s_chal_location")
print(known.round(3).to_dict()); print(miss.round(3))

# 10. Overview: distribution of crashes per day ---------------------------------------------------
fig, ax = plt.subplots(figsize=(15.5, 3.3))
ax.hist(daily["crashes"], bins=45, color="#7C8FB8", edgecolor="white")
ax.axvline(daily["crashes"].mean(), color=AMBER, lw=3)
ax.text(daily["crashes"].mean() + 3, ax.get_ylim()[1] * 0.85, "mean 239", color=AMBER, fontsize=17, fontweight="bold")
ax.set_xlabel("Crashes in one day"); ax.set_ylabel("Days")
ax.set_title("Distribution of daily crash counts (1,065 days): roughly symmetric, 122 to 347")
save(fig, "s_overview_hist")
print("done")
