"""python3 v3/tests/test_v3.py : اختبار الحسابات من غير شبكة."""
import datetime as dt, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT)
from publisher.retention import curve_facts, said
from publisher.scout import multiples, secs, top
from publisher.youtube import tags
f = curve_facts([(i / 100, 1.2 - .012 * i if i < 27 else (.8 if i < 60 else .4)) for i in range(1, 101)], 11.0)
assert abs(f["biggest_drop_s"] - 6.6) < .1 and 0 < f["lost_3s_pct"] < 50, f
assert curve_facts([], 11) is None
T = {"9": {"cues": [[0, "هوك"], [2.4, "وسط"], [5.6, "ضربة"]]}}
assert said(T, 9, 1.5) == "هوك" and said(T, 9, 5.6) == "ضربة" and said(T, 1, 1) is None
now = dt.datetime(2026, 12, 25, tzinfo=dt.timezone.utc)
mk = lambda n, d="2026-12-01": [dict(id=str(i), title="t", published=d + "T00:00:00Z", views=100 if i else 900) for i in range(n)]
assert multiples(mk(7), now) == (None, [])                       # أقل من 8 فيديوهات = برّه
m, v = multiples(mk(8), now); assert m == 100 and v[0]["x"] == 9
assert len(top([dict(title="c", median=m, videos=v)])[0]) == 1
_, new = multiples(mk(8, "2026-12-24"), now); assert top([dict(title="c", median=100, videos=new)])[0] == []   # أقل من 72 ساعة
assert secs("PT1M5S") == 65 and secs("PT58S") == 58
assert "أكل مصري" in tags("x #سيبهالي #أكل_مصري") and "CV" not in tags("#ماما")
from v3.reviewer.score_v3 import speaks_to_viewer as sv
for h in ("أهدافك هي هي كل سنة", "بتصحى بعد كام منبّه؟", "زبونك بيسأل بكام وبيمشي؟", "درجات فصلك في ورقة واحدة", "ضيّعوا يومك في اجتماع؟", "صوّرت المنتج 90 صورة؟"): assert sv(h), h
for h in ("عُمَر فتح البنك الصبح", "المدير طلب اجتماع", "ماما بتسأل على الأكل", "كريم نزّل الصورة على الفيسبوك", "الشيك ضاع", "زياد ضحك", "", None): assert not sv(h), h
from v3.reviewer.score_v3 import coverage, review
import glob
v4 = [[.12, 2.3], [2.7, 7.2], [7.8, 11.6], [12.1, 14.6]]; one = [[.12, 2.4]]
assert coverage(v4, 15.1) == dict(voice_talk=.86, voice_gap=.6) and coverage(one, 11.0) == dict(voice_talk=.21, voice_gap=8.6) and coverage([], 11)["voice_talk"] == 0
sp = json.load(open(os.path.join(ROOT, "v3", "specs", "705.json"), encoding="utf-8"))
assert review({**sp, **coverage(v4, 15.1)})["ok"] and not review({**sp, **coverage(one, 11.0)})["ok"]       # راوي للهوك بس = مرفوض
assert not review({k: v for k, v in sp.items() if k != "voice_talk"})["ok"]                                   # من غير قياس = مرفوض
assert all(review(json.load(open(f, encoding="utf-8")))["ok"] for f in glob.glob(os.path.join(ROOT, "v3", "specs", "*.json")))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from final_ear import compare
L = ["صَوَّرْت تِسْعين صورَة", "كَريم صَوَّر البُرْجَر مِن كُل حِتَّة"]
assert compare(L, ["صورت 90 صورة كريم صور البرجر من كل حتة"])[0] == []                                   # رقم بالحروف أو بالأرقام واحد
assert compare(L, ["صورت 70 صورة كريم صور البرجر من كل حتة"])[0][0][0] == "رقم مختلف"
assert compare(L, ["صورت 90 صورة"])[0][0][0] == "جملة ناقصة أو متغيرة"
assert compare(L, ["صورت 90 صورة ساركاستيك كريم صور البرجر من كل حته"])[0] == [("كلمة زيادة", "ساركاستيك")]
assert compare(["كَريم راح الشُّغْل"], ["سليم راح الشغل"])[0][0][0] == "اسم مختلف" and compare(["عُمَر راح الشُّغْل"], ["عمار راح الشغل"])[0] == []
# قاعدة الصوت (محمد 2026-12-31): Charon بس، ومافيش صوت بديل، والسكريبت متشكّل وأرقامه حروف
sys.path.insert(0, ROOT); os.environ["SEBHALY_VOICE"] = "Puck"
from voice import voice as V
assert V.VOICE == "Charon" and V.TTS_MODEL == "gemini-3.8-flash-tts"
assert V.lint([("1", "دَفَع مِيَّة جِنيه")]) == [] and V.lint([("1", "شِرِب مَيَّة ساقْعَة")]) == []
assert all(V.lint([("1", t)]) for t in ("دَفَع 100 جِنيه", "دَفَع مَيَّة جِنيه", "بعدل كَلام", "بَعَت CV"))
src = [f for d in ("voice", "daily_reels", "winners_reels", "umbrella", "v2", "tools", "publisher") for f in glob.glob(os.path.join(ROOT, d, "**", "*.py"), recursive=True)]
import re
assert not [f for f in src if re.search(r"(?i)piper|namaa|edge.?tts|gtts|espeak", open(f, encoding="utf-8").read())]
assert all(json.load(open(f, encoding="utf-8")).get("voice") == "Charon" for f in glob.glob(os.path.join(ROOT, "voice", "out", "*", "report.json")))
print("OK")
