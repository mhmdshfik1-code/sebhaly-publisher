import csv, json, os, datetime as dt
from zoneinfo import ZoneInfo
CAIRO = ZoneInfo("Africa/Cairo")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "posted.json")
DISCLOSURE = "فيديو بالذكاء الاصطناعي، وكل الشخصيات والأسامي والبيانات مصطنعة."
# ريلز ترندات النجاح (ف-016، قرار محمد 2026-12-02) فيها اسم حقيقي كخبر، فسطر «كل الأسامي مصطنعة» مايبقاش صح:
TREND_DISCLOSURE = "فيديو بالذكاء الاصطناعي. الشخصيات كرتون مصطنعة، والخبر من مصادر منشورة مكتوبة في الفيديو."
DISCLOSURES = (DISCLOSURE, TREND_DISCLOSURE)
AI_TAG = "#صنع_بالذكاء_الاصطناعي"
PLAT = {"تيك توك": "tiktok", "يوتيوب Shorts": "youtube", "إنستجرام": "instagram",
        "فيسبوك": "facebook", "يوتيوب (فيديو طويل)": "youtube_long"}

def load_rows():
    with open(os.path.join(ROOT, "content", "schedule.csv"), encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        cap = r["الكابشن"]
        if not r["رقم_الريل"] or not cap.strip():
            continue  # placeholder («ريل جديد») not written yet: never posted
        # caption is taken verbatim from the schedule file; refuse to post without disclosure
        if not any(x in cap for x in DISCLOSURES) or AI_TAG not in cap:
            raise SystemExit(f"caption missing AI disclosure: day {r['اليوم']} {r['المنصة']} reel {r['رقم_الريل']}")
        when = None
        if r["التاريخ"]:
            h, m = map(int, r["الساعة_القاهرة"].split(":"))
            d = dt.date.fromisoformat(r["التاريخ"])
            when = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=CAIRO)
        out.append(dict(key=f"{r['اليوم']}|{r['الساعة_القاهرة']}|{PLAT[r['المنصة']]}|{r['رقم_الريل']}",
                        platform=PLAT[r["المنصة"]], reel=r["رقم_الريل"], when=when,
                        caption=cap, yt_title=r["عنوان_يوتيوب"], name=r["الريل"]))
    return out

def download(url):
    # every video lives once, in the public media repo; YouTube needs the bytes, so fetch them
    import requests, tempfile
    r = requests.get(url, timeout=300); r.raise_for_status()
    f = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False); f.write(r.content); f.close()
    return f.name

def video_url(reel, platform):
    # Buffer and Instagram fetch the file from a public URL (no upload endpoint)
    base = os.environ["MEDIA_BASE_URL"].rstrip("/")
    sub = "long" if platform == "youtube_long" else "reels"
    return f"{base}/{sub}/{int(reel):02d}.mp4"

def qa_gate(reel, platform, url):
    """قرار محمد 2026-11-30: مافيش ريل ينزل من غير فحص جودة ناجح (أوتوماتيك + بالعين) لنفس الملف بالظبط."""
    import requests, hashlib
    base = os.environ["MEDIA_BASE_URL"].rstrip("/")
    sub = "long" if platform == "youtube_long" else "reels"
    r = requests.get(f"{base}/qa/{sub}_{int(reel):02d}.json", timeout=60)
    if r.status_code != 200: raise RuntimeError(f"QA BLOCK: no QA report for {sub} {reel}")
    q = r.json()
    if not q.get("auto_pass"): raise RuntimeError(f"QA BLOCK: auto checks failed: {q.get('fails')}")
    bad = [k for k, v in (q.get("visual") or {}).items() if v is not True]
    if bad or not q.get("visual_reviewed_by"): raise RuntimeError(f"QA BLOCK: visual review missing: {bad}")
    v = requests.get(url, timeout=300); v.raise_for_status()
    if hashlib.sha256(v.content).hexdigest() != q.get("sha256"): raise RuntimeError("QA BLOCK: video changed after QA (sha256 mismatch)")
    return True

def load_state():
    return json.load(open(STATE, encoding="utf-8"))

def save_state(s):
    json.dump(s, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
