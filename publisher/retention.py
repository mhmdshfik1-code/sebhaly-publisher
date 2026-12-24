"""المحلل (الفريق v3): الاحتفاظ بالثانية مش بالمتوسط -> state/v3/retention.json + .md
يوتيوب: YouTube Analytics API، فيديو واحد في كل طلب (audienceWatchRatio, relativeRetentionPerformance × elapsedVideoTimeRatio).
  لكل فيديو: خسرنا كام في أول 3 ث، وأكبر وقعة بعدهم عند أنهي ثانية، والجملة اللي كانت شغالة (v3/timelines.json).
تيك توك (مافيهوش منحنى): متوسط ثواني المشاهدة ← الجملة اللي عند الثانية دي.
لو يوتيوب مقفول بيكمّل بتيك توك ويكتب السبب. الحكم على البوستات اللي عمرها ≥ 72 ساعة بس."""
import datetime as dt, json, os, statistics as S, requests
from .common import ROOT, CAIRO, load_state
OUT = os.path.join(ROOT, "state", "v3")

def said(T, reel, sec):
    c = [x for x in (T.get(str(reel)) or {}).get("cues", []) if x[0] <= sec + 1e-6]
    return c[-1][1] if c else None

def curve_facts(points, dur):
    """points = [(نسبة من الفيديو, audienceWatchRatio)] -> الخسارة في أول 3 ث وأكبر وقعة بعدها."""
    p = sorted(points)
    if len(p) < 3 or not dur: return None
    start, at3 = p[0][1], min(p, key=lambda x: abs(x[0] * dur - 3))[1]
    drops = [(a[1] - b[1], b[0] * dur) for a, b in zip(p, p[1:]) if b[0] * dur > 3]
    big = max(drops) if drops else (0, None)
    return dict(start=round(start, 3), at_3s=round(at3, 3), lost_3s_pct=round((1 - at3 / start) * 100, 1) if start else None,
                biggest_drop=round(big[0], 3), biggest_drop_s=None if big[1] is None else round(big[1], 1))

def youtube_curve(tok, vid, start):
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60, headers={"Authorization": f"Bearer {tok}"}, params=dict(
        ids="channel==MINE", startDate=start, endDate=dt.date.today().isoformat(), metrics="audienceWatchRatio,relativeRetentionPerformance",
        dimensions="elapsedVideoTimeRatio", filters=f"video=={vid}"))
    if r.status_code >= 400: raise PermissionError(f"{r.status_code} {r.json().get('error', {}).get('message', '')[:160]}")
    return [(x[0], x[1]) for x in r.json().get("rows") or []]

def run():
    from .winners import tiktok_one
    t, st = dt.datetime.now(CAIRO), load_state()
    T = json.load(open(os.path.join(ROOT, "v3", "timelines.json"), encoding="utf-8"))
    rows = [(k.split("|"), v, dt.datetime.fromisoformat(v.get("scheduled_for") or v["at"])) for k, v in st.items() if not k.startswith("_") and (v.get("result") or {}).get("id")]
    rows = [r for r in rows if dt.timedelta(hours=72) <= t - r[2] <= dt.timedelta(days=14)]
    out, yt_err = {"at": t.isoformat(), "youtube": [], "tiktok": []}, None
    yt = [r for r in rows if r[0][2] == "youtube"]
    if yt:
        from . import youtube
        try:
            tok = youtube.access_token()
            for (_, _, _, reel), v, w in yt:
                f = curve_facts(youtube_curve(tok, v["result"]["id"], w.date().isoformat()), (T.get(reel) or {}).get("duration"))
                if f: out["youtube"].append(dict(reel=reel, **f, said=said(T, reel, f["biggest_drop_s"] or 0), said_3s=said(T, reel, 3)))
        except Exception as e: yt_err = str(e)[:200]
    out["youtube_error"] = yt_err
    for (_, _, p, reel), v, w in rows:
        if p != "tiktok": continue
        m, _ = tiktok_one(v["result"]["id"]); a = m.get("avg_watch_s")
        if not a: continue
        e = T.get(reel) or {}
        out["tiktok"].append(dict(reel=reel, when=w.date().isoformat(), views=m.get("views"), avg_s=a, said=said(T, reel, a), narrator_at=e.get("narrator_at"),
                                  narrator_heard=None if e.get("narrator_at") is None else a >= e["narrator_at"]))
    tk = out["tiktok"]
    out["tiktok_median_avg_s"] = round(S.median(x["avg_s"] for x in tk), 2) if tk else None
    na = [x for x in tk if x["narrator_at"] is not None]
    out["narrator_never_heard"] = f"{sum(not x['narrator_heard'] for x in na)} من {len(na)}" if na else None
    os.makedirs(OUT, exist_ok=True); json.dump(out, open(os.path.join(OUT, "retention.json"), "w"), ensure_ascii=False, indent=1)
    md = [f"# المحلل {t.date()}: بالثانية", "", f"تيك توك: وسيط متوسط المشاهدة **{out['tiktok_median_avg_s']} ث** ({len(tk)} ريل، عمرهم 3–14 يوم). ريلز الراوي اللي المتوسط ماوصلش لصوته: {out['narrator_never_heard']}.",
          f"يوتيوب: {'مقفول: ' + yt_err if yt_err else str(len(out['youtube'])) + ' فيديو بمنحنى'}", "", "| ريل | المشاهدات | متوسط ث | اللي كان على الشاشة | أول كلمة للراوي |", "|---|---|---|---|---|"]
    md += [f"| {x['reel']} | {x['views']:.0f} | {x['avg_s']} | {x['said'] or '—'} | {x['narrator_at'] or 'مافيش صوت'} |" for x in sorted(tk, key=lambda x: -x["avg_s"])]
    if out["youtube"]: md += ["", "| ريل يوتيوب | خسارة أول 3 ث | أكبر وقعة بعدها | الجملة ساعتها |", "|---|---|---|---|"] + [f"| {x['reel']} | {x['lost_3s_pct']}٪ | {x['biggest_drop_s']} ث | {x['said'] or '—'} |" for x in out["youtube"]]
    open(os.path.join(OUT, "retention.md"), "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md))
