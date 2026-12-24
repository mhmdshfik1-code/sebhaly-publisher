"""الأرقام الأربعة بتاعة «الفريق v3» لصفحة الحالة: قبل (أقل من 30/12) وبعد. python3 v3/metrics.py"""
import json, os, statistics as S, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L = lambda n: json.load(open(os.path.join(ROOT, "state", n), encoding="utf-8"))
CUT = "2026-12-30"; st, po, fo = L("stats.json"), L("posted.json"), L("followers.json"); now = dt.datetime.fromisoformat(st["at"])
def side(after):
    tk, com, reels = [], 0, set()
    for k, v in st["posts"].items():
        w = dt.datetime.fromisoformat(po[k].get("scheduled_for") or po[k]["at"]); age = now - w
        if (w.date().isoformat() >= CUT) != after or age < dt.timedelta(0): continue
        reels.add(k.split("|")[3]); com += int(v.get("comments") or v.get("commentCount") or v.get("comments_count") or 0)
        if "|tiktok|" in k and v.get("averageTimeWatched") and age >= dt.timedelta(hours=72) and (after or age <= dt.timedelta(days=14)): tk.append(v["averageTimeWatched"])
    return dict(reels=len(reels), tiktok_n=len(tk), avg_watch_s=round(S.median(tk), 2) if tk else None, comments=com)
b, a = side(False), side(True); fol = sum(v["value"] for k, v in fo.items() if k != "at" and v["value"] is not None)
print(json.dumps(dict(at=st["at"], before=b, after=a, followers_known=fol, followers_per_10_reels_total=round(fol / (b["reels"] + a["reels"]) * 10, 1)), ensure_ascii=False, indent=1))
