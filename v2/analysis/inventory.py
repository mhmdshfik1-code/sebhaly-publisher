"""v2 inventory numbers from state/audit.json (YouTube Data API + Buffer TikTok metrics). Run: python3 v2/analysis/inventory.py"""
import json, re, statistics as S, datetime as dt, csv, collections
A = json.load(open("state/audit.json"))
def secs(d):
    m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", d or ""); return int(m.group(1) or 0)*60 + int(m.group(2) or 0) if m else None
rows = {}
for r in csv.DictReader(open("content/schedule.csv", encoding="utf-8-sig")): rows[r["رقم_الريل"]] = r["الريل"]
def fmt(reel, title):
    t = (rows.get(reel, "") + " " + title)
    for k, f in [("عُمَر بيتعلم", "عمر بيتعلم AI"), ("مسلسل", "مسلسل عمر"), ("عُمَر", "مسلسل عمر"), ("قبل وبعد", "قبل وبعد"), ("محاكمة", "محاكمة"),
                 ("لعبة", "لعبة/اختيار"), ("أ ولا ب", "لعبة/اختيار"), ("هيترفض", "لعبة/اختيار"), ("نصيحة", "نصيحة"), ("قناة", "قناتك جاهزة"), ("مشروع تخرج", "ترند"), ("ترند", "ترند"), ("رد على كومنت", "رد على كومنت")]:
        if k in t: return f
    return "تاني"
now = dt.datetime.fromisoformat(A["at"])
yt = []
for vid, v in A["youtube"]["videos"].items():
    if v.get("privacy") != "public" or not v.get("published"): continue
    reel = v["key"].split("|")[3] if "|" in v["key"] else "?"
    age_h = (now - dt.datetime.fromisoformat(v["published"].replace("Z", "+00:00"))).total_seconds()/3600
    s = v.get("stats") or {}
    yt.append(dict(vid=vid, reel=reel, fmt=fmt(reel, v["title"]), views=int(s.get("viewCount", 0)), likes=int(s.get("likeCount", 0)),
                   comments=int(s.get("commentCount", 0)), dur=secs(v.get("duration")), age_h=round(age_h)))
tt = []
for k, v in A["buffer"]["posts"].items():
    p = v.get("post") or {}
    if p.get("status") != "sent": continue
    m = {x["type"]: x["value"] for x in p.get("metrics") or []}
    reel = k.split("|")[3]
    tt.append(dict(key=k, reel=reel, fmt=fmt(reel, ""), **m))
def summ(name, xs, f):
    v = [f(x) for x in xs if f(x) is not None]
    return f"{name}: n={len(v)} total={round(sum(v),1)} mean={round(S.mean(v),1) if v else None} median={round(S.median(v),1) if v else None}"
out = {}
print("== YouTube Shorts (public) =="); print(summ("views", yt, lambda x: x["views"]))
print(summ("likes", yt, lambda x: x["likes"])); print(summ("comments", yt, lambda x: x["comments"]))
print("channel subs:", A["youtube"]["channel"]["statistics"]["subscriberCount"], "channel views:", A["youtube"]["channel"]["statistics"]["viewCount"])
print("like rate % =", round(100*sum(x["likes"] for x in yt)/max(1, sum(x["views"] for x in yt)), 2))
top = sorted(yt, key=lambda x: -x["views"]); print("top3:", [(x["reel"], x["fmt"], x["views"]) for x in top[:3]]); print("bottom3:", [(x["reel"], x["fmt"], x["views"]) for x in top[-3:]])
g = collections.defaultdict(list)
for x in yt: g[x["fmt"]].append(x["views"])
print("by format (YT median views):", {k: (len(v), S.median(v)) for k, v in sorted(g.items(), key=lambda kv: -S.median(kv[1]))})
print("\n== TikTok (Buffer metrics) ==")
for f in ("views", "averageTimeWatched", "reactions", "comments", "shares", "reach"):
    print(summ(f, tt, lambda x, f=f: x.get(f)))
dur = {x["reel"]: x["dur"] for x in yt}
wr = [100*x["averageTimeWatched"]/dur[x["reel"]] for x in tt if x.get("averageTimeWatched") is not None and dur.get(x["reel"])]
print("avg watch % of length: mean", round(S.mean(wr), 1) if wr else None, "median", round(S.median(wr), 1) if wr else None, "n", len(wr))
gt = collections.defaultdict(list)
for x in tt:
    if x.get("views") is not None: gt[x["fmt"]].append(x["views"])
print("by format (TT median views):", {k: (len(v), S.median(v)) for k, v in sorted(gt.items(), key=lambda kv: -S.median(kv[1]))})
tv = sum(x.get("views", 0) or 0 for x in tt); yv = sum(x["views"] for x in yt)
eng = sum((x.get("reactions") or 0) + (x.get("comments") or 0) + (x.get("shares") or 0) for x in tt) + sum(x["likes"] + x["comments"] for x in yt)
print("\n== Funnel ==\nviews YT+TT:", yv + tv, " engagements:", eng, " rate %:", round(100*eng/max(1, yv+tv), 2))
print("followers: YT 0, FB", A["meta"]["page"].get("followers_count"), "IG", A["meta"]["ig"].get("followers_count"), " messages/orders: 0 (no DM inbox read; قايمة الانتظار 0)")
json.dump(dict(yt=yt, tt=tt), open("v2/analysis/inventory_data.json", "w"), ensure_ascii=False, indent=1)
