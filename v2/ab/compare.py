"""مقارنة A/B بين v1 وv2 بالكود (2026-12-14). v2 = ريلز 401–499. النافذة: بوستات من 2026-12-16.
بيمشي على تاريخ git لـ state/stats.json (بيتحدّث كل يوم مع check) فبيطلع المشاهدات بعد ~24 و~72 ساعة من النشر.
python3 v2/ab/compare.py  → جدول + v2/ab/result.json"""
import json, subprocess, datetime as dt, statistics as S, os
START = dt.datetime(2026, 12, 16, tzinfo=dt.timezone(dt.timedelta(hours=2)))
def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True).stdout
snaps = []
for h in git("log", "--format=%H", "--", "state/stats.json").split()[:60]:
    try:
        j = json.loads(git("show", f"{h}:state/stats.json")); snaps.append((dt.datetime.fromisoformat(j["at"]), j["posts"]))
    except Exception: pass
snaps.sort(key=lambda x: x[0])
posted = json.load(open("state/posted.json"))
def arm(k):  # v1 = ريلز CV بس (< 400). 5xx = فئات جديدة (ثريد التوسيع 2026-12-15) برّه المقارنة
    n = int(k.split("|")[3]); return "v2" if 400 <= n < 500 else ("v1" if n < 400 else None)
def views(m, p):
    if p.startswith("youtube"): return int(m.get("viewCount", 0)) if "viewCount" in m else None
    if p == "tiktok": return m.get("views")
    if p == "instagram": return m.get("views")
    if p == "facebook": return m.get("blue_reels_play_count") or m.get("post_impressions_unique")
def at_age(k, t0, hours):
    best = None
    for t, posts in snaps:
        if t >= t0 + dt.timedelta(hours=hours) and k in posts: best = posts[k]; break
    return best
rows = []
for k, v in posted.items():
    if k.startswith("_"): continue
    t0 = dt.datetime.fromisoformat(v.get("scheduled_for") or v["at"])
    if t0 < START: continue
    p = k.split("|")[2]
    if arm(k) is None: continue
    r = {"key": k, "arm": arm(k), "platform": p}
    for h in (24, 72):
        m = at_age(k, t0, h) or {}
        r[f"views_{h}h"] = views(m, p)
        if p == "tiktok":
            r[f"avg_watch_s_{h}h"] = m.get("averageTimeWatched"); r[f"shares_{h}h"] = m.get("shares"); r[f"comments_{h}h"] = m.get("comments")
    rows.append(r)
def agg(arm_, p, f):
    v = [r[f] for r in rows if r["arm"] == arm_ and r["platform"] == p and r.get(f) is not None]
    return {"n": len(v), "median": S.median(v) if v else None, "mean": round(S.mean(v), 1) if v else None}
out = {p: {f: {a: agg(a, p, f) for a in ("v1", "v2")} for f in ("views_24h", "views_72h", "avg_watch_s_72h", "comments_72h", "shares_72h")}
       for p in ("youtube", "tiktok", "instagram", "facebook")}
# قاعدة الكسب (مكتوبة قبل التجربة): v2 يكسب لو وسيط مشاهدات 72 ساعة على يوتيوب وتيك توك ≥ 1.3× v1، ومتوسط المشاهدة على تيك توك ≥ 1.3× v1، وn ≥ 5 بوست لكل منصة.
def win(p, f):
    a, b = out[p][f]["v1"], out[p][f]["v2"]
    if not a["median"] or not b["median"] or b["n"] < 5: return None
    return round(b["median"] / a["median"], 2)
out["verdict"] = {"yt_views_ratio": win("youtube", "views_72h"), "tt_views_ratio": win("tiktok", "views_72h"), "tt_watch_ratio": win("tiktok", "avg_watch_s_72h")}
v = [x for x in out["verdict"].values()]
out["verdict"]["result"] = "مستني بيانات (أقل من 5 بوست v2 لكل منصة)" if None in v else ("v2 كسب" if all(x >= 1.3 for x in v) else "مافيش فرق واضح / v1")
os.makedirs("v2/ab", exist_ok=True); json.dump({"rows": rows, "summary": out}, open("v2/ab/result.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1)[:2500])
