import os, time, requests
G = "https://graph.facebook.com/" + os.environ.get("META_GRAPH_VERSION", "v24.0")

def _ok(r):
    if r.status_code >= 400: raise RuntimeError(f"Meta {r.status_code}: {r.text[:500]}")
    return r.json()

_ids = {}
def ids():
    """Page id and Instagram id come from the page token itself; FB_PAGE_ID/IG_USER_ID secrets are optional."""
    if not _ids:
        tok = os.environ["FB_PAGE_TOKEN"]
        page = os.environ.get("FB_PAGE_ID") or _ok(requests.get(f"{G}/me", params=dict(fields="id,name", access_token=tok), timeout=30))["id"]
        ig = os.environ.get("IG_USER_ID") or (_ok(requests.get(f"{G}/{page}", params=dict(
            fields="instagram_business_account", access_token=tok), timeout=30)).get("instagram_business_account") or {}).get("id")
        _ids.update(page=page, ig=ig)
    return _ids

def check():
    tok = os.environ["FB_PAGE_TOKEN"]; i = ids()
    page = _ok(requests.get(f"{G}/{i['page']}", params=dict(fields="name,followers_count", access_token=tok), timeout=30))
    ig = _ok(requests.get(f"{G}/{i['ig']}", params=dict(fields="username,followers_count", access_token=tok), timeout=30)) if i["ig"] else {}
    dbg = _ok(requests.get(f"{G}/debug_token", params=dict(input_token=tok, access_token=tok), timeout=30)).get("data", {})
    return {"page": page.get("name"), "page_followers": page.get("followers_count"), "ig": ig.get("username"),
            "ig_followers": ig.get("followers_count"), "token_type": dbg.get("type"), "expires_at": dbg.get("expires_at"), "app_id": dbg.get("app_id")}

def delete_video(video_id):
    # removes one page video (only after Mohamed's explicit OK)
    tok = os.environ["FB_PAGE_TOKEN"]
    return _ok(requests.delete(f"{G}/{video_id}", params=dict(access_token=tok), timeout=60))

def facebook_reel(url, caption, scheduled_unix=None, published=True):
    # Page video via file_url; scheduled_publish_time makes Facebook post it at the slot
    page, tok = ids()["page"], os.environ["FB_PAGE_TOKEN"]
    data = dict(file_url=url, description=caption, access_token=tok)
    if scheduled_unix: data.update(published="false", scheduled_publish_time=str(scheduled_unix))
    elif not published: data.update(published="false")
    return _ok(requests.post(f"{G}/{page}/videos", data=data, timeout=300))

def facebook_reel_native(path, caption, title="", scheduled_unix=None, draft=False):
    """Real Facebook Reel (Reels tab/feed), not a plain page video: /videos uploads get far less reach.
    https://developers.facebook.com/documentation/video-api/guides/reels-publishing (read 2026-11-30):
    start -> upload bytes to rupload -> finish (PUBLISHED or SCHEDULED: >10 min and <29 days ahead).
    is_ai_generated=true = Facebook's own AI label (our disclosure rule)."""
    page, tok = ids()["page"], os.environ["FB_PAGE_TOKEN"]
    st = _ok(requests.post(f"{G}/{page}/video_reels", data=dict(upload_phase="start", access_token=tok), timeout=60))
    vid, size = st["video_id"], os.path.getsize(path)
    with open(path, "rb") as f:  # bytes, not file_url: raw.githubusercontent robots.txt is not guaranteed for facebookexternalhit
        up = requests.post(st.get("upload_url") or f"https://rupload.facebook.com/video-upload/{G.rsplit('/',1)[1]}/{vid}",
                           data=f, timeout=600, headers={"Authorization": f"OAuth {tok}", "offset": "0",
                           "file_size": str(size), "Content-Type": "application/octet-stream"})
    _ok(up)
    fin = dict(video_id=vid, upload_phase="finish", description=caption, is_ai_generated="true", access_token=tok)
    if title: fin["title"] = title[:100]
    if draft: fin["video_state"] = "DRAFT"   # test: not public
    elif scheduled_unix: fin.update(video_state="SCHEDULED", scheduled_publish_time=str(scheduled_unix))
    else: fin["video_state"] = "PUBLISHED"
    res = _ok(requests.post(f"{G}/{page}/video_reels", data=fin, timeout=120))
    if not res.get("success"): raise RuntimeError(f"FB reel finish failed: {res}")
    return {"id": vid, "type": "reel", "state": fin["video_state"]}

def video_status(video_id):
    return _ok(requests.get(f"{G}/{video_id}", params=dict(fields="status,permalink_url", access_token=os.environ["FB_PAGE_TOKEN"]), timeout=30))

def stats_fb(video_id):
    tok = os.environ["FB_PAGE_TOKEN"]
    try:  # reels: blue_reels_play_count / post_impressions_unique; plain videos: total_video_views
        d = _ok(requests.get(f"{G}/{video_id}/video_insights", params=dict(access_token=tok), timeout=30)).get("data", [])
        return {m["name"]: (m.get("values") or [{}])[0].get("value") for m in d}
    except Exception as e: return {"error": str(e)[:200]}

def stats_ig(media_id):
    tok = os.environ["FB_PAGE_TOKEN"]
    out = {}
    try: out.update(_ok(requests.get(f"{G}/{media_id}", params=dict(fields="like_count,comments_count", access_token=tok), timeout=30)))
    except Exception as e: out["error"] = str(e)[:200]
    try:
        d = _ok(requests.get(f"{G}/{media_id}/insights", params=dict(metric="views,reach,saved,shares,ig_reels_avg_watch_time", access_token=tok), timeout=30)).get("data", [])
        out.update({m["name"]: (m.get("values") or [{}])[0].get("value") for m in d})
    except Exception as e: out["insights_error"] = str(e)[:200]
    return out

def instagram_reel(url, caption):
    # https://developers.facebook.com/docs/instagram-platform/content-publishing
    ig, tok = ids()["ig"], os.environ["FB_PAGE_TOKEN"]
    c = _ok(requests.post(f"{G}/{ig}/media", data=dict(media_type="REELS", video_url=url,
            caption=caption, share_to_feed="true", access_token=tok), timeout=120))
    for _ in range(60):  # wait for Instagram to process the video (max ~10 min)
        s = _ok(requests.get(f"{G}/{c['id']}", params=dict(fields="status_code", access_token=tok), timeout=30))
        if s.get("status_code") == "FINISHED": break
        if s.get("status_code") == "ERROR": raise RuntimeError(f"IG processing error {c['id']}")
        time.sleep(10)
    else: raise RuntimeError("IG processing timeout")
    return _ok(requests.post(f"{G}/{ig}/media_publish", data=dict(creation_id=c["id"], access_token=tok), timeout=60))

def set_about(text):
    """وصف الصفحة (Page about). اسم الصفحة مابيتغيرش بالـ API: يدوي من محمد."""
    page, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
    r = requests.post(f"{G}/{page}", data=dict(about=text, access_token=tok), timeout=60)
    try: body = r.json()
    except Exception: body = r.text[:300]
    if isinstance(body, dict) and "error" in body: body = {"error": {k: body["error"].get(k) for k in ("message", "code", "type")}}
    return r.status_code, body
