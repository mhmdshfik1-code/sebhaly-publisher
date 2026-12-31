"""«النجاح يتعاد» (قرار محمد 2026-12-15): كل جمعة، ترتيب البوستات بالكود + أعلى 3 وأوطى 3.
  python -m publisher.main winners   ->  state/winners/<date>.json + .md  (+ state/winners/patterns.json)

1) الأرقام: كل بوست اتنشر آخر 14 يوم وعمره 72 ساعة على الأقل، على كل منصة.
   يوتيوب: YouTube Analytics API (views, likes, comments, shares, averageViewPercentage) ← بديل: Data API العام.
   إنستجرام: Graph insights (views, reach, saved, shares, likes, comments, ig_reels_avg_watch_time) ← بديل: like_count/comments_count.
   فيسبوك: video_insights ← بديل: likes/comments/views العامة.
   تيك توك: Buffer (views, reach, reactions, comments, shares, averageTimeWatched).
   أي صلاحية ناقصة بتتكتب في access_steps (خطوة لمحمد) والترتيب بيكمّل بالبديل.
2) النقاط = (مشاركة×3 + حفظ×2 + تعليق×1.5 + لايك×0.5) ÷ المشاهدات × 1000، و× (0.5 + نسبة الإكمال) لو متاحة.
   البوست اللي مشاهداته أقل من 10٪ من متوسط منصته يتشال (عيّنة صغيرة). الحفظ مش متاح = 0 ويتكتب.
3) أول تشغيل أو بيانات قليلة (< 10 بوستات مترتبة أو < 7 أيام نشر): خط أساس بس.
"""
import datetime as dt, json, os, re, statistics, requests
from .common import load_state, load_rows, CAIRO, ROOT

WINDOW, MIN_AGE = dt.timedelta(days=14), dt.timedelta(hours=72)
W = {"shares": 3, "saves": 2, "comments": 1.5, "likes": 0.5}
OUT = os.path.join(ROOT, "state", "winners")

def _n(x):
    try: return None if x is None else float(x)
    except (TypeError, ValueError): return None

def pattern(name):
    """القالب = الكلمة قبل «:» في اسم الريل (مسلسل، محاكمة، لعبة، ترند، مظلة · طلبة 1 ← مظلة، v2 ...)."""
    p = re.split(r"[:،«(]", name or "", 1)[0].strip()
    p = re.sub(r"\s*·.*$", "", p)
    p = re.sub(r"\s+\d+$", "", p)
    return p or "غير معروف"

_dur = {}
def duration(reel):
    """مدة الريل بالثواني من تقرير الفحص في sebhaly-media (qa/reels_NN.json، بند «المدة»)."""
    if reel in _dur: return _dur[reel]
    base, d = os.environ.get("MEDIA_BASE_URL", "").rstrip("/"), None
    try:
        q = requests.get(f"{base}/qa/reels_{int(reel):02d}.json", timeout=30).json()
        d = next(float(c["info"]) for c in q["checks"] if str(c.get("check", "")).startswith("المدة"))
    except Exception: pass
    _dur[reel] = d; return d

# ---------- fetch with fallbacks ----------
def youtube_all(ids, start):
    from . import youtube
    out, notes = {}, []
    tok = youtube.access_token()
    try:  # primary: YouTube Analytics API
        r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60, headers={"Authorization": f"Bearer {tok}"},
            params=dict(ids="channel==MINE", startDate=start, endDate=dt.date.today().isoformat(), dimensions="video",
                        metrics="views,likes,comments,shares,averageViewPercentage,averageViewDuration", filters="video==" + ",".join(ids)))
        if r.status_code >= 400: raise RuntimeError(f"{r.status_code} {r.text[:240]}")
        j = r.json(); cols = [c["name"] for c in j.get("columnHeaders", [])]
        for row in j.get("rows") or []:
            d = dict(zip(cols, row))
            out[d["video"]] = dict(views=d["views"], likes=d["likes"], comments=d["comments"], shares=d["shares"], saves=None,
                                   reach=None, completion=min((d["averageViewPercentage"] or 0) / 100, 1.0), source="YouTube Analytics API")
        # Analytics can lag ~2 days and skips videos with 0 views: fill the rest from the public API
        missing = [i for i in ids if i not in out]
    except Exception as e:
        notes.append(f"YouTube Analytics API وقع ({str(e)[:160]}) ← البديل: الأرقام العامة من Data API")
        missing = ids
    if missing:
        try:
            ys = youtube.stats(missing)
            for i in missing:
                s = ys.get(i) or {}
                out[i] = dict(views=_n(s.get("viewCount")), likes=_n(s.get("likeCount")), comments=_n(s.get("commentCount")),
                              shares=None, saves=None, reach=None, completion=None, source="YouTube Data API (عام)")
        except Exception as e: notes.append(f"YouTube Data API: {str(e)[:160]}")
    return out, notes

def youtube_status(ids):
    """وصول البوست: privacy/upload/rejection لكل فيديو."""
    from . import youtube
    try:
        H, ids, out = {"Authorization": f"Bearer {youtube.access_token()}"}, list(ids), {}
        for n in range(0, len(ids), 50):  # حد videos.list = 50 id
            r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30, headers=H,
                             params=dict(part="status", id=",".join(ids[n:n+50])))
            out.update({i["id"]: i["status"] for i in r.json().get("items", [])})
        return out
    except Exception as e: return {"_error": str(e)[:160]}

def instagram_one(mid):
    from .meta import G
    tok, out = os.environ["FB_PAGE_TOKEN"], {"source": "Instagram insights"}
    r = requests.get(f"{G}/{mid}/insights", timeout=30, params=dict(metric="views,reach,saved,shares,likes,comments,ig_reels_avg_watch_time", access_token=tok))
    if r.status_code < 400:
        d = {m["name"]: (m.get("values") or [{}])[0].get("value") for m in r.json().get("data", [])}
        return dict(views=_n(d.get("views")), reach=_n(d.get("reach")), saves=_n(d.get("saved")), shares=_n(d.get("shares")),
                    likes=_n(d.get("likes")), comments=_n(d.get("comments")), avg_watch_s=(_n(d.get("ig_reels_avg_watch_time")) or 0) / 1000 or None,
                    source="Instagram insights"), None
    err = r.text[:200]
    p = requests.get(f"{G}/{mid}", timeout=30, params=dict(fields="like_count,comments_count,media_product_type", access_token=tok))
    pj = p.json() if p.status_code < 400 else {}
    return dict(views=None, reach=None, saves=None, shares=None, likes=_n(pj.get("like_count")), comments=_n(pj.get("comments_count")),
                source="Instagram عام (من غير مشاهدات)"), "instagram_manage_insights: " + err

def facebook_one(vid):
    from .meta import G
    tok = os.environ["FB_PAGE_TOKEN"]
    r = requests.get(f"{G}/{vid}/video_insights", timeout=30, params=dict(access_token=tok))
    if r.status_code < 400:
        d = {m["name"]: (m.get("values") or [{}])[0].get("value") for m in r.json().get("data", [])}
        views = d.get("blue_reels_play_count") or d.get("fb_reels_total_plays") or d.get("total_video_views")
        react = d.get("post_video_likes_by_reaction_type") or {}
        soc = d.get("post_video_social_actions") or {}
        return dict(views=_n(views), reach=_n(d.get("post_impressions_unique")), likes=_n(sum(react.values()) if isinstance(react, dict) else None),
                    comments=_n(soc.get("COMMENT") if isinstance(soc, dict) else None), shares=_n(soc.get("SHARE") if isinstance(soc, dict) else None),
                    saves=None, avg_watch_s=(_n(d.get("post_video_avg_time_watched")) or 0) / 1000 or None, source="Facebook video_insights"), None
    err = r.text[:200]
    out = dict(views=None, reach=None, saves=None, shares=None, likes=None, comments=None, source="Facebook عام")
    for f, k in (("likes.summary(true).limit(0)", "likes"), ("comments.summary(true).limit(0)", "comments"), ("views", "views")):
        try:
            j = requests.get(f"{G}/{vid}", timeout=30, params=dict(fields=f, access_token=tok)).json()
            out[k] = _n(j.get(k) if k == "views" else (j.get(k) or {}).get("summary", {}).get("total_count"))
        except Exception: pass
    return out, "read_insights: " + err

def tiktok_one(pid):
    from . import buffer
    q = 'query($i:PostId!){ post(input:{id:$i}){ status externalLink metrics { type value } } }'
    try: pp = buffer.gql(q, {"i": pid})["post"]
    except Exception as e: return dict(views=None, source="Buffer", error=str(e)[:160]), None
    m = {x["type"]: x["value"] for x in pp.get("metrics") or []}
    return dict(views=_n(m.get("views")), reach=_n(m.get("reach")), likes=_n(m.get("reactions")), comments=_n(m.get("comments")),
                shares=_n(m.get("shares")), saves=None, avg_watch_s=_n(m.get("averageTimeWatched")), status=pp.get("status"),
                link=pp.get("externalLink"), source="Buffer (TikTok)"), None

# ---------- score ----------
def score(p):
    v = p.get("views") or 0
    if v <= 0: return None
    s = sum((p.get(k) or 0) * w for k, w in W.items()) / v * 1000
    c = p.get("completion")
    return round(s * (0.5 + min(c, 1.0)) if c is not None else s, 2)

def collect(t=None):
    t = t or dt.datetime.now(CAIRO)
    st, names = load_state(), {}
    for r in load_rows(): names.setdefault(r["reel"], r["name"])
    posts, access, notes, seen = [], {}, [], set()
    for k, v in st.items():
        if k.startswith("_"): continue
        when = dt.datetime.fromisoformat(v.get("scheduled_for") or v["at"])
        if not (t - WINDOW <= when <= t - MIN_AGE): continue
        day, hm, plat, reel = k.split("|")
        rid = (v.get("result") or {}).get("id")
        if rid and (plat, rid) not in seen:   # same video can sit under two keys (re-scheduled row)
            seen.add((plat, rid)); posts.append(dict(key=k, platform=plat, reel=reel, id=rid, when=when.isoformat(), name=names.get(reel, ""), pattern=pattern(names.get(reel, ""))))
    yt = [p["id"] for p in posts if p["platform"].startswith("youtube")]
    ys, n = youtube_all(yt, (t - WINDOW - dt.timedelta(days=2)).date().isoformat()) if yt else ({}, [])
    notes += n
    ystat = youtube_status(yt) if yt else {}
    for p in posts:
        pl = p["platform"]
        try:
            if pl.startswith("youtube"): m, need = dict(ys.get(p["id"]) or {"views": None, "source": "YouTube"}), None
            elif pl == "instagram": m, need = instagram_one(p["id"])
            elif pl == "facebook": m, need = facebook_one(p["id"])
            elif pl == "tiktok": m, need = tiktok_one(p["id"])
            else: m, need = {"views": None, "source": "?"}, None
        except Exception as e: m, need = {"views": None, "source": "error", "error": str(e)[:160]}, None
        if need: access.setdefault(pl, need)
        if m.get("completion") is None and m.get("avg_watch_s"):
            d = duration(p["reel"])
            if d: m["completion"] = round(m["avg_watch_s"] / d, 3)
        if pl.startswith("youtube"):
            s = ystat.get(p["id"]) or {}
            m["yt_privacy"], m["yt_upload"] = s.get("privacyStatus"), s.get("uploadStatus")
            if s.get("rejectionReason"): m["yt_rejected"] = s["rejectionReason"]
        p.update(m)
    return posts, access, notes

def reach_checks(posts):
    """«البوستات بتوصل فعلاً؟» قبل أي تحليل: منصة كل مشاهداتها صفر/قليلة بشكل غريب، أو بوست مش public/مرفوض/مش sent."""
    out = []
    for pl in sorted({p["platform"] for p in posts}):
        vs = [p["views"] for p in posts if p["platform"] == pl and p.get("views") is not None]
        if vs and (max(vs) == 0 or statistics.median(vs) < 5):
            out.append(f"{pl}: المشاهدات صفر/قليلة بشكل غريب (وسيط {statistics.median(vs):.0f}) ← افحص التوكن ووضع التطبيق ونوع الحساب قبل التحليل")
    for p in posts:
        if p["platform"].startswith("youtube") and p.get("yt_privacy") not in (None, "public"):
            out.append(f"يوتيوب {p['reel']}: {p.get('yt_privacy')} مش public")
        if p.get("yt_rejected"): out.append(f"يوتيوب {p['reel']}: مرفوض {p['yt_rejected']}")
        if p["platform"] == "tiktok" and p.get("status") not in (None, "sent"):
            out.append(f"تيك توك {p['reel']}: حالة Buffer {p.get('status')}")
    return out

def rank(posts, bad_platforms=()):
    usable = [p for p in posts if p.get("views") and p["platform"] not in bad_platforms]
    avg = {pl: statistics.mean([p["views"] for p in usable if p["platform"] == pl]) for pl in {p["platform"] for p in usable}}
    ranked, dropped = [], []
    for p in usable:
        if p["views"] < 0.10 * avg[p["platform"]]: dropped.append({**p, "why": f"أقل من 10٪ من متوسط {p['platform']} ({avg[p['platform']]:.0f})"}); continue
        p["score"] = score(p); ranked.append(p)
    # المنصات مختلفة في التفاعل وفي توفر الإكمال (بوست من غير إكمال مابيتضربش في 0.5+الإكمال)،
    # فالترتيب بـ «المؤشر النسبي» = نقاط البوست ÷ متوسط نقاط منصته. النقاط الخام بمعادلة محمد زي ما هي.
    for pl in {p["platform"] for p in ranked}:
        m = statistics.mean([p["score"] for p in ranked if p["platform"] == pl])
        for p in ranked:
            if p["platform"] == pl: p["rel"] = round(p["score"] / m, 2) if m else 0.0
    ranked.sort(key=lambda p: (-p["rel"], -p["score"], -p["views"]))
    return ranked, dropped, {k: round(v, 1) for k, v in avg.items()}

def distinct(seq, n):
    seen, out = set(), []
    for p in seq:
        if p["reel"] in seen: continue
        seen.add(p["reel"]); out.append(p)
        if len(out) == n: break
    return out

def update_patterns(date, losers, winners):
    """النمط اللي خسر 3 أسابيع ورا بعض = «مايتعملش تاني»."""
    f = os.path.join(OUT, "patterns.json")
    h = json.load(open(f)) if os.path.exists(f) else {"weeks": [], "stopped": []}
    h["weeks"] = [w for w in h["weeks"] if w["date"] != date] + [{"date": date, "losers": sorted({p["pattern"] for p in losers}),
                                                                   "winners": sorted({p["pattern"] for p in winners})}]
    last3 = h["weeks"][-3:]
    if len(last3) == 3:
        for pat in set.intersection(*[set(w["losers"]) for w in last3]):
            if pat not in h["stopped"] and not any(pat in w["winners"] for w in last3): h["stopped"].append(pat)
    json.dump(h, open(f, "w"), ensure_ascii=False, indent=1)
    return h

def fmt(p):
    c = f"{p['completion']*100:.0f}٪" if p.get("completion") is not None else "مش متاح"
    g = lambda k: "—" if p.get(k) is None else f"{p[k]:.0f}"
    return (f"| {p['reel']} | {p['platform']} | {p['name'][:45]} | {p['pattern']} | {g('views')} | {g('reach')} | {g('saves')} | {g('shares')} | "
            f"{g('comments')} | {g('likes')} | {c} | {p.get('score', '—')} | {p.get('rel', '—')} |")

HEAD = "| ريل | منصة | الاسم | القالب | مشاهدات | ريتش | حفظ | شير | كومنت | لايك | إكمال | النقاط | نسبي |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|"

def run():
    t = dt.datetime.now(CAIRO); date = t.date().isoformat()
    os.makedirs(OUT, exist_ok=True)
    posts, access, notes = collect(t)
    checks = reach_checks(posts)
    bad = {c.split(":")[0] for c in checks if "قليلة بشكل غريب" in c}
    ranked, dropped, avg = rank(posts, bad)
    days = sorted({p["when"][:10] for p in posts})
    baseline = len(ranked) < 10 or len(days) < 7
    top = distinct(ranked, 3)
    bottom = distinct([p for p in reversed(ranked) if p["reel"] not in {w["reel"] for w in top}], 3)
    inter = sum((p.get("shares") or 0) + (p.get("comments") or 0) + (p.get("saves") or 0) for p in ranked)
    if ranked and inter == 0:
        notes.append("الإشارة ضعيفة: 0 شير و0 كومنت و0 حفظ في كل البوستات المترتبة، فالترتيب مبني على اللايكات والإكمال بس (فروق صغيرة ممكن تبقى صدفة)")
    pats = update_patterns(date, [] if baseline else bottom, [] if baseline else top)
    res = dict(at=t.isoformat(), window_days=14, min_age_h=72, posts_in_window=len(posts), publish_days=len(days), ranked=len(ranked),
               baseline_only=baseline, first_real_comparison=None if not baseline else (t + dt.timedelta(days=7)).date().isoformat(),
               platform_avg_views=avg, access_steps=access, notes=notes, reach_checks=checks,
               top3=top, bottom3=bottom, dropped=[{k: d[k] for k in ("key", "views", "why")} for d in dropped], stopped_patterns=pats["stopped"], all=ranked)
    json.dump(res, open(os.path.join(OUT, f"{date}.json"), "w"), ensure_ascii=False, indent=1, default=str)
    md = [f"# النجاح يتعاد — {date}", "",
          f"البوستات في النافذة (آخر 14 يوم، عمرها ≥ 72 ساعة): {len(posts)} · أيام نشر: {len(days)} · اتترتب: {len(ranked)} · اتشال (عيّنة صغيرة): {len(dropped)}",
          f"متوسط المشاهدات لكل منصة: {avg}", ""]
    if baseline: md += [f"**خط أساس بس** (أقل من 10 بوستات أو 7 أيام نشر). أول مقارنة حقيقية: {res['first_real_comparison']}.", ""]
    if access: md += ["## صلاحيات ناقصة (البديل اتستخدم)"] + [f"- {k}: {v[:140]}" for k, v in access.items()] + [""]
    if notes: md += ["## ملاحظات المصادر"] + [f"- {x}" for x in notes] + [""]
    if checks: md += ["## فحص الوصول"] + [f"- {x}" for x in checks] + [""]
    md += ["## أعلى 3 (ريلز مختلفة)", HEAD] + [fmt(p) for p in top] + ["", "## أوطى 3", HEAD] + [fmt(p) for p in bottom]
    md += ["", "## الترتيب كامل", HEAD] + [fmt(p) for p in ranked]
    md += ["", "المعادلة: (شير×3 + حفظ×2 + كومنت×1.5 + لايك×0.5) ÷ المشاهدات × 1000، و× (0.5 + الإكمال) لو متاح. «—» = مش متاح من المصدر واتحسب صفر.",
           "الترتيب بـ «نسبي» = النقاط ÷ متوسط نقاط نفس المنصة (علشان يوتيوب وتيك توك مايتقارنوش خام).",
           "الإكمال: يوتيوب averageViewPercentage، تيك توك/إنستجرام متوسط المشاهدة ÷ مدة الريل (qa/reels_NN.json)."]
    if pats["stopped"]: md += ["", "## مايتعملش تاني (خسر 3 أسابيع ورا بعض)"] + [f"- {x}" for x in pats["stopped"]]
    open(os.path.join(OUT, f"{date}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md)[:6000])
    return res
