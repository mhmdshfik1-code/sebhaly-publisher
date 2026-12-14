"""Distribution audit (v2 step 0, 2026-12-14). READ-ONLY: never posts, edits or deletes anything.
Answers: did every post we think we published really go out, publicly, on each platform, and can we read its stats?
Writes state/audit.json. Run only on the v2 branch via workflow_dispatch (mode=audit)."""
import datetime as dt, json, os, traceback, requests
from .common import load_state, ROOT, CAIRO

def _safe(fn, *a, **k):
    try: return fn(*a, **k)
    except Exception as e: return {"error": f"{type(e).__name__}: {str(e)[:300]}"}

def youtube_audit(st):
    from . import youtube
    tok = youtube.access_token(); H = {"Authorization": f"Bearer {tok}"}
    ids = {v["result"]["id"]: k for k, v in st.items() if not k.startswith("_") and "|youtube" in k and (v.get("result") or {}).get("id")}
    out = {"channel": None, "videos": {}, "uploads_on_channel": None, "analytics": None}
    r = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, timeout=30,
                     params=dict(part="status,statistics,brandingSettings,contentDetails,snippet", mine="true"))
    if r.status_code < 400 and r.json().get("items"):
        c = r.json()["items"][0]; b = c.get("brandingSettings", {}).get("channel", {})
        out["channel"] = {"id": c["id"], "title": c["snippet"].get("title"), "custom_url": c["snippet"].get("customUrl"),
                          "has_description": bool(c["snippet"].get("description")), "has_keywords": bool(b.get("keywords")),
                          "country": c["snippet"].get("country"), "status": c.get("status"), "statistics": c.get("statistics")}
        up = c.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        if up:
            items, page = [], None
            for _ in range(5):
                p = dict(part="contentDetails", playlistId=up, maxResults=50)
                if page: p["pageToken"] = page
                j = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", headers=H, params=p, timeout=30).json()
                items += [i["contentDetails"]["videoId"] for i in j.get("items", [])]
                page = j.get("nextPageToken")
                if not page: break
            out["uploads_on_channel"] = items
            for v in items: ids.setdefault(v, "not_in_our_state")
    else: out["channel"] = {"error": f"{r.status_code} {r.text[:200]}"}
    L = list(ids)
    for i in range(0, len(L), 50):
        j = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=30,
                         params=dict(part="status,contentDetails,statistics,snippet", id=",".join(L[i:i+50]))).json()
        for v in j.get("items", []):
            s = v["status"]
            out["videos"][v["id"]] = {"key": ids[v["id"]], "title": v["snippet"]["title"][:60],
                "published": v["snippet"].get("publishedAt"), "privacy": s.get("privacyStatus"), "upload": s.get("uploadStatus"),
                "rejection": s.get("rejectionReason"), "failure": s.get("failureReason"), "publishAt": s.get("publishAt"),
                "madeForKids": s.get("madeForKids"), "selfDeclaredMadeForKids": s.get("selfDeclaredMadeForKids"),
                "embeddable": s.get("embeddable"), "license": s.get("license"), "synthetic": s.get("containsSyntheticMedia"),
                "duration": v["contentDetails"].get("duration"), "dimension": v["contentDetails"].get("dimension"),
                "region": v["contentDetails"].get("regionRestriction"), "contentRating": v["contentDetails"].get("contentRating"),
                "stats": v.get("statistics")}
        for missing in set(L[i:i+50]) - {v["id"] for v in j.get("items", [])}:
            out["videos"][missing] = {"key": ids[missing], "error": "not returned (deleted or not ours)"}
    # retention / subscribers gained need the yt-analytics.readonly scope: record whether the token has it
    a = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=30, params=dict(
        ids="channel==MINE", startDate="2026-11-29", endDate=dt.date.today().isoformat(),
        metrics="views,estimatedMinutesWatched,averageViewPercentage,subscribersGained", dimensions="video", sort="-views", maxResults=50))
    out["analytics"] = a.json() if a.status_code < 400 else {"error": f"{a.status_code} {a.text[:250]}"}
    ti = requests.get("https://oauth2.googleapis.com/tokeninfo", params=dict(access_token=tok), timeout=30)
    out["token_scopes"] = ti.json().get("scope") if ti.status_code < 400 else f"tokeninfo {ti.status_code}"
    return out

def meta_audit(st):
    from . import meta
    G, tok = meta.G, os.environ["FB_PAGE_TOKEN"]; i = meta.ids()
    get = lambda path, **p: meta._ok(requests.get(f"{G}/{path}", params=dict(access_token=tok, **p), timeout=30))
    out = {"page": _safe(get, i["page"], fields="name,followers_count,fan_count,is_published,link,about,category,website"),
           "permissions": _safe(get, "me/permissions"),
           "debug_token": _safe(get, "debug_token", input_token=tok),
           "ig": _safe(get, i["ig"], fields="username,followers_count,media_count,biography,website,name") if i["ig"] else None,
           "fb_posts": {}, "ig_posts": {}}
    for k, v in st.items():
        if k.startswith("_"): continue
        rid = (v.get("result") or {}).get("id")
        if not rid: continue
        if "|facebook|" in k: out["fb_posts"][k] = _safe(get, rid, fields="status,permalink_url,published,created_time,length,description")
        elif "|instagram|" in k: out["ig_posts"][k] = _safe(get, rid, fields="permalink,media_product_type,media_type,timestamp,like_count,comments_count,is_shared_to_feed")
    for d in out["fb_posts"].values():
        if isinstance(d, dict) and "description" in d: d["description"] = d["description"][:40]
    out["fb_reels_on_page"] = _safe(get, f"{i['page']}/video_reels", fields="id,created_time,permalink_url,status", limit=100)
    out["ig_media_on_account"] = _safe(get, f"{i['ig']}/media", fields="id,timestamp,media_product_type,permalink", limit=100) if i["ig"] else None
    return out

def buffer_audit(st):
    from . import buffer
    out = {"schema": None, "posts": {}}
    q = '{ m: __type(name:"PostMetric"){ fields { name type { name kind ofType { name } } } } m2: __type(name:"PostMetrics"){ fields { name } } __type(name:"Post"){ fields { name type { name kind ofType { name kind ofType { name } } } } } q: __type(name:"Query"){ fields { name args { name } } } }'
    sch = _safe(buffer.gql, q); out["schema"] = sch
    post_fields = {f["name"] for f in ((sch.get("__type") or {}).get("fields") or [])} if "error" not in sch else set()
    want = [f for f in ["id", "status", "dueAt", "sentAt", "error", "externalLink", "text"] if f in post_fields] or ["id", "status"]
    sel = " ".join(w if w != "error" else "error { message }" for w in want if w != "text") + " metricsUpdatedAt metrics { type value }"
    for k, v in st.items():
        if k.startswith("_") or "|tiktok|" not in k: continue
        pid = (v.get("result") or {}).get("id")
        if not pid: continue
        r = _safe(buffer.gql, f'query($i:PostId!){{ post(input:{{id:$i}}){{ {sel} }} }}', {"i": pid})
        if "error" in r and "PostId" in r["error"]:
            r = _safe(buffer.gql, f'query($i:String!){{ post(input:{{id:$i}}){{ {sel} }} }}', {"i": pid})
        if isinstance(r, dict) and r.get("post", {}).get("externalLink"):  # oEmbed answers only for PUBLIC TikTok videos
            try:
                o = requests.get("https://www.tiktok.com/oembed", params=dict(url=r["post"]["externalLink"].split("?")[0]), timeout=30)
                r["post"]["oembed_status"] = o.status_code; r["post"]["oembed_body"] = o.text[:120]
            except Exception as e: r["post"]["oembed_public"] = f"error {type(e).__name__}"
        out["posts"][k] = r
    # metrics: try the shapes the schema allows; record raw errors so the fix is one step
    some = [v["post"]["id"] for v in out["posts"].values() if isinstance(v, dict) and v.get("post", {}).get("status") == "sent"][:3]
    out["metrics_try"] = {}
    for sel2 in ("metrics { name value }", "metrics { type value }", "metrics { __typename }", "metrics"):
        if not some: break
        out["metrics_try"][sel2] = _safe(buffer.gql, f'query($i:PostId!){{ post(input:{{id:$i}}){{ id metricsUpdatedAt {sel2} }} }}', {"i": some[0]})
    return out

def audit():
    st = load_state()
    out = {"at": dt.datetime.now(CAIRO).isoformat()}
    for name, fn in (("youtube", youtube_audit), ("meta", meta_audit), ("buffer", buffer_audit)):
        try: out[name] = fn(st)
        except Exception as e: out[name] = {"error": f"{type(e).__name__}: {str(e)[:300]}"}; traceback.print_exc()
    p = os.path.join(ROOT, "state", "audit.json")
    json.dump(out, open(p, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False)[:4000])
