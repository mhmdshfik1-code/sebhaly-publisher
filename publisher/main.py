"""سيبهالي publisher.
  python -m publisher.main prepare   # daily 07:xx Cairo: schedules today's YouTube/Facebook/TikTok at their slot
  python -m publisher.main slot      # around each slot: Instagram at time + catch-up for anything missed (fallback)
  python -m publisher.main test --platform youtube --reel 1   # one test (YouTube unlisted, Facebook unpublished)
  python -m publisher.main check     # daily summary (posts/failures last 24h) -> state/summary.json
Regular posting runs only when repo variable PUBLISHING_ENABLED == 'true' (off until الأثر finishes launch)."""
import argparse, datetime as dt, json, os, sys, traceback
from .common import qa_gate, load_rows, load_state, save_state, video_url, download, CAIRO, ROOT

CATCHUP = dt.timedelta(hours=6)   # a slot missed by up to 6h is still posted by the next run
AHEAD = dt.timedelta(hours=36)   # GitHub cron can skip a whole day: schedule up to 36 h ahead natively
LEAD = dt.timedelta(minutes=20)   # scheduled-ahead posts must be at least 20 min in the future

def now(): return dt.datetime.now(CAIRO)
def iso_utc(t): return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def publish(row, when=None, test=False, url=None):
    p, cap = row["platform"], row["caption"]
    if not url:  # standard reel: must pass QA (a custom --video test file is checked by hand)
        url = video_url(row["reel"], p); qa_gate(row["reel"], p, url)
    if p in ("youtube", "youtube_long"):
        from . import youtube
        title = row["yt_title"] or row["name"]
        if test: title = "تجربة — " + title
        return youtube.upload(download(url), title, cap,
                              privacy="unlisted" if test else "public",
                              publish_at=None if test or not when else iso_utc(when))
    if p == "facebook":
        from . import meta
        return meta.facebook_reel(url, cap, published=not test,
                                  scheduled_unix=None if test or not when else int(when.timestamp()))
    if p == "instagram" and ig_via_buffer():
        from . import buffer
        return buffer.instagram_post(url, cap, None if not when else iso_utc(when))
    if p == "instagram":
        from . import meta
        if test: raise SystemExit("Instagram has no unlisted mode: a test would be public. Needs Mohamed's OK.")
        return meta.instagram_reel(url, cap)
    if p == "tiktok":
        from . import buffer
        return buffer.tiktok_post(url, cap, None if not when else iso_utc(when))
    raise ValueError(p)

_igb = None
def ig_via_buffer():
    global _igb
    if _igb is None:
        try:
            from . import buffer; _igb = bool(buffer.instagram_channel_id())
        except Exception: _igb = False
    return _igb

def run(rows, mode):
    st, t, fails = load_state(), now(), 0
    for r in rows:
        if r["key"] in st or not r["when"]: continue
        ahead = r["platform"] in ("youtube", "youtube_long", "facebook", "tiktok") or (r["platform"] == "instagram" and ig_via_buffer())
        due = r["when"]
        if mode == "prepare" and ahead and t + LEAD <= due <= t + AHEAD:
            when = due                                   # platform publishes it itself at the slot
        elif due <= t + dt.timedelta(minutes=5) and t - due <= CATCHUP:
            when = None                                  # due now / missed -> post now (fallback)
        else:
            if due < t - CATCHUP and not any(f.get("key") == r["key"] for f in st.get("_missed", [])):
                st.setdefault("_missed", []).append({"key": r["key"], "due": due.isoformat(), "noticed": t.isoformat()})
                print("MISSED (more than 6 h late, not posted):", r["key"])
            continue
        try:
            res = publish(r, when)
            st[r["key"]] = {"at": t.isoformat(), "scheduled_for": due.isoformat(), "result": res}
            print("OK", r["key"], res)
        except Exception as e:
            fails += 1
            st.setdefault("_failures", []).append({"key": r["key"], "at": t.isoformat(), "error": str(e)[:300]})
            traceback.print_exc()
        save_state(st)
    return fails

def check():
    st, t = load_state(), now()
    day = t - dt.timedelta(hours=24)
    posts = [k for k, v in st.items() if not k.startswith("_") and dt.datetime.fromisoformat(v["at"]) >= day]
    fails = [f for f in st.get("_failures", []) if dt.datetime.fromisoformat(f["at"]) >= day]
    s = {"date": t.date().isoformat(), "posts_last_24h": len(posts), "publish_failures_last_24h": len(fails),
         "failures": fails}
    json.dump(s, open(os.path.join(ROOT, "state", "summary.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(s, ensure_ascii=False))

def main():
    a = argparse.ArgumentParser(); a.add_argument("mode", choices=["prepare", "slot", "test", "check", "channels", "meta_check", "fb_delete"])
    a.add_argument("--platform"); a.add_argument("--reel", default="1"); a.add_argument("--video", default=""); a.add_argument("--public", action="store_true")
    x = a.parse_args()
    if x.mode == "check": return check()
    if x.mode == "meta_check":  # no secrets printed: names, follower counts, token type/expiry only
        from . import meta
        return print(json.dumps(meta.check(), ensure_ascii=False))
    if x.mode == "fb_delete":  # --video = Facebook video id; Mohamed's OK required
        from . import meta
        return print("DELETED", x.video, meta.delete_video(x.video))
    if x.mode == "channels":
        from . import buffer
        return print([(c["service"], c["name"], c["displayName"]) for c in buffer.channels()])
    rows = load_rows()
    if x.mode == "test":
        r = next(r for r in rows if r["platform"] == x.platform and r["reel"] == str(x.reel))
        url = (os.environ["MEDIA_BASE_URL"].rstrip("/") + "/" + x.video.lstrip("/")) if x.video else None
        res = publish(r, None, test=not x.public, url=url)  # --public: one approved real post
        st = load_state(); st.setdefault("_tests", []).append({"key": r["key"], "at": now().isoformat(), "result": res})
        if x.public:  # a real post counts as done, so the schedule never posts this row again
            st[r["key"]] = {"at": now().isoformat(), "scheduled_for": None, "result": res, "manual": True}
        save_state(st); return print("TEST OK", res)
    if os.environ.get("PUBLISHING_ENABLED") != "true":
        return print("PUBLISHING_ENABLED is not 'true': regular posting is off (waits for الأثر launch + Mohamed).")
    sys.exit(1 if run(rows, x.mode) else 0)

if __name__ == "__main__": main()
