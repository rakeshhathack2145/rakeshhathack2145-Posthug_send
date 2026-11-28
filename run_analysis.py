import sqlite3, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ev = pd.read_csv("events.csv", parse_dates=["event_ts"])
con = sqlite3.connect(":memory:"); ev.to_sql("events", con, index=False)
q = [s.strip() for s in open("queries.sql").read().split(";") if "SELECT" in s]
names = ["funnel", "conversion_by_channel", "quote_to_book_by_segment", "cohort_retention"]
res = {}
for n, s in zip(names, q):
    res[n] = pd.read_sql(s, con); res[n].to_csv(f"output_{n}.csv", index=False)
    print(f"\n== {n} ==\n{res[n].head(12).to_string(index=False)}")
# median time from first search to confirmed booking
p = ev.pivot_table(index="user_id", columns="event_name", values="event_ts", aggfunc="min")
ttc = (p["booking_confirmed"] - p["property_search_performed"]).dropna().dt.total_seconds() / 3600
print(f"\nMedian hours, first search -> confirmed booking: {ttc.median():.1f} (n={len(ttc)})")
# charts
f = res["funnel"]; fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(f["event_name"][::-1], f["users"][::-1], color="#1F3A5F")
for i, (u, pct) in enumerate(zip(f["users"][::-1], f["pct_of_signups"][::-1])): ax.text(u + 40, i, f"{u:,} ({pct}%)", va="center", fontsize=8)
ax.set_title("Signup-to-booking funnel"); ax.set_xlim(0, f["users"].max() * 1.25); plt.tight_layout(); plt.savefig("funnel.png", dpi=150)
r = res["cohort_retention"].pivot(index="cohort_week", columns="week_n", values="active_users")
r = r.div(r[0], axis=0) * 100
fig, ax = plt.subplots(figsize=(8, 5)); im = ax.imshow(r.values, cmap="Blues", aspect="auto", vmin=0, vmax=100)
ax.set_xticks(range(r.shape[1])); ax.set_yticks(range(r.shape[0])); ax.set_yticklabels(r.index, fontsize=7)
ax.set_xlabel("Weeks since signup"); ax.set_title("Weekly cohort retention (%)"); plt.colorbar(im); plt.tight_layout(); plt.savefig("retention.png", dpi=150)
