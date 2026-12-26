# ريل 4/1 21:00 (517) وريلز أسبوع 6/1/2027 بقواعد «الفريق v3»: الراوي = الهوك من 0.12 ث، وطلب واحد (سؤال مفتوح أو هدية في الكابشن).
# نفس كود make_daily_reels.py. 708 و802 بشكل شات. كل الأسامي والبيانات مصطنعة، ومن غير موسيقى.
# python3 daily_reels/week2.py <out_dir> <voice_lines_dir> [أرقام]
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_daily_reels as M
from make_daily_reels import *
SCRIPT = os.path.join(HERE, "..", "voice", "scripts", "v3_week_2027-01-06.txt")

def sack(d, cx, cy, s, label="بن", empty=False):
    c = (150, 100, 60)
    if empty: d.polygon([(cx - 130 * s, cy + 120 * s), (cx - 80 * s, cy + 40 * s), (cx + 90 * s, cy + 55 * s), (cx + 140 * s, cy + 120 * s)], fill=c, outline=INK); return
    d.rounded_rectangle((cx - 100 * s, cy - 120 * s, cx + 100 * s, cy + 120 * s), int(36 * s), fill=c, outline=INK, width=int(7 * s))
    d.line([(cx - 90 * s, cy - 78 * s), (cx + 90 * s, cy - 78 * s)], fill=INK, width=int(7 * s)); txt(d, (cx, cy + 20 * s), label, 64 * s, WHITE, INK, sw=4)
def burger(d, cx, cy, s, shake=0):
    for dx in ((-shake, 0, shake) if shake else (0,)):      # المهزوزة = 3 نسخ فوق بعض
        x = cx + dx
        d.pieslice((x - 120 * s, cy - 120 * s, x + 120 * s, cy + 60 * s), 180, 360, fill=(226, 160, 80), outline=INK, width=int(5 * s))
        d.rounded_rectangle((x - 128 * s, cy - 26 * s, x + 128 * s, cy + 2 * s), int(12 * s), fill=GRN)
        d.rounded_rectangle((x - 120 * s, cy + 2 * s, x + 120 * s, cy + 42 * s), int(16 * s), fill=(110, 60, 36))
        d.rounded_rectangle((x - 118 * s, cy + 44 * s, x + 118 * s, cy + 88 * s), int(20 * s), fill=(226, 160, 80), outline=INK, width=int(5 * s))
def photo(d, cx, cy, w, h, s, shake=0): card(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=(255, 244, 220), r=18); burger(d, cx, cy, s, shake)
def fridge(d, cx, cy, s, opened=0.0, item="جبنة"):
    d.rounded_rectangle((cx - 130 * s, cy - 240 * s, cx + 130 * s, cy + 240 * s), int(28 * s), fill=(235, 240, 246), outline=INK, width=int(7 * s))
    if opened:
        d.rounded_rectangle((cx - 108 * s, cy - 215 * s, cx + 108 * s, cy + 215 * s), int(18 * s), fill=(255, 250, 205))
        for y in (-70, 70): d.line([(cx - 104 * s, cy + y * s), (cx + 104 * s, cy + y * s)], fill=(150, 160, 175), width=int(6 * s))
        pill(d, cx, cy + 30 * s, item, 40 * s, INK, WHITE, pad=14)
    else:
        d.line([(cx - 126 * s, cy - 70 * s), (cx + 126 * s, cy - 70 * s)], fill=INK, width=int(6 * s))
        for y in (-140, 10): d.line([(cx + 90 * s, cy + y * s), (cx + 90 * s, cy + (y + 55) * s)], fill=INK, width=int(12 * s))
def tap(d, cx, cy, s, t):
    d.rounded_rectangle((cx - 22 * s, cy - 110 * s, cx + 22 * s, cy + 60 * s), int(12 * s), fill=(190, 200, 212)); d.rounded_rectangle((cx - 130 * s, cy - 110 * s, cx + 22 * s, cy - 70 * s), int(16 * s), fill=(190, 200, 212))
    d.ellipse((cx - 124 * s, cy - 50 * s + (t * 160 % 90) * s, cx - 104 * s, cy - 26 * s + (t * 160 % 90) * s), fill=(150, 210, 255))
SCHED = [("السبت", RED), ("الأحد", YEL), ("الاثنين", GRN), ("الثلاثاء", (120, 170, 255))]
def sched(d, cx, cy, n, s=1.0):
    card(d, (cx - 250 * s, cy - 210 * s, cx + 250 * s, cy + 210 * s), fill=WHITE, r=24)
    for i, (w, c) in enumerate(SCHED[:n]): pill(d, cx, cy + (-145 + i * 97) * s, w, 46 * s, INK, c, pad=20)

R[517] = dict(n=517, cat="أصحاب مشاريع", tag="كريم صاحب عُمَر · المخزن", bg=(REDB, NAVY, PURP),
  hook=("البن خلص", "وانت مش عارف؟"),
  v0=lambda im, d, t: (sack(d, CX - 150, 960, .95, empty=True), person(d, CX + 170, 980, .46, "كريم", t, mood="shock")),
  v1=lambda im, d, t: (bubble(d, CX, 580, "فاضل كام كيس بن؟", k=pop(t, 0)), person(d, CX, 930, .5, "كريم", t, talking=t > 1.4, mood="proud")),
  c1=[(0, ["عُمَر", "سأل", "كريم"], ()), (1.4, ["قاله:", "كتير", "جداً"], ("جداً",))],
  v2=lambda im, d, t: (sack(d, CX - 160, 800, 1.1, empty=t > .9), person(d, CX + 190, 960, .42, "كريم", t, mood="shock" if t > .9 else "calm")),
  c2=[(0, ["فتح", "المخزن"], ()), (1.2, ["كيس", "واحد…", "فاضي"], ("فاضي",))],
  end=GIFT("جرد مخزنك في 10 دقايق"),
  sfx=[("م:بونك", (0, 0.0), -6, "بونك"), ("بوب", (1, .1), -12, "بوب"), ("باب", (2, .1), -6, "باب المخزن")],
  why=[("خلص", "الكيس وقع"), ("سأل", "السؤال"), ("المخزن", "الباب اتفتح")])
R[516] = dict(n=516, cat="طلبة", tag="نور أخت عُمَر · جدول المذاكرة", bg=(PURP, TEAL, REDB),
  hook=("الجدول خد منك", "اليوم كله؟"),
  v0=lambda im, d, t: (sched(d, CX - 90, 950, 4, .85), person(d, CX + 230, 1100, .32, "نور", t, mood="tired")),
  v1=lambda im, d, t: (sched(d, CX, 700, 1 + min(3, int(t / .5))), person(d, CX, 1050, .34, "نور", t, mood="proud")),
  c1=[(0, ["5", "ساعات", "تلوين"], ("5",)), (1.4, ["وطلع", "شكله", "تحفة"], ("تحفة",))],
  v2=lambda im, d, t: (clock(d, CX, 660, 150, 11, min(59, t * 50)), person(d, CX, 1010, .42, "نور", t, mood="shock" if t > 1.1 else "calm")),
  c2=[(0, ["ووقت", "المذاكرة؟"], ()), (1.2, ["خلص"], ("خلص",))],
  end=GIFT("جدول مذاكرة في 5 دقايق"),
  sfx=[("م:بوينج", (0, 0.0), -6, "بوينج"), ("قلم", (1, .2), -11, "قلم"), ("م:خربشة_أسطوانة", (2, 1.1), -6, "خربشة أسطوانة")],
  why=[("اليوم كله", "الألوان خلصت"), ("تلوين", "القلم شغال"), ("خلص", "الوقت وقف")])
R[801] = dict(n=801, cat="أصحاب مشاريع", tag="كريم صاحب عُمَر · صور البرجر", bg=(NAVY, PURP, TEAL),
  hook=("صوّرت 90 صورة", "ونزّلت المهزوزة؟"),
  v0=lambda im, d, t: photo(d, CX, 975, 620, 450, 1.7, shake=34 + 6 * math.sin(t * 30)),
  v1=lambda im, d, t: (photo(d, CX + (int(t / .12) % 3 - 1) * 14 if t < 1.3 else CX, 690, 420, 330, 1.2), pill(d, CX, 890, f"{min(90, 1 + int(t / 1.3 * 89))} / 90", 46, INK, YEL, rtl=False), person(d, CX, 1080, .3, "كريم", t)),
  c1=[(0, ["من", "كل", "الزوايا"], ()), (1.4, ["والبرجر", "برد"], ("برد",))],
  v2=lambda im, d, t: (photo(d, CX, 680, 420, 330, 1.2, shake=26), bubble(d, CX, 910, "بكام؟", k=pop(t, 1.0)), person(d, CX, 1090, .28, "كريم", t, mood="shock" if t > 1 else "proud")),
  c2=[(0, ["المهزوزة", "نزلت"], ()), (1.2, ["وأول", "كومنت:", "بكام؟"], ("بكام؟",))],
  end=GIFT("5 ردود جاهزة على «بكام؟»"),
  sfx=[("م:صفعة", (0, 0.0), -6, "صفعة"), ("كليك", (1, .1), -12, "كليك"), ("كليك", (1, .6), -13, None), ("م:بونك", (2, 1.0), -6, "بونك")],
  why=[("المهزوزة", "الصدمة"), ("الزوايا", "بيصوّر"), ("90", "لسه بيصوّر"), ("بكام", "السؤال المعتاد")])
R[803] = dict(n=803, cat="يوميات", tag="عُمَر بعد الخناقة", bg=(REDB, NAVY, TEAL),
  hook=("كسبت الخناقة", "وانت لوحدك؟"),
  v0=lambda im, d, t: (d.line([(CX, 730), (CX, 1210)], fill=WHITE, width=8), pill(d, CX - 185, 785, "ساعتها", 40, INK, WHITE), pill(d, CX + 185, 785, "دلوقتي", 40, INK, YEL),
                       person(d, CX - 185, 1000, .4, "عُمَر", t, mood="shock"), person(d, CX + 185, 1000, .4, "عُمَر", t, talking=True)),
  v1=lambda im, d, t: (person(d, CX - 190, 860, .46, "زياد", t, talking=t < 1.3), person(d, CX + 190, 860, .46, "عُمَر", t, mood="shock"), bubble(d, CX, 570, "…", k=pop(t, 1.2))),
  c1=[(0, ["ساعة", "الخناقة"], ()), (1.4, ["قال:", "ماشي"], ("ماشي",))],
  v2=lambda im, d, t: (tap(d, CX + 200, 860, 1.3, t), person(d, CX - 150, 900, .5, "عُمَر", t, talking=True), bubble(d, CX - 40, 570, "وأنا مش هسكت!", k=pop(t, .4))),
  c2=[(0, ["بعد", "ساعتين"], ()), (1.2, ["كسب", "الحنفية"], ("الحنفية",))],
  end=END("إيه الرد اللي جالك متأخر؟"),
  sfx=[("م:بووم", (0, 0.0), -6, "بووم"), ("صرصار", (1, 1.2), -11, "صرصار"), ("تصفيق", (2, 1.1), -6, "تصفيق المواعين")],
  why=[("الخناقة", "بداية الجولة"), ("ماشي", "سكوت"), ("كسب", "المواعين بتسقف")])
R[518] = dict(n=518, cat="مديرين", tag="عُمَر ومديره · تسليم الشغل", bg=(TEAL, REDB, NAVY),
  hook=("شغلك كله", "في دماغ واحد؟"),
  v0=lambda im, d, t: (person(d, CX, 1090, .46, "زياد", t, mood="proud"), [pill(d, CX + x, y, w, 40, INK, WHITE) for x, y, w in ((-200, 850, "الملفات"), (0, 780, "الباسوردات"), (200, 850, "الخطوات"))]),
  v1=lambda im, d, t: (bubble(d, CX, 570, "الشغل ده بيتعمل إزاي؟", k=pop(t, 0)), person(d, CX - 190, 900, .46, "المدير", t, talking=t < 1.3), person(d, CX + 190, 900, .46, "عُمَر", t, talking=t > 1.3)),
  c1=[(0, ["المدير", "سأل"], ()), (1.4, ["اسأل", "محمود"], ("محمود",))],
  v2=lambda im, d, t: (paper(d, CX, 640, 420, 270, "محمود", ["في إجازة", "والموبايل مقفول"][: 1 + (t > .6)]), person(d, CX - 180, 980, .4, "المدير", t, mood="shock"), person(d, CX + 180, 980, .4, "عُمَر", t, mood="tired")),
  c2=[(0, ["ومحمود؟"], ()), (1.2, ["في", "إجازة", "أسبوعين"], ("أسبوعين",))],
  end=GIFT("ورقة تسليم شغل من 5 سطور"),
  sfx=[("م:بوينج", (0, 0.0), -6, "بوينج"), ("احم", (1, .2), -11, "احم"), ("م:صدمة", (2, .1), -6, "صدمة")],
  why=[("دماغ", "الدماغ اتملت"), ("سأل", "المدير دخل"), ("ومحمود", "الكرسي فاضي")])
R[520] = dict(n=520, cat="مدرسين", tag="الأستاذ سيد خال عُمَر · خامس فصل", bg=(NAVY, PURP, REDB),
  hook=("بتعيد نفس الشرح", "خمس مرات؟"),
  v0=lambda im, d, t: (paper(d, CX - 130, 950, 330, 400, "الدرس", ["فصل 1", "فصل 2", "فصل 3"]), person(d, CX + 200, 980, .42, "الأستاذ سيد", t, mood="tired")),
  v1=lambda im, d, t: (pill(d, CX, 580, f"الفصل {min(5, 1 + int(t / .35))}", 64, INK, YEL), person(d, CX, 900, .54, "الأستاذ سيد", t, talking=True, mood="tired" if t > 1.4 else "calm")),
  c1=[(0, ["نفس", "الكلام"], ()), (1.4, ["لحد", "ما", "صوته", "راح"], ("راح",))],
  v2=lambda im, d, t: (bubble(d, CX, 570, "هو إحنا بدأنا؟", k=pop(t, .9)), person(d, CX - 180, 900, .46, "الأستاذ سيد", t, mood="shock" if t > 1 else "tired"), person(d, CX + 190, 940, .4, "نور", t, talking=t > .9)),
  c2=[(0, ["وطالبة", "سألت"], ()), (1.4, ["هو", "إحنا", "بدأنا؟"], ("بدأنا؟",))],
  end=GIFT("خطة حصة تتكتب مرة واحدة"),
  sfx=[("م:بووم", (0, 0.0), -6, "بووم"), ("احم", (1, 1.3), -11, "احم"), ("م:صفعة", (2, 1.0), -6, "صفعة")],
  why=[("خمس", "الفصل الخامس"), ("صوته", "صوته راح"), ("بدأنا", "الضربة")])
R[709] = dict(n=709, cat="يوميات", tag="عُمَر والتلاجة", bg=(PURP, NAVY, TEAL),
  hook=("بتفتح التلاجة", "كل شوية؟"),
  v0=lambda im, d, t: (fridge(d, CX - 130, 960, .95), person(d, CX + 190, 1000, .42, "عُمَر", t)),
  v1=lambda im, d, t: (fridge(d, CX - 140, 790, 1.0, opened=int(t / .35) % 2 == 0), person(d, CX + 190, 900, .44, "عُمَر", t, mood="tired" if t > 1.4 else "calm"), pill(d, CX + 190, 580, f"المرة {min(7, 1 + int(t / .22))}", 46, INK, YEL)),
  c1=[(0, ["فتحها", "7", "مرات"], ("7",)), (1.6, ["ومفيش", "جديد"], ("جديد",))],
  v2=lambda im, d, t: (fridge(d, CX - 140, 790, 1.0, opened=1), person(d, CX + 190, 900, .44, "عُمَر", t, mood="proud" if t > 1.2 else "tired")),
  c2=[(0, ["المرة", "التامنة"], ()), (1.2, ["رضي", "بالجبنة"], ("بالجبنة",))],
  end=END("بتفتح التلاجة كام مرة في اليوم؟"),
  sfx=[("باب", (0, 0.0), -6, "باب التلاجة"), ("كليك", (1, .4), -12, "كليك"), ("ختم", (2, 1.2), -6, "ختم")],
  why=[("التلاجة", "الباب"), ("7", "بيفتح ويقفل"), ("بالجبنة", "القرار اتختم")])
R[710] = dict(n=710, cat="يوميات", tag="العيلة والجمعية", bg=(TEAL, REDB, PURP),
  hook=("دورك في الجمعية", "ضاع؟"),
  v0=lambda im, d, t: (paper(d, CX - 120, 930, 380, 320, "دور الشهر ده", ["؟؟؟"]), person(d, CX + 210, 1000, .4, "عُمَر", t, mood="shock")),
  v1=lambda im, d, t: ([bubble(d, CX + (-200, 0, 200)[i], 580 + (i % 2) * 105, "دوري أنا!", k=pop(t, i * .4)) for i in range(3)], person(d, CX - 210, 940, .4, "ماما", t, talking=True), person(d, CX, 960, .4, "عُمَر", t, talking=t > .4), person(d, CX + 210, 940, .4, "كريم", t, talking=t > .8)),
  c1=[(0, ["الدور", "على", "مين؟"], ()), (1.4, ["3", "قالوا:", "أنا"], ("3",))],
  v2=lambda im, d, t: (paper(d, CX, 660, 420, 320, "كشكول الجمعية", ["عند خالتي"] if t > 1.1 else []), person(d, CX - 170, 1000, .38, "ماما", t), person(d, CX + 170, 1000, .38, "عُمَر", t, mood="shock" if t > 1.1 else "calm")),
  c2=[(0, ["والكشكول", "فين؟"], ()), (1.2, ["عند", "خالتي"], ("خالتي",))],
  end=END("مين اللي بيمسك الجمعية عندكم؟"),
  sfx=[("م:صدمة", (0, 0.0), -6, "صدمة"), ("بوب", (1, .4), -12, "بوب"), ("م:بونك", (2, 1.1), -6, "بونك")],
  why=[("ضاع", "الدور راح"), ("مين", "الكل بيتكلم"), ("خالتي", "الضربة")])
M.CHATS[708] = dict(n=708, cat="يوميات", who="ماما", bg=PURP, hook=("بتدوّر على صورة", "من ساعة؟"),
  msgs=[(0, "ابعتلي صورة العيد", False), (2.6, "ثانية واحدة", True), (4.2, "لقيتها؟", False), (5.6, "لقيت صورة بطاطس", True)], punch=(6.9, "من 9,000 صورة"),
  end=END("كام صورة على موبايلك؟"),
  sfx=[("م:بوينج", 2.6, -6, "بوينج"), ("بوب", 4.2, -12, "بوب"), ("م:صفعة", 6.9, -6, "صفعة")], why=[("ثانية", "الكذبة المعتادة"), ("لقيتها", "رسالة"), ("9,000", "الضربة")])
M.CHATS[802] = dict(n=802, cat="فريلانسرز", who="العميل", bg=TEAL, hook=("كتبت صفحة", "ورد عليك بصباع؟"),
  msgs=[(0, "ده شرح المشروع كامل", True), (2.6, "وفيه 3 أسئلة مهمة", True), (3.9, "مستني رأيك", True), (5.5, M.THUMB, False)], punch=(6.9, "ده موافق ولا زعلان؟"),
  end=END("إيه أقصر رد جالك؟"),
  sfx=[("كيبورد", 2.6, -11, "كيبورد"), ("م:بونك", 5.5, -6, "بونك"), ("م:صدمة", 6.9, -6, "صدمة")], why=[("3 أسئلة", "بيكتب"), ("الصباع", "الرد وصل"), ("موافق", "الحيرة")])
IDS = [517, 708, 516, 801, 803, 518, 802, 520, 709, 710]; M.V3 |= set(IDS)

if __name__ == "__main__":
    out, vdir = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    lines = {int(l.split("|")[0]): l.strip().split("|", 1)[1] for f in (SCRIPT, SCRIPT.replace("v3_week_2027-01-06", "v3_fix_803")) for l in open(f, encoding="utf-8") if "|" in l and not l.startswith("#")}      # الإعادة بتكسب
    lines[803] = lines.pop(8032)      # السطر اللي عدّى فحص النطق (voice/out/v3_fix_803)، وبيتسجل بـ 803.wav في فولدر الصوت
    for n in [int(x) for x in sys.argv[3:]] or IDS: M.make_v3(n, os.path.join(out, f"{n}.mp4"), vdir, lines[n])
