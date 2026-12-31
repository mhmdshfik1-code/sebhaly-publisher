"""الكشّاف (الفريق v3، محمد 2026-12-24): كل خميس، قراية بس من YouTube Data API.
  python -m publisher.main scout            -> state/v3/scout/<date>.json + .md
  python -m publisher.main scout_discover   -> state/v3/scout/candidates.json (مرشحين للقايمة، بيتشغل لما نحب نغيّر قناة)
المضاعف = مشاهدات الفيديو ÷ وسيط آخر 20 فيديو لنفس القناة. ممنوع الترتيب بالمشاهدات الخام.
قناة أقل من 8 فيديوهات بتتشال. فيديو عمره أقل من 72 ساعة بيتحسب في الوسيط بس مابيدخلش الترتيب (أرقامه لسه بتطلع)."""
import datetime as dt, json, os, re, statistics, requests
from .common import ROOT, CAIRO
API = "https://www.googleapis.com/youtube/v3/"
OUT = os.path.join(ROOT, "state", "v3", "scout")
CFG = os.path.join(ROOT, "v3", "scout_channels.json")
MIN_VIDEOS, LAST, MIN_X, MIN_AGE_H = 8, 20, 3.0, 72

_tok = None
def get(path, **p):
    global _tok
    if _tok is None:
        from . import youtube; _tok = youtube.access_token()
    r = requests.get(API + path, params=p, headers={"Authorization": f"Bearer {_tok}"}, timeout=40)
    if r.status_code >= 400: raise RuntimeError(f"YouTube {path} {r.status_code}: {r.text[:200]}")
    return r.json()

def secs(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s

def channel(ref):
    """ref = @handle أو UC…"""
    j = get("channels", part="snippet,statistics,contentDetails", **({"id": ref} if ref.startswith("UC") else {"forHandle": ref}))
    return (j.get("items") or [None])[0]

def last_videos(ch, n=LAST):
    pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId=pl, maxResults=n).get("items", [])]
    if not ids: return []
    out = []
    for v in get("videos", part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", []):
        if "viewCount" not in v["statistics"] or v["snippet"].get("liveBroadcastContent") != "none": continue
        out.append(dict(id=v["id"], title=v["snippet"]["title"], published=v["snippet"]["publishedAt"], views=int(v["statistics"]["viewCount"]),
                        likes=int(v["statistics"].get("likeCount", 0)), comments=int(v["statistics"].get("commentCount", 0)),
                        sec=secs(v["contentDetails"]["duration"]), desc=v["snippet"].get("description", "")[:300]))
    return out

def multiples(videos, now):
    """يرجّع (الوسيط، الفيديوهات ومعاها المضاعف). None لو القناة أقل من 8 فيديوهات."""
    if len(videos) < MIN_VIDEOS: return None, []
    med = statistics.median(v["views"] for v in videos)
    if med <= 0: return None, []
    for v in videos:
        v["x"] = round(v["views"] / med, 2)
        v["age_h"] = round((now - dt.datetime.fromisoformat(v["published"].replace("Z", "+00:00"))).total_seconds() / 3600)
    return med, videos

def top(channels, n=5):
    pool = [dict(v, channel=c["title"], median=c["median"]) for c in channels for v in c["videos"] if v["x"] >= MIN_X and v["age_h"] >= MIN_AGE_H]
    return sorted(pool, key=lambda v: -v["x"])[:n], len(pool)

def run():
    now, refs, chans, dropped = dt.datetime.now(dt.timezone.utc), json.load(open(CFG, encoding="utf-8"))["channels"], [], []
    for r in refs:
        try:
            c = channel(r["ref"])
            if not c: dropped.append({**r, "why": "القناة مش موجودة بالاسم ده"}); continue
            med, vs = multiples(last_videos(c), now)
            if med is None: dropped.append({**r, "why": f"أقل من {MIN_VIDEOS} فيديوهات أو وسيط صفر"}); continue
            chans.append(dict(ref=r["ref"], lang=r.get("lang"), title=c["snippet"]["title"], subs=c["statistics"].get("subscriberCount"), median=med, n=len(vs), videos=vs))
        except Exception as e: dropped.append({**r, "why": str(e)[:200]})
    best, over = top(chans)
    date = now.astimezone(CAIRO).date().isoformat(); os.makedirs(OUT, exist_ok=True)
    json.dump(dict(date=date, channels=chans, dropped=dropped, top=best, over_min=over), open(os.path.join(OUT, f"{date}.json"), "w"), ensure_ascii=False, indent=1)
    md = [f"# الكشّاف {date}: أرقام خام (التحليل في v3/كشاف/)", "", "| القناة | آخر فيديوهات | وسيط المشاهدات |", "|---|---|---|"]
    md += [f"| {c['title']} | {c['n']} | {c['median']:,.0f} |" for c in chans]
    md += ["", f"فيديوهات ≥ {MIN_X:g}×: {over}", "", "| المضاعف | العنوان | القناة | المشاهدات | ث | اللينك |", "|---|---|---|---|---|---|"]
    md += [f"| {v['x']}× | {v['title'].replace('|', '/')} | {v['channel']} | {v['views']:,} | {v['sec']} | https://youtu.be/{v['id']} |" for v in best]
    if dropped: md += ["", "اتشالت: " + "، ".join(f"{d['ref']} ({d['why']})" for d in dropped)]
    open(os.path.join(OUT, f"{date}.md"), "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md))

def discover():
    cfg, seen = json.load(open(CFG, encoding="utf-8")), {}
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for q in cfg["queries"]:
        try: items = get("search", part="snippet", type="video", videoDuration="short", maxResults=25, publishedAfter=after, order="viewCount",
                         q=q["q"], relevanceLanguage=q["lang"], regionCode=q["region"]).get("items", [])
        except Exception as e: print(q["q"], e); continue
        for i in items: seen.setdefault(i["snippet"]["channelId"], dict(lang=q["lang"], q=q["q"], hits=[]))["hits"].append(i["snippet"]["title"])
    out, ids = [], list(seen)
    for a in range(0, len(ids), 50):
        for c in get("channels", part="snippet,statistics", id=",".join(ids[a:a + 50]), maxResults=50).get("items", []):
            s = seen[c["id"]]
            out.append(dict(id=c["id"], handle=c["snippet"].get("customUrl"), title=c["snippet"]["title"], about=c["snippet"].get("description", "")[:160], country=c["snippet"].get("country"),
                            subs=c["statistics"].get("subscriberCount"), videos=c["statistics"].get("videoCount"), lang=s["lang"], q=s["q"], hits=s["hits"][:4]))
    for h in cfg.get("handles_to_check", []):
        try:
            c = channel(h); out.append(dict(handle=h, found=bool(c), **(dict(id=c["id"], title=c["snippet"]["title"], subs=c["statistics"].get("subscriberCount"), videos=c["statistics"].get("videoCount"), about=c["snippet"].get("description", "")[:160]) if c else {})))
        except Exception as e: out.append(dict(handle=h, error=str(e)[:160]))
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, "candidates.json"), "w"), ensure_ascii=False, indent=1); print(len(out), "candidates")
