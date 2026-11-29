import os, json, requests
TOKEN_URL = "https://oauth2.googleapis.com/token"
# https://developers.google.com/youtube/v3/docs/videos/insert (resumable upload)
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"

def access_token():
    r = requests.post(TOKEN_URL, data=dict(client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"], refresh_token=os.environ["YT_REFRESH_TOKEN"],
        grant_type="refresh_token"), timeout=30)
    r.raise_for_status(); return r.json()["access_token"]

def upload(path, title, description, privacy="public", publish_at=None, shorts=True):
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False,
              "containsSyntheticMedia": True}  # Altered or synthetic content = yes (our rule)
    if publish_at:  # YouTube publishes it by itself at this time; must be private until then
        status.update(privacyStatus="private", publishAt=publish_at)
    body = {"snippet": {"title": title[:100], "description": description, "categoryId": "27",
                        "defaultLanguage": "ar"}, "status": status}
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
