"""الفريق v3: إيه اللي المفاتيح الحالية بتقدر تعمله فعلاً (قراية بس، مافيش أي كتابة أو نشر) -> state/v3/caps.json
بيتكتب أسماء الصلاحيات ونتيجة كل طلب بس، ومافيش أي توكن في الملف."""
import json, os, requests
from .common import ROOT, load_state
from . import meta, youtube

def _r(r):
    try: j = r.json()
    except Exception: j = {}
    if r.status_code < 400: return {"ok": True}
    e = j.get("error") or {}
    return {"ok": False, "status": r.status_code, "why": str(e.get("message") if isinstance(e, dict) else e)[:220]}

def latest(st, plat):
    c = sorted((v.get("scheduled_for") or v["at"], v["result"]["id"]) for k, v in st.items()
               if not k.startswith("_") and f"|{plat}|" in k and (v.get("result") or {}).get("id"))
    return c[0][1] if c else None   # أقدم بوست: أكيد منشور

def run():
    st, out = load_state(), {}
    tok = youtube.access_token()
    info = requests.get("https://oauth2.googleapis.com/tokeninfo", params=dict(access_token=tok), timeout=30).json()
    out["youtube_scopes"] = [s.rsplit("/", 1)[-1] for s in info.get("scope", "").split()]
    H, vid = {"Authorization": f"Bearer {tok}"}, latest(st, "youtube")
    out["youtube_analytics"] = _r(requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=30, params=dict(
        ids="channel==MINE", startDate="2026-11-29", endDate="2026-12-24", metrics="audienceWatchRatio,relativeRetentionPerformance",
        dimensions="elapsedVideoTimeRatio", filters=f"video=={vid}")))
    out["youtube_read_comments"] = _r(requests.get("https://www.googleapis.com/youtube/v3/commentThreads", headers=H, timeout=30,
        params=dict(part="snippet", videoId=vid, maxResults=5)))
    pt = os.environ["FB_PAGE_TOKEN"]
    dbg = requests.get(f"{meta.G}/debug_token", params=dict(input_token=pt, access_token=pt), timeout=30).json().get("data", {})
    out["meta_scopes"] = dbg.get("scopes")
    fb, ig = latest(st, "facebook"), latest(st, "instagram")
    out["facebook_read_comments"] = _r(requests.get(f"{meta.G}/{fb}/comments", params=dict(access_token=pt, limit=5), timeout=30))
    out["instagram_read_comments"] = _r(requests.get(f"{meta.G}/{ig}/comments", params=dict(access_token=pt, limit=5), timeout=30))
    os.makedirs(os.path.join(ROOT, "state", "v3"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "state", "v3", "caps.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
