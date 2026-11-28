"""Generate synthetic product-analytics events for a corporate-housing booking platform."""
import numpy as np, pandas as pd, uuid
rng = np.random.default_rng(42)
N = 5000
START = pd.Timestamp("2026-08-03")  # a Monday
ACCOUNT = ["enterprise", "relocation_company", "insurance_carrier", "government"]
CHANNEL = ["organic", "paid_search", "referral", "email"]
DEVICE = ["desktop", "mobile"]
CITIES = ["Bangalore", "Mumbai", "Delhi", "Hyderabad", "Pune", "Chennai"]

users = pd.DataFrame({
    "user_id": [f"u_{i:05d}" for i in range(N)],
    "signup_ts": START + pd.to_timedelta(rng.integers(0, 12 * 7 * 24 * 60, N), unit="m"),
    "account_type": rng.choice(ACCOUNT, N, p=[.5, .25, .15, .10]),
    "channel": rng.choice(CHANNEL, N, p=[.35, .30, .15, .20]),
    "device": rng.choice(DEVICE, N, p=[.6, .4]),
})
ch_boost = {"organic": 1.0, "paid_search": 0.85, "referral": 1.25, "email": 1.05}
dev_boost = {"desktop": 1.0, "mobile": 0.8}
acc_boost = {"enterprise": 1.1, "relocation_company": 1.0, "insurance_carrier": 1.0, "government": 0.9}
base = [0.70, 0.78, 0.42, 0.62, 0.55]  # step-to-step conversion after sign-up
steps = ["property_search_performed", "property_viewed", "quote_requested",
         "booking_started", "booking_confirmed"]

rows = []
def add(u, name, ts, **props):
    rows.append({"event_id": str(uuid.uuid4()), "user_id": u.user_id, "event_name": name,
                 "event_ts": ts, "account_type": u.account_type, "channel": u.channel,
                 "device": u.device, **props})

for u in users.itertuples():
    t = u.signup_ts
    add(u, "user_signed_up", t)
    mult = ch_boost[u.channel] * dev_boost[u.device] * acc_boost[u.account_type]
    city = rng.choice(CITIES); nights = int(rng.integers(7, 90)); price = int(rng.integers(2500, 9000))
    pid = f"p_{rng.integers(1, 400):04d}"
    for step, p in zip(steps, base):
        if rng.random() > min(p * mult, 0.97):
            break
        t = t + pd.Timedelta(minutes=int(rng.integers(3, 60 * 36)))
        if step == "property_search_performed":
            add(u, step, t, city=city, nights=nights, guests=int(rng.integers(1, 6)))
        elif step == "property_viewed":
            add(u, step, t, property_id=pid, city=city, price_per_night=price)
        elif step == "quote_requested":
            add(u, step, t, property_id=pid, nights=nights, quote_value=price * nights)
        elif step == "booking_started":
            add(u, step, t, property_id=pid, quote_value=price * nights)
        else:
            add(u, step, t, property_id=pid, booking_value=price * nights,
                payment_method=rng.choice(["invoice", "card", "purchase_order"], p=[.5, .2, .3]))
    # return visits (feeds retention): decaying probability by week
    for w in range(1, 10):
        if rng.random() < 0.45 * (0.78 ** w) * mult:
            add(u, "app_visited", u.signup_ts + pd.Timedelta(days=7 * w, hours=int(rng.integers(0, 150))))

ev = pd.DataFrame(rows).sort_values("event_ts").reset_index(drop=True)
ev.to_csv("events.csv", index=False)
users.to_csv("users.csv", index=False)
print(f"{len(ev):,} events for {N:,} users -> events.csv, users.csv")
