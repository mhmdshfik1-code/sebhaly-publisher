"""قايمة انتظار «قناتك جاهزة»: أي كومنت فيه «قناتي» على يوتيوب أو إنستجرام = اسم في القايمة + رد واحد بس.
بنخزّن اسم الحساب العام والمنصة ورقم الكومنت بس (مافيش بيانات تانية). best effort: أي خطأ بيتسجل ومابيوقفش حاجة.
https://developers.google.com/youtube/v3/docs/commentThreads/list · https://developers.google.com/youtube/v3/docs/comments/insert
https://developers.facebook.com/docs/instagram-platform/comment-moderation"""
import os, re, json, datetime as dt, requests
from .common import ROOT
KEY = re.compile(r"قناتي|قناتى")
REPLY = "تمام، اسمك في قايمة الانتظار ✅ أول ما نفتح هنبلّغك هنا، وأول 50 ليهم خصم 20٪."
PATH = os.path.join(ROOT, "state", "waitlist.json")

def _load():
    try: return json.load(open(PATH, encoding="utf-8"))
    except FileNotFoundError: return {"people": {}, "seen": [], "errors": []}

def _media_ids(platform):
    st = json.load(open(os.path.join(ROOT, "state", "posted.json"), encoding="utf-8"))
    gone = {d.get("id") for d in st.get("_deleted", [])}
    return sorted({(v.get("result") or {}).get("id") for k, v in st.items() if not k.startswith("_") and k.split("|")[2] == platform and isinstance(v, dict)} - {None} - gone)

def _youtube(w, reply):
    from . import youtube
    H = {"Authorization": f"Bearer {youtube.access_token()}"}
    for vid in _media_ids("youtube"):
        r = requests.get("https://www.googleapis.com/youtube/v3/commentThreads", params=dict(part="snippet", videoId=vid, maxResults=100, textFormat="plainText"), headers=H, timeout=30)
        if r.status_code >= 400: w["errors"].append(f"yt list {vid} {r.status_code}"); continue
        for it in r.json().get("items", []):
            c = it["snippet"]["topLevelComment"]; s = c["snippet"]; cid = c["id"]
            if cid in w["seen"] or not KEY.search(s.get("textDisplay", "")): continue
            who = "yt:" + (s.get("authorChannelId") or {}).get("value", s.get("authorDisplayName", "?"))
            new = who not in w["people"]
            w["people"].setdefault(who, {"name": s.get("authorDisplayName"), "at": s.get("publishedAt"), "platform": "youtube"})
            if new and reply:
                rr = requests.post("https://www.googleapis.com/youtube/v3/comments", params=dict(part="snippet"), headers=H, timeout=30,
                                   json={"snippet": {"parentId": cid, "textOriginal": REPLY}})
                if rr.status_code >= 400: w["errors"].append(f"yt reply {rr.status_code}")
            w["seen"].append(cid)

def _instagram(w, reply):
    from . import meta
    tok = os.environ["FB_PAGE_TOKEN"]
    for mid in _media_ids("instagram"):
        r = requests.get(f"{meta.G}/{mid}/comments", params=dict(fields="id,text,username,timestamp", limit=100, access_token=tok), timeout=30)
        if r.status_code >= 400: w["errors"].append(f"ig list {mid} {r.status_code}"); continue
        for c in r.json().get("data", []):
            if c["id"] in w["seen"] or not KEY.search(c.get("text", "")): continue
            who = "ig:" + c.get("username", "?"); new = who not in w["people"]
            w["people"].setdefault(who, {"name": c.get("username"), "at": c.get("timestamp"), "platform": "instagram"})
            if new and reply:
                rr = requests.post(f"{meta.G}/{c['id']}/replies", params=dict(message=REPLY, access_token=tok), timeout=30)
                if rr.status_code >= 400: w["errors"].append(f"ig reply {rr.status_code}")
            w["seen"].append(c["id"])

def run(reply=True):
    w = _load(); w["errors"] = []
    for f in (_youtube, _instagram):
        try: f(w, reply)
        except Exception as e: w["errors"].append(f"{f.__name__}: {type(e).__name__} {str(e)[:120]}")
    w["count"] = len(w["people"]); w["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
    json.dump(w, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WAITLIST", w["count"], "errors:", w["errors"])
    return w
