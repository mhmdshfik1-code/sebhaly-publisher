"""المراجع المستقل (الفريق v3): فوق فحص v1 (42 بند) ومراجع v2 (v2/reviewer/score.py)، مش بدالهم. الحد 8.5، وله حق الرفض.
الدرجة بتمسك الوحش بس؛ الحكم على الهوك للأرقام بعد 72 ساعة.
  python3 v3/reviewer/score_v3.py last 20             <- آخر 20 ريل في الجدول الفعلي: كام مرفوض؟ (0 من 20 = مش بيراجع، شدّد)
  python3 v3/reviewer/score_v3.py reel spec.json      <- ريل جديد قبل الريندر
spec: {"reel","hook","narrator","narrator_at","narrator_end","voice_talk","voice_gap","duration","template","title","cover","ask","captions":{"facebook":..,"instagram":..,"tiktok":..,"youtube":..},"previous_templates":[آخر 4]}"""
import csv, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MIN = 8.5
YOU = re.compile(r"(?<!\w)و?(انت|إنت|انتي|إنتي|بتاعك|عندك|معاك|ليك|عليك)(?!\w)|(?<!\w)(كتبت|جهّزت|جهزت|صوّرت|صورت|رتّبت|رتبت|بعت|ذاكرت|فتحت|نسيت|سهرت)(ي)?(?!\w)|ت?ك(?=[؟?])")
# مخاطبة من غير «انت»: كاف الملكية («أهدافك»، «زبونك») أو أول كلمة في الهوك فعل للمخاطب («بتصحى»). بتمسك المخاطبة بس؛ «الوجع» بيتقرا بالعين.
KAF = re.compile(r"(?<!\w)\w{2,}ك(?!\w)")
NOT_KAF = {w + k for k in ("بنك", "شيك", "سمك", "ملك", "شباك", "شبّاك", "فيسبوك", "توك", "تيك", "كيك", "ضحك", "شك", "ذلك", "هناك", "كذلك", "مشترك", "ديك", "شوك", "ترافيك", "بلوك", "ترك", "مسك", "اشترك") for w in ("", "ال", "و", "وال", "بال", "لل", "ب", "ف")}
VERB = re.compile(r"^\W*(?:لسه\s+)?(?:ما)?بت\w{2,}")
bare = lambda s: re.sub(r"[\u064b-\u0652]", "", s or "")
def speaks_to_viewer(s):
    s = bare(s)
    return bool(YOU.search(s) or VERB.search(s) or any(w not in NOT_KAF for w in KAF.findall(s)))
WORD = re.compile(r"اكتب(?:ي)?\s*(?:كلمة\s*)?«[^»]+»|comment\s+[\"“]", re.I)
TAG, PROMISE = re.compile(r"منشن|شير الفيديو|اعمل لايك"), re.compile(r"ونقولك|وهبعتلك|وهنبعتلك|ونبعتلك|هنرد عليك")
EXPERT = re.compile(r"أنا\s+(?:خبير|محامي|دكتور|مستشار)\s*(?:مالي|قانوني|ضرايب)?")
TALK, GAP = .60, 1.3      # ستايل v4 (قرار محمد 2026-12-29): الراوي على طول الريل. نفس حدود tools/qa_reel.py
def coverage(segments, duration):
    """(نسبة كلام الراوي من الريل، أطول فجوة من غير كلام بالثانية) من narrator.segments بتاع المولّد. الفجوة بتشمل الأول والآخر."""
    if not segments: return dict(voice_talk=0.0, voice_gap=round(duration, 2))
    e = [0.0] + [x for s in segments for x in s] + [duration]
    return dict(voice_talk=round(sum(b - a for a, b in segments) / duration, 2), voice_gap=round(max(b - a for a, b in zip(e[0::2], e[1::2])), 2))
norm = lambda s: set(re.sub(r"[^\w\s]", " ", s or "").split())
def review(x):
    cap = x.get("captions") or {}; fb, allc = cap.get("facebook", ""), "\n".join(cap.values()); hook, at = x.get("hook") or "", x.get("narrator_at")
    asks = sum(bool(r.search(fb)) for r in (WORD, TAG)) + bool(re.search(r"احفظ", fb))
    prev = x.get("previous_templates") or []; talk, gap = x.get("voice_talk"), x.get("voice_gap")
    hard = {  # أي واحد منهم = رفض من غير درجة
      f"الراوي مش على طول الريل (ستايل v4: كلام ≥ {TALK:.0%} وفجوة ≤ {GAP} ث، والموجود {talk} و{gap})": talk is None or gap is None or talk < TALK or gap > GAP,
      "كلمة/منشن على فيسبوك (engagement bait)": bool(WORD.search(fb) or TAG.search(fb)),
      "وعد برد أو إرسال ومفاتيحنا مابتردش": bool(PROMISE.search(allc)),
      "5 ريلز ورا بعض بنفس القالب": x.get("template") not in (None, "قديم") and len(prev) >= 4 and len(set(prev[-4:] + [x.get("template")])) == 1,
      "شخصية AI بتقول إنها خبير": bool(EXPERT.search(allc + hook + (x.get("narrator") or "")))}
    items = [("أول كلمة منطوقة قبل الثانية 1", 3.0, at is not None and at < 1.0, at),
      ("الهوك بيكلّم المشاهد في وجعه", 2.0, speaks_to_viewer(hook) or speaks_to_viewer(x.get("narrator")), hook),
      ("الهوك ≤ 9 كلمات", 1.0, 0 < len(hook.replace("…", " ").split()) <= 9, len(hook.split())),
      ("طلب واحد بس", 1.5, asks <= 1, asks),
      ("المدة 9–15 ث", 1.0, 9 <= (x.get("duration") or 0) <= 15, x.get("duration"))]
    if x.get("cover") is not None: items.append(("الغلاف ≤ 3 كلمات ومابيكررش العنوان", 1.0, 0 < len(x["cover"].split()) <= 3 and not norm(x["cover"]) <= norm(x.get("title")), x["cover"]))
    score = round(10 * sum(w for _, w, ok, _ in items if ok) / sum(w for _, w, _, _ in items), 2); bad = [k for k, v in hard.items() if v]
    return dict(reel=x.get("reel"), score=score, ok=score >= MIN and not bad, hard_rejects=bad, misses=[f"{n} ({v})" for n, _, ok, v in items if not ok])
def from_schedule(n):
    T = json.load(open(os.path.join(ROOT, "v3", "timelines.json"), encoding="utf-8")); P = {"فيسبوك": "facebook", "إنستجرام": "instagram", "تيك توك": "tiktok", "يوتيوب Shorts": "youtube"}
    S, st = {}, json.load(open(os.path.join(ROOT, "state", "posted.json"), encoding="utf-8")); done = {k.split("|")[3] for k in st if not k.startswith("_")}
    for r in csv.DictReader(open(os.path.join(ROOT, "content", "schedule.csv"), encoding="utf-8-sig")):
        if r["المنصة"] in P and r["رقم_الريل"] in done and r["التاريخ"]: S.setdefault((r["التاريخ"], r["الساعة_القاهرة"], r["رقم_الريل"]), {})[P[r["المنصة"]]] = r["الكابشن"]
    out, prev = [], []
    for (d, h, n_), cap in sorted(S.items()):
        t = T.get(n_, {}); hk = (t.get("cues") or [[0, ""]])[0][1]
        out.append(dict(reel=n_, date=d, hook="" if hk.startswith("مشهد") else hk, narrator=t.get("narrator"), narrator_at=t.get("narrator_at"), voice_talk=t.get("voice_talk"), voice_gap=t.get("voice_gap"), duration=t.get("duration"), template=t.get("template"), captions=cap, previous_templates=prev[-4:]))
        prev.append(t.get("template"))
    return out[-n:]
if __name__ == "__main__":
    if sys.argv[1] == "last":
        res = [review(x) for x in from_schedule(int(sys.argv[2]))]
        for r in res: print(r["reel"], r["score"], "✓" if r["ok"] else "✗", " · ".join(r["hard_rejects"]) or " · ".join(r["misses"])[:110])
        rej = sum(not r["ok"] for r in res); print(f"مرفوض {rej} من {len(res)}", "← مش بيراجع، شدّد المعايير" if rej == 0 else "")
    else:
        r = review(json.load(open(sys.argv[2], encoding="utf-8"))); print(json.dumps(r, ensure_ascii=False, indent=1)); sys.exit(0 if r["ok"] else 1)
