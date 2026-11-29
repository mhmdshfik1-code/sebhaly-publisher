import os, time, requests
G = "https://graph.facebook.com/" + os.environ.get("META_GRAPH_VERSION", "v24.0")

def _ok(r):
    if r.status_code >= 400: raise RuntimeError(f"Meta {r.status_code}: {r.text[:500]}")
    return r.json()

def facebook_reel(url, caption, scheduled_unix=None, published=True):
    # Page video via file_url; scheduled_publish_time makes Facebook post it at the slot
    page, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
    data = dict(file_url=url, description=caption, access_token=tok)
    if scheduled_unix: data.update(published="false", scheduled_publish_time=str(scheduled_unix))
    elif not published: data.update(published="false")
    return _ok(requests.post(f"{G}/{page}/videos", data=data, timeout=300))

def instagram_reel(url, caption):
    # https://developers.facebook.com/docs/instagram-platform/content-publishing
    ig, tok = os.environ["IG_USER_ID"], os.environ["FB_PAGE_TOKEN"]
    c = _ok(requests.post(f"{G}/{ig}/media", data=dict(media_type="REELS", video_url=url,
            caption=caption, share_to_feed="true", access_token=tok), timeout=120))
    for _ in range(60):  # wait for Instagram to process the video (max ~10 min)
        s = _ok(requests.get(f"{G}/{c['id']}", params=dict(fields="status_code", access_token=tok), timeout=30))
        if s.get("status_code") == "FINISHED": break
        if s.get("status_code") == "ERROR": raise RuntimeError(f"IG processing error {c['id']}")
        time.sleep(10)
    else: raise RuntimeError("IG processing timeout")
    return _ok(requests.post(f"{G}/{ig}/media_publish", data=dict(creation_id=c["id"], access_token=tok), timeout=60))
