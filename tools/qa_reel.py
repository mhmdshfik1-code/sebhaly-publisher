# فحص الجودة الإجباري قبل أي نشر (قرار محمد 2026-11-30). الاستخدام:
#   python3 qa_reel.py <video.mp4> <رقم_الريل> <schedule.csv> <out_dir>
# بيطلع: out_dir/NN.json (النتيجة) + out_dir/NN_ig.png و NN_tt.png (فريمات بإطار إنستجرام وتيك توك للمراجعة بالعين).
# الريل مايتنشرش غير لو auto_pass = true و visual (المراجعة بالعين) كلها true. النشر بيرفض أي ريل من غير ملف ناجح بنفس الـ sha256.
import sys, os, json, re, csv, hashlib, subprocess
from PIL import Image, ImageDraw, ImageStat
V, N, SCHED, OUTD = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
os.makedirs(OUTD, exist_ok=True)
LIB = "/mnt/project-files/مؤثرات_صوتية/الملفات"
W, H = 1080, 1920
SAFE = (100, 290, 890, 1430)  # إنستجرام (مقاس من سكرينات محمد) + تيك توك (تحت أشد)
BANNED = ["سيڤي", "سيفي", "لماما", "سيبها لماما", "مضمون تتوظف", "مضمون", "Microsoft", "Word", "Google", "Apple", "iPhone", "Vodafone", "فودافون", "Canva", "ChatGPT"]
PRICE = re.compile(r"\d+\s*(ج|جنيه|EGP|LE)\b")
DISC = "فيديو بالذكاء الاصطناعي، وكل الشخصيات والأسامي والبيانات مصطنعة."
TAG = "#صنع_بالذكاء_الاصطناعي"
TREND_DISC = "فيديو بالذكاء الاصطناعي. الشخصيات كرتون مصطنعة، والخبر من مصادر منشورة مكتوبة في الفيديو."
R = {"reel": N, "checks": [], "fails": []}
def ck(name, ok, info=""):
    R["checks"].append({"check": name, "ok": bool(ok), "info": info})
    if not ok: R["fails"].append(f"{name}: {info}")
def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True).stderr + subprocess.run(cmd, capture_output=True, text=True).stdout

# 1) الملف نفسه
R["sha256"] = hashlib.sha256(open(V, "rb").read()).hexdigest()
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", V], capture_output=True, text=True).stdout)
vs = [s for s in pr["streams"] if s["codec_type"] == "video"][0]; aus = [s for s in pr["streams"] if s["codec_type"] == "audio"]
dur = float(pr["format"]["duration"])
ck("المقاس 1080x1920", (vs["width"], vs["height"]) == (W, H), f'{vs["width"]}x{vs["height"]}')
ck("30 فريم/ث", vs["r_frame_rate"] in ("30/1", "30000/1001"), vs["r_frame_rate"])
ck("المدة 10–60 ث", 10 <= dur <= 60, f"{dur:.1f}")
ck("فيه صوت", len(aus) == 1, str(len(aus)))
ck("h264 + aac", vs["codec_name"] == "h264" and aus and aus[0]["codec_name"] == "aac", vs["codec_name"])

# 2) تقرير المولّد: النصوص ومناطق الأمان والمؤثرات
g = json.load(open(V + ".gen.json"))
ck("كل النصوص جوه منطقة الأمان (بعد حركة الكاميرا)", not g["violations"], str(g["violations"][:3]))
ck("منطقة الأمان في المولّد = المعتمدة", tuple(g["safe"]) == SAFE, str(g["safe"]))
alltext = " ".join(g["texts"])
bad = [b for b in BANNED if b.lower() in alltext.lower()]
ck("مافيش كلمة ممنوعة على الشاشة (أسماء قديمة/شعار/علامات تجارية)", not bad, str(bad))
ck("مافيش سعر على الشاشة", not PRICE.search(alltext), "")
ck("اسم الشخصية مكتوب «عُمَر» بالتشكيل", not re.search(r"(?<![ً-ْ])عمر(?![ً-ْ])", alltext) , "")
ck("الإفصاح على الشاشة", any("فيديو بالذكاء الاصطناعي" in t for t in g["texts"]), "")
ck("مافيش كارت باسم المؤثر (مافيش صور كروت في المولّد)", "كروت" not in open(g.get("script", V + ".gen.json"), encoding="utf-8", errors="ignore").read() if g.get("script") else True, "")
miss = [n for n, _, _ in g["sfx"] if not os.path.exists(f"{LIB}/{n}.mp3")]
ck("كل المؤثرات من المكتبة (مافيش موسيقى)", not miss, str(miss))
ck("عدد المؤثرات البطل ≤ 2", sum(1 for n, _, db in g["sfx"] if db >= 0 and "راوي" not in n) <= 2, "")

# 2-ب) ريل ترند (ف-016): الوقائع بمصدرين، وسطر المصادر على الشاشة، والإفصاح الخاص بالترند
TR = g.get("trend")
if TR:
    sp = TR["spec"]
    one = [f["text"] for f in sp["facts"] if len([x for x in f["sources"] if x.get("url")]) < 2]
    ck("ترند: كل واقعة على الشاشة ليها مصدرين منشورين", not one, str(one))
    ck("ترند: سطر المصادر ظاهر على الشاشة", sp["source_line"] in alltext, sp["source_line"])
    bad = [b for b in sp.get("banned", []) if b in alltext]
    ck("ترند: مافيش أرقام/ادعاءات ممنوعة على الشاشة", not bad, str(bad))
    DISC = TREND_DISC

# 3) الصوت
vd = sh(["ffmpeg", "-v", "info", "-i", V, "-af", "volumedetect", "-f", "null", "-"])
mx = float(re.search(r"max_volume: (-?[\d.]+) dB", vd).group(1))
ck("الصوت مايقطّعش (peak ≤ −0.5 dB)", mx <= -0.5, f"{mx} dB")
sd = sh(["ffmpeg", "-v", "info", "-i", V, "-af", "silencedetect=noise=-45dB:d=1.5", "-f", "null", "-"])
sil = re.findall(r"silence_duration: ([\d.]+)", sd)
ck("مافيش سكوت أطول من 1.5 ث", not sil, str(sil))
# ملاحظة محمد 2026-12-27: الراوي على طول الريل والنص يفضل لحد ما يتقري. إجباري لأي ريل بينزل من 30/12/2026.
_dates = [r["التاريخ"] for r in csv.DictReader(open(SCHED, encoding="utf-8-sig")) if r["رقم_الريل"] == str(N) and r["التاريخ"]]
if not _dates or max(_dates) >= "2026-12-30":
    seg = (g.get("narrator") or {}).get("segments") or []; edges = [0.0] + [x for s_ in seg for x in s_] + [dur]
    hole = max((b - a for a, b in zip(edges[0::2], edges[1::2])), default=dur); talk = sum(b - a for a, b in seg)
    ck("الراوي بيتكلم على طول الريل (≥ 60٪ ومافيش فجوة > 1.3 ث)", seg and talk / dur >= .6 and hole <= 1.3, f"{talk / dur * 100:.0f}٪، أطول فجوة {hole:.1f} ث")
    import array as _a, math as _m
    pc = _a.array("h", subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout)
    lv_ = [20 * _m.log10(max(1, _m.sqrt(sum(x * x for x in pc[k:k + 4000]) / 4000)) / 32768) for k in range(0, len(pc) - 3999, 4000)]
    loud = sum(v > -30 for v in lv_) / max(1, len(lv_))
    ck("الصوت مسموع فعلاً في ≥ 75٪ من الريل (نص ثانية نص ثانية، > −30 dB)", loud >= .75, f"{loud * 100:.0f}٪")
    fast = [f"{t} ({x} ث)" for t, x in g.get("reading", []) if x < max(1.0, .3 * len(t.split()) + .1)]
    ck("كل نص ظاهر وقت كفاية يتقري (≥ 0.3 ث للكلمة)", g.get("reading") and not fast, str(fast))
    # قاعدة الصوت (محمد 2026-12-31): Charon بس، ومستوى ثابت. ريلز v4 المتجدولة بين −19.3 و−16.5 LUFS.
    ck("الراوي Charon بس", "Charon" in str((g.get("narrator") or {}).get("voice")), str((g.get("narrator") or {}).get("voice")))
    lu = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", sh(["ffmpeg", "-v", "info", "-i", V, "-af", "ebur128", "-f", "null", "-"]))[-1])
    ck("مستوى الصوت بين −21 و−14 LUFS", -21 <= lu <= -14, f"{lu} LUFS")
# أول ثانية: مافيش سكوت (طلب ثريد المشاهدات 2026-11-30: الاحتفاظ بيقع في أول ثانية). نوافذ 50ms، سكوت = أقل من −45 dB.
import array, math
raw = subprocess.run(["ffmpeg", "-v", "error", "-t", "1.0", "-i", V, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
a = array.array("h", raw); w = 400
lv = [20 * math.log10(max(1, math.sqrt(sum(x * x for x in a[k:k + w]) / w)) / 32768) for k in range(0, len(a) - w + 1, w)]
first = next((k * .05 for k, v in enumerate(lv) if v > -35), 1.0)
gap = run_ = 0
for v in lv:
    run_ = run_ + 1 if v < -45 else 0; gap = max(gap, run_)
R["first_sound_s"] = round(first, 2); R["longest_gap_first_second_s"] = round(gap * .05, 2)
ok0 = first <= 0.2 and gap * .05 <= 0.3
msg = f"أول صوت {first:.2f} ث، وأطول سكوت في أول ثانية {gap * .05:.2f} ث"
if N >= 7: ck("الصوت من أول فريم ومافيش سكوت > 0.3 ث في أول ثانية", ok0, msg)
elif not ok0: R.setdefault("warnings", []).append(msg + " (إجباري من ريل 7)")
for ht in g["hero_times"]:
    a = sh(["ffmpeg", "-v", "info", "-ss", f"{max(0, ht - .05):.2f}", "-t", "0.4", "-i", V, "-af", "volumedetect", "-f", "null", "-"])
    m = float(re.search(r"max_volume: (-?[\d.]+) dB", a).group(1))
    ck(f"المؤثر البطل في معاده ({ht:.2f} ث)", m > -12, f"{m} dB")

# 4) أول ثانية وآخر ثانية
def frame(t):
    p = f"{OUTD}/_f.png"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", V, "-frames:v", "1", p]); return Image.open(p).convert("RGB")
f05 = frame(.5); ck("أول نص ثانية فيها حاجة (مش شاشة فاضية)", sum(ImageStat.Stat(f05).stddev) / 3 > 12, f"{sum(ImageStat.Stat(f05).stddev)/3:.1f}")
fl = frame(dur - .3); m = ImageStat.Stat(fl).mean
ck("آخر فريم = كارت النهاية البرتقالي", m[0] > 200 and 90 < m[1] < 160 and m[2] < 110, str([int(x) for x in m]))

# 5) الكابشنات
rows = [r for r in csv.DictReader(open(SCHED, encoding="utf-8-sig")) if r["رقم_الريل"] == str(N) and r["اليوم"].isdigit()]
ck("الريل له صفوف في الجدول", len(rows) >= 4, str(len(rows)))
for r in rows:
    c, p = r["الكابشن"], r["المنصة"]
    tags = re.findall(r"#\S+", c)
    ck(f"{p}: إفصاح + {TAG}", DISC in c and TAG in c, "")
    bad = [b for b in BANNED if b in c]; ck(f"{p}: مافيش كلمة ممنوعة", not bad, str(bad))
    ck(f"{p}: مافيش سعر", not PRICE.search(c), "")
    ck(f"{p}: الاسم بالتشكيل", not re.search(r"(?<![ً-ْ_#])عمر(?![ً-ْ_])", c), "")  # الهاشتاج #مسلسل_عمر من غير تشكيل (التشكيل بيكسر البحث)
    if p == "تيك توك": ck("تيك توك: 5 هاشتاجات بالكتير", len(tags) <= 5, str(len(tags)))
    if p == "إنستجرام": ck("إنستجرام: 30 هاشتاج بالكتير", len(tags) <= 30, str(len(tags)))
    if p.startswith("يوتيوب"):
        t = r["عنوان_يوتيوب"]; ck("يوتيوب: العنوان ≤ 100 حرف وفيه #Shorts", 0 < len(t) <= 100 and "#Shorts" in t, f"{len(t)}")
ck("الكابشن مختلف لكل منصة", len({r["الكابشن"] for r in rows}) == len(rows), "")

# 5-ب) الودن والعين الأخيرة على الريل النهائي (محمد 2026-12-30). الأداة مش راكبة = تنبيه بس، والفحص بيكمّل.
for tool, name, py in (("final_ear.py", "الودن الأخيرة: كلام الريل = السكريبت (أرقام وجمل وكلام زيادة)", os.environ.get("EAR_PY", sys.executable)), ("final_eye.py", "العين الأخيرة: العربي بيتقري ومن اليمين وجوه الكادر", sys.executable)):
    p = f"{OUTD}/_{tool}.json"; r = subprocess.run([py, os.path.join(os.path.dirname(os.path.abspath(__file__)), tool), p, V], capture_output=True, text=True)
    if r.returncode in (0, 1) and os.path.exists(p):
        x = next(iter(json.load(open(p, encoding="utf-8")).values())); os.remove(p)
        if x["ok"] is None: R.setdefault("warnings", []).append(f"{tool}: {x['note']}")
        else: ck(name, x["ok"], "؛ ".join(x["issues"]))
    else: R.setdefault("warnings", []).append(f"{tool} ماشتغلش، والفحص كمّل من غيره: {(r.stdout + r.stderr).strip()[-200:]}")

# 6) فريمات بإطار المنصات للمراجعة بالعين
times = sorted(set([.3, .8, 1.5] + [round(x, 2) for x in g["hero_times"]] + [x + .5 for x in range(1, int(dur))] + [dur - .4]))
def overlay(im, kind):
    d = ImageDraw.Draw(im, "RGBA")
    if kind == "ig":  # من سكرينات محمد على آيفون: قص 48px كل جنب، أزرار يمين x≥917 من y 1160 لـ 1760، فوق لحد 235، تحت من 1700
        d.rectangle((0, 0, 48, H), fill=(0, 0, 0, 150)); d.rectangle((1032, 0, W, H), fill=(0, 0, 0, 150))
        d.rectangle((0, 0, W, 235), fill=(255, 0, 0, 70)); d.rectangle((0, 1700, W, H), fill=(255, 0, 0, 70))
        d.rectangle((917, 1160, 1032, 1760), fill=(0, 90, 255, 90))
    else:  # تيك توك (تقريبي): فوق 160، تحت 480، يمين 140 من y 700
        d.rectangle((0, 0, W, 160), fill=(255, 0, 0, 70)); d.rectangle((0, H - 480, W, H), fill=(255, 0, 0, 70))
        d.rectangle((W - 140, 700, W, H - 480), fill=(0, 90, 255, 90))
    d.rectangle(SAFE, outline=(0, 200, 0, 255), width=6)
    return im
for kind in ("ig", "tt"):
    ims = [overlay(frame(t).convert("RGBA"), kind).resize((270, 480)) for t in times]
    cols = 6; rows_n = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (270 * cols, 500 * rows_n), "white"); dd = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(times, ims)):
        x, y = (i % cols) * 270, (i // cols) * 500; sheet.paste(im.convert("RGB"), (x, y)); dd.text((x + 6, y + 482), f"{t:.1f}s", fill="black")
    sheet.save(f"{OUTD}/{N:02d}_{kind}.png")
os.remove(f"{OUTD}/_f.png")
R["auto_pass"] = not R["fails"]
R["visual"] = {k: None for k in ["مافيش نص مقصوص أو تحت أزرار المنصة", "الشخصيات واضحة ومميزة", "الإملاء والتشكيل سليم", "الهوك واضح في أول ثانيتين", "الإفيه مصري وطبيعي مش مصنوع", "كارت النهاية: دعوة الحفظ والمتابعة والطلب من البايو", "مافيش كارت مؤثر ولا شعار قديم", "الحركة سلسة ومافيش تقطيع"]}
R["visual_reviewed_by"] = None
json.dump(R, open(f"{OUTD}/{N:02d}.json", "w"), ensure_ascii=False, indent=1)
print("AUTO", "PASS" if R["auto_pass"] else "FAIL", len(R["checks"]), "checks"); [print(" ✗", f) for f in R["fails"]]; [print(" ⚠", w) for w in R.get("warnings", [])]
