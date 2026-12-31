import os, json, requests
TOKEN_URL = "https://oauth2.googleapis.com/token"
# https://developers.google.com/youtube/v3/docs/videos/insert (resumable upload)
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"

def access_token():
    r = requests.post(TOKEN_URL, data=dict(client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"], refresh_token=os.environ["YT_REFRESH_TOKEN"],
        grant_type="refresh_token"), timeout=30)
    r.raise_for_status(); return r.json()["access_token"]

TAGS = ["سيبهالي", "كوميديا مصرية", "Shorts"]

def tags(description):
    """وسوم الفيديو من هاشتاجات كابشنه (قبل 2026-12-25 كانت وسوم CV ثابتة حتى على ريلز ماما والغسالة)."""
    import re
    return list(dict.fromkeys(TAGS + [h.replace("_", " ") for h in re.findall(r"#([\w\u0600-\u06FF]+)", description)]))[:15]

def stats(ids):
    """views/likes/comments for our own videos (videos.list; needs a read scope on the token — best effort)."""
    # videos.list بياخد 50 id بالكتير؛ 51+ بيرجع 400 «invalid filter parameter» (حصل 2026-12-29 عند 52 فيديو)
    tok, out, ids = access_token(), {}, list(ids)
    for n in range(0, len(ids), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", params=dict(part="statistics", id=",".join(ids[n:n+50])),
                         headers={"Authorization": f"Bearer {tok}"}, timeout=30)
        if r.status_code >= 400: return {"error": f"{r.status_code} {r.text[:200]}"}
        out.update({i["id"]: i["statistics"] for i in r.json().get("items", [])})
    return out

def followers(handle="@sebhalyeg"):
    """subscriberCount of our channel (channels.list forHandle); None + reason if hidden or refused."""
    r = requests.get("https://www.googleapis.com/youtube/v3/channels", params=dict(part="statistics", forHandle=handle),
                     headers={"Authorization": f"Bearer {access_token()}"}, timeout=30)
    if r.status_code >= 400: return None, f"YouTube {r.status_code}"
    it = r.json().get("items") or []
    if not it: return None, "القناة مش لاقيها بالاسم"
    s = it[0]["statistics"]
    return (None, "عدد المشتركين مخفي في إعدادات القناة") if s.get("hiddenSubscriberCount") else (int(s.get("subscriberCount", 0)), None)

def delete(video_id):
    """videos.delete (only after Mohamed's explicit OK). Needs a youtube/force-ssl scope on the token."""
    r = requests.delete("https://www.googleapis.com/youtube/v3/videos", params=dict(id=video_id),
                        headers={"Authorization": f"Bearer {access_token()}"}, timeout=30)
    if r.status_code >= 400: raise RuntimeError(f"YouTube {r.status_code} {r.text[:300]}")
    return {"deleted": video_id}

def upload(path, title, description, privacy="public", publish_at=None, shorts=True):
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False,
              "containsSyntheticMedia": True}  # Altered or synthetic content = yes (our rule)
    if publish_at:  # YouTube publishes it by itself at this time; must be private until then
        status.update(privacyStatus="private", publishAt=publish_at)
    body = {"snippet": {"title": title[:100], "description": description, "categoryId": "27",
                        "defaultLanguage": "ar", "defaultAudioLanguage": "ar", "tags": tags(description)}, "status": status}
    tok = access_token()
    size = os.path.getsize(path)
    r = requests.post(UPLOAD, json=body, timeout=60, headers={"Authorization": f"Bearer {tok}",
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    r.raise_for_status()
    with open(path, "rb") as f:
        u = requests.put(r.headers["Location"], data=f, timeout=900,
                         headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})
    u.raise_for_status()
    v = u.json()
    return {"id": v["id"], "privacy": v["status"]["privacyStatus"],
            "upload_status": v["status"].get("uploadStatus")}
