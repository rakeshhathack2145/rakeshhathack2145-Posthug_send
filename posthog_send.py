"""OPTIONAL: replay events.csv into a PostHog free-tier project (pip install posthog).
Not run in the original build; set your own key/host first, then verify the events in PostHog."""
import pandas as pd, posthog
posthog.project_api_key = "YOUR_PROJECT_API_KEY"
posthog.host = "https://us.i.posthog.com"  # or eu.i.posthog.com
ev = pd.read_csv("events.csv").head(2000)   # keep it small for the free tier
meta = {"user_id", "event_name", "event_ts", "event_id"}
for r in ev.itertuples(index=False):
    props = {k: v for k, v in r._asdict().items() if k not in meta and pd.notna(v)}
    posthog.capture(distinct_id=r.user_id, event=r.event_name, properties=props, timestamp=pd.Timestamp(r.event_ts).to_pydatetime())
posthog.flush()
