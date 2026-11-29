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
