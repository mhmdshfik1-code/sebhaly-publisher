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
        if test:  # DRAFT reel = not public
            return meta.facebook_reel_native(download(url), cap, draft=True)
        return meta.facebook_reel_native(download(url), cap, scheduled_unix=None if not when else int(when.timestamp()))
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

def fb_upgrade():
    """Re-schedule Facebook posts that were scheduled as plain page videos (before 2026-11-30) as real Reels.
    New reel first, old (unpublished, scheduled) video deleted only after the reel is accepted."""
    from . import meta
    st, t, rows = load_state(), now(), {r["key"]: r for r in load_rows()}
    for k, v in list(st.items()):
        if k.startswith("_") or "|facebook|" not in k or v.get("result", {}).get("type") == "reel": continue
        due = v.get("scheduled_for") and dt.datetime.fromisoformat(v["scheduled_for"])
        if not due or due < t + dt.timedelta(minutes=15) or k not in rows: continue
        old = v["result"]["id"]
        try:
            res = publish(rows[k], due)
            st[k] = {"at": t.isoformat(), "scheduled_for": due.isoformat(), "result": res, "replaced": old}
            save_state(st)
            meta.delete_video(old); print("UPGRADED", k, old, "->", res)
        except Exception as e:
            st.setdefault("_failures", []).append({"key": k, "at": t.isoformat(), "error": "fb_upgrade: " + str(e)[:300]})
            save_state(st); traceback.print_exc()

def replace_scheduled():
    """state/replace_requests.json = [keys]: a post already scheduled natively (YouTube/Facebook/TikTok) whose video was
    replaced after approval (e.g. 501–510 with the narrator voice, Mohamed's card 2026-12-18). New post first at the same
    slot (passes qa_gate on the new sha256), the old scheduled one is deleted only after the new one is accepted."""
    from . import meta, youtube, buffer
    f = os.path.join(ROOT, "state", "replace_requests.json")
    if not os.path.exists(f): return
    keys = json.load(open(f, encoding="utf-8")); st, t, rows = load_state(), now(), {r["key"]: r for r in load_rows()}
    left = []
    for k in keys:
        v = st.get(k)
        if not v or k not in rows: continue                       # not scheduled yet -> normal flow uses the new file
        due = dt.datetime.fromisoformat(v["scheduled_for"])
        if due < t + LEAD: continue                               # too late (already live / about to go): leave it
        plat, old = k.split("|")[2], (v.get("result") or {}).get("id")
        try:
            res = publish(rows[k], due)
            st[k] = {"at": t.isoformat(), "scheduled_for": due.isoformat(), "result": res, "replaced": old}; save_state(st)
        except Exception as e:
            left.append(k)
            st.setdefault("_failures", []).append({"key": k, "at": t.isoformat(), "error": "replace: " + str(e)[:300]})
            save_state(st); traceback.print_exc(); continue
        try:   # the new post exists now: a failed delete must NOT retry the upload (2026-12-18: YouTube token is upload-only -> 403)
            if old:
                if plat == "tiktok": buffer.delete_post(old)
                elif plat.startswith("youtube"): youtube.delete(old)
                elif plat == "facebook": meta.delete_video(old)
            print("REPLACED", k, old, "->", res)
        except Exception as e:
            st.setdefault("_needs_manual_delete", []).append({"key": k, "platform": plat, "id": old, "at": t.isoformat(), "error": str(e)[:200]})
            st.setdefault("_failures", []).append({"key": k, "at": t.isoformat(), "error": "replace: " + str(e)[:300]})
            save_state(st); traceback.print_exc()
    json.dump(left, open(f, "w", encoding="utf-8"), ensure_ascii=False) if left else os.remove(f)

def stats():
    """Views per post -> state/stats.json (input for the weekly analytics: double what works, drop weak ideas)."""
    from . import meta, youtube
    st, out = load_state(), {"at": now().isoformat(), "posts": {}}
    yt = [v["result"]["id"] for k, v in st.items() if not k.startswith("_") and "|youtube" in k and v.get("result", {}).get("id")]
    ys = youtube.stats(yt) if yt else {}
    for k, v in st.items():
        if k.startswith("_"): continue
        rid, p = (v.get("result") or {}).get("id"), k.split("|")[2]
        if not rid: continue
        if p.startswith("youtube"): out["posts"][k] = ys.get(rid, ys if "error" in ys else {})
        elif p == "facebook": out["posts"][k] = meta.stats_fb(rid)
        elif p == "instagram": out["posts"][k] = meta.stats_ig(rid)
        elif p == "tiktok":  # Buffer gives TikTok metrics on the free plan (found 2026-12-14): views, avg watch time, reactions...
            try:
                from . import buffer
                q = 'query($i:PostId!){ post(input:{id:$i}){ status externalLink metricsUpdatedAt metrics { type value } } }'
                pp = buffer.gql(q, {"i": rid})["post"]
                out["posts"][k] = {"status": pp.get("status"), "link": pp.get("externalLink"), "metricsUpdatedAt": pp.get("metricsUpdatedAt"),
                                   **{m["type"]: m["value"] for m in pp.get("metrics") or []}}
            except Exception as e: out["posts"][k] = {"error": str(e)[:200]}
        else: out["posts"][k] = {"note": "unknown platform"}
    json.dump(out, open(os.path.join(ROOT, "state", "stats.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False)[:3000])

def followers():
    """Real follower counts -> state/followers.json. Unknown = value null + reason (never a bare null)."""
    from . import meta, youtube
    out = {"at": now().isoformat()}
    try: v, why = youtube.followers()
    except Exception as e: v, why = None, f"YouTube: {type(e).__name__}"
    out["youtube"] = {"value": v, "why": why}
    try:
        m = meta.check()
        out["facebook"] = {"value": m.get("page_followers"), "why": None if m.get("page_followers") is not None else "Meta مارجّعش العدد"}
        out["instagram"] = {"value": m.get("ig_followers"), "why": None if m.get("ig_followers") is not None else "Meta مارجّعش العدد"}
    except Exception as e:
        out["facebook"] = out["instagram"] = {"value": None, "why": f"Meta: {str(e)[:80]}"}
    out["tiktok"] = {"value": None, "why": "Buffer المجاني مابيدّيش عدد المتابعين، ومافيش TikTok API عندنا"}
    json.dump(out, open(os.path.join(ROOT, "state", "followers.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False))

def upcoming_gaps(st, t, hours=48):
    """Reels due in the next 48 h whose video or QA report is not in sebhaly-media yet (early warning, 2026-12-06)."""
    import requests
    base, out, seen = os.environ.get("MEDIA_BASE_URL", "").rstrip("/"), [], set()
    if not base: return ["MEDIA_BASE_URL missing"]
    for r in load_rows():
        if r["key"] in st or not r["when"] or not (t <= r["when"] <= t + dt.timedelta(hours=hours)): continue
        sub = "long" if r["platform"] == "youtube_long" else "reels"
        if (sub, r["reel"]) in seen: continue
        seen.add((sub, r["reel"]))
        try: ok = requests.head(f"{base}/qa/{sub}_{int(r['reel']):02d}.json", timeout=30).status_code == 200
        except Exception: ok = False
        if not ok: out.append(f"{sub} {r['reel']} due {r['when'].isoformat()}")
    return out

def check():
    st, t = load_state(), now()
    day = t - dt.timedelta(hours=24)
    posts = [k for k, v in st.items() if not k.startswith("_") and dt.datetime.fromisoformat(v["at"]) >= day]
    fails = [f for f in st.get("_failures", []) if dt.datetime.fromisoformat(f["at"]) >= day]
    missed = [m for m in st.get("_missed", []) if dt.datetime.fromisoformat(m["noticed"]) >= day]
    s = {"date": t.date().isoformat(), "posts_last_24h": len(posts), "publish_failures_last_24h": len(fails) + len(missed),
         "failures": fails, "missed": missed, "upcoming_without_video": upcoming_gaps(st, t)}
    json.dump(s, open(os.path.join(ROOT, "state", "summary.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(s, ensure_ascii=False))

def main():
    a = argparse.ArgumentParser(); a.add_argument("mode", choices=["prepare", "slot", "test", "check", "channels", "meta_check", "fb_delete", "fb_upgrade", "stats", "followers", "delete", "audit", "fb_about", "winners", "caps", "scout", "scout_discover", "retention"])
    a.add_argument("--platform"); a.add_argument("--reel", default="1"); a.add_argument("--video", default=""); a.add_argument("--public", action="store_true")
    x = a.parse_args()
    if x.mode == "check":
        check()
        for f in (followers, stats):   # never let these break the daily check
            try: f()
            except Exception: traceback.print_exc()
        return
    if x.mode == "audit":  # v2 step 0: read-only distribution audit -> state/audit.json
        from .audit import audit; return audit()
    if x.mode == "winners":  # «النجاح يتعاد» كل جمعة (قرار محمد 2026-12-15) -> state/winners/<date>.md
        from .winners import run as winners_run; return winners_run()
    if x.mode == "caps":  # الفريق v3: صلاحيات المفاتيح الحالية (قراية بس) -> state/v3/caps.json
        from .caps import run as caps_run; return caps_run()
    if x.mode == "retention":  # المحلل (الفريق v3) -> state/v3/retention.json
        from .retention import run as ret_run; return ret_run()
    if x.mode in ("scout", "scout_discover"):  # الكشّاف كل خميس (الفريق v3) -> state/v3/scout/
        from . import scout; return scout.run() if x.mode == "scout" else scout.discover()
    if x.mode == "stats": return stats()
    if x.mode == "followers": return followers()
    if x.mode == "fb_upgrade": return fb_upgrade()
    if x.mode == "fb_about":  # وصف صفحة فيسبوك (قرار المظلة 2026-12-15). من غير إيموجي: بيبوظ في الوصف (ملف 12)
        from . import meta
        return print("FB_ABOUT", meta.set_about("CV؟ عرض؟ تحضير دروس؟ تقرير لمديرك؟ سيبهالي | مصنوع بالذكاء الاصطناعي"))
    if x.mode == "meta_check":  # no secrets printed: names, follower counts, token type/expiry only
        from . import meta
        return print(json.dumps(meta.check(), ensure_ascii=False))
    if x.mode == "delete":  # --platform youtube|facebook|instagram|tiktok(Buffer post id) --video <id>; Mohamed's OK required
        from . import meta, youtube
        if x.platform == "tiktok":
            from . import buffer; res = buffer.delete_post(x.video)
        else: res = youtube.delete(x.video) if x.platform == "youtube" else meta.delete_video(x.video)
        st = load_state(); st.setdefault("_deleted", []).append({"platform": x.platform, "id": x.video, "at": now().isoformat()}); save_state(st)
        return print("DELETED", x.platform, x.video, res)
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
    if x.mode in ("prepare", "slot"):
        try: replace_scheduled()
        except Exception: traceback.print_exc()
    sys.exit(1 if run(rows, x.mode) else 0)

if __name__ == "__main__": main()
