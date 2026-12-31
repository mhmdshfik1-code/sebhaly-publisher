"""ريلز أسبوع 13–19/1/2027 (10 ريلز) بقالب v4. أفكار 804–806 من الكشّاف (v3/كشاف/2026-12-31.md)، والباقي مواقف جديدة.
python3 daily_reels/v4.py <out_dir> 711 521 ...   البدايات الـ 3 وسبب المشاركة لكل ريل في v3/بدايات_2027-01-13.md
كل الأسامي والبيانات مصطنعة، ومن غير موسيقى."""
import make_daily_reels as M
from make_daily_reels import *

# ---------- رسايل بترسم حاجة بدل النص: (d، شمال الفقاعة، نص ارتفاعها، k) ----------
def msg_street(d, x, y, k):      # صورة شارع متصورة من ورا سور بلكونة
    w, h = 300 * k, 118 * k; y += 14; d.rounded_rectangle((x, y - 60, x + w, y - 60 + h), 18, fill=(150, 200, 235), outline=CHAT, width=8)
    if k < .9: return
    for i, (bx, bh) in enumerate(((22, 58), (88, 44), (150, 66), (222, 50))): d.rectangle((x + bx, y + 20 - bh, x + bx + 52, y + 20), fill=((210, 150, 90), (190, 120, 110), (170, 140, 190), (200, 170, 110))[i])
    d.rectangle((x + 9, y + 18, x + w - 9, y + h - 69), fill=(90, 95, 110))
    d.line([(x + 9, y + 12), (x + w - 9, y + 12)], fill=INK, width=8)
    for i in range(9): d.line([(x + 24 + i * 32, y + 12), (x + 24 + i * 32, y + h - 69)], fill=INK, width=6)
def msg_voice(d, x, y, k):       # فويس 7 دقايق
    d.rounded_rectangle((x, y - 44, x + 430 * k, y + 44), 36, fill=CHAT)
    if k < .9: return
    d.polygon([(x + 28, y - 20), (x + 28, y + 20), (x + 60, y)], fill=INK)
    for i in range(16): hh = 8 + (i * 37 % 23); d.line([(x + 88 + i * 13, y - hh), (x + 88 + i * 13, y + hh)], fill=INK, width=6)
    txt(d, (x + 362, y), "7:00", 40, INK, WHITE, sw=0)
def msg_flower(d, x, y, k):      # وردة
    d.rounded_rectangle((x, y - 58, x + 130 * k, y + 58), 30, fill=CHAT)
    if k < .9: return
    cx = x + 65; d.line([(cx, y), (cx, y + 48)], fill=(60, 150, 80), width=8); d.ellipse((cx + 2, y + 18, cx + 34, y + 34), fill=(60, 150, 80))
    for a in range(6): px, py = cx + 20 * math.cos(a * math.pi / 3), y - 16 + 20 * math.sin(a * math.pi / 3); d.ellipse((px - 15, py - 15, px + 15, py + 15), fill=(230, 60, 90))
    d.ellipse((cx - 12, y - 28, cx + 12, y - 4), fill=(255, 205, 90))
def note(s):                     # سطر حالة في نص الشات، زي «شافها 5»
    return lambda d, x, y, k: pill(d, CX, y, s, 36, WHITE, (70, 80, 110), k=k, pad=22)

# ---------- رسومات ----------
def heater(d, cx, cy, s, full=1.0):
    d.rounded_rectangle((cx - 110 * s, cy - 190 * s, cx + 110 * s, cy + 190 * s), int(60 * s), fill=(238, 242, 247), outline=INK, width=int(8 * s))
    d.rounded_rectangle((cx - 28 * s, cy - 120 * s, cx + 28 * s, cy + 90 * s), int(20 * s), fill=(200, 208, 220), outline=INK, width=int(5 * s))
    h = 200 * s * full
    if h > 12: d.rounded_rectangle((cx - 22 * s, cy + 86 * s - h, cx + 22 * s, cy + 86 * s), int(14 * s), fill=RED)
    d.ellipse((cx - 16 * s, cy + 120 * s, cx + 16 * s, cy + 152 * s), fill=RED if full > .3 else (150, 160, 175))
def dishes(d, cx, cy, s, n):
    for i in range(n): d.ellipse((cx - 110 * s, cy - i * 26 * s - 24 * s, cx + 110 * s, cy - i * 26 * s + 24 * s), fill=WHITE, outline=(120, 170, 210), width=int(7 * s))
def cal(d, cx, cy, word, s=1.0, n=None):
    card(d, (cx - 190 * s, cy - 150 * s, cx + 190 * s, cy + 150 * s), fill=WHITE, r=24); d.rounded_rectangle((cx - 190 * s, cy - 150 * s, cx + 190 * s, cy - 80 * s), 24, fill=RED)
    txt(d, (cx, cy + 25 * s), word, 74 * s, INK, WHITE, sw=0)
    if n: pill(d, cx + 180 * s, cy - 140 * s, str(n), 46 * s, INK, YEL, pad=18)
def rug(d, cx, cy, w, h):
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 10, fill=(170, 40, 50), outline=INK, width=5)
    d.rounded_rectangle((cx - w * .4, cy - h * .36, cx + w * .4, cy + h * .36), 8, outline=(250, 205, 100), width=max(4, int(w / 55)))
    d.polygon([(cx, cy - h * .25), (cx + w * .22, cy), (cx, cy + h * .25), (cx - w * .22, cy)], fill=(250, 205, 100))
    for i in range(int(h / 18)):
        for sx in (-1, 1): d.line([(cx + sx * w / 2, cy - h / 2 + 9 + i * 18), (cx + sx * (w / 2 + 14), cy - h / 2 + 9 + i * 18)], fill=WHITE, width=4)
def tea(d, cx, cy, s):
    d.polygon([(cx - 42 * s, cy - 70 * s), (cx + 42 * s, cy - 70 * s), (cx + 30 * s, cy + 40 * s), (cx - 30 * s, cy + 40 * s)], fill=(170, 80, 30), outline=INK)
    d.arc((cx + 26 * s, cy - 50 * s, cx + 70 * s, cy + 10 * s), 270, 90, fill=WHITE, width=int(9 * s))
def flyer(d, cx, cy, s, bad=False):
    card(d, (cx - 190 * s, cy - 230 * s, cx + 190 * s, cy + 230 * s), fill=(255, 244, 220), r=20); txt(d, (cx, cy - 170 * s), "عرض البرجر", 50 * s, RED, WHITE, sw=0)
    week2.burger(d, cx, cy - 15 * s, .95 * s); txt(d, (cx, cy + 165 * s), "01× ××× ××47", 44 * s, INK, WHITE, sw=0, **({"rtl": False} if "rtl" in txt.__code__.co_varnames else {}))
    if bad: d.ellipse((cx - 175 * s, cy + 118 * s, cx + 175 * s, cy + 212 * s), outline=RED, width=int(11 * s))
import week2

# ---------- مشاهد ----------
R[712] = dict(n=712, cat="يوميات", tag="عُمَر والسخّان", bg=(NAVY, TEAL, PURP),
  hook=("السخّان بيخلص", "قبل دورك؟"),
  v0=lambda im, d, t: (heater(d, CX - 160, 965, .95, .08), person(d, CX + 170, 980, .46, "عُمَر", t, mood="shock")),
  v1=lambda im, d, t: (heater(d, CX - 170, 800, 1.2, min(1, .1 + t / 2.4)), person(d, CX + 180, 930, .46, "عُمَر", t, mood="tired" if t > 1.4 else "calm"), clock(d, CX + 180, 610, 78, 9, t / 2.9 * 30)),
  c1=[(0, ["استنى", "نص", "ساعة"], ())],
  v2=lambda im, d, t: (heater(d, CX - 230, 760, .9, max(.05, 1 - t / 1.4)), dishes(d, CX + 20, 1080, 1.0, 1 + min(9, int(t / .16))), person(d, CX + 235, 940, .42, "ماما", t, mood="proud"), person(d, CX - 230, 1080, .3, "عُمَر", t, mood="shock" if t > 1.2 else "calm")),
  c2=[(0, ["خلصته", "على", "المواعين"], ())],
  end=END("تستحمل الساقعة ولا تستنى؟"),
  sfx=[("م:بونك", (0, 0.0), -6, "بونك"), ("كليك", (1, .3), -12, "كليك"), ("م:صدمة", (2, 1.2), -6, "صدمة")],
  why=[("السخّان", "المؤشر على الأحمر"), ("شغّل", "زرار السخّان"), ("المواعين", "الضربة")])
R[521] = dict(n=521, cat="فريلانسرز", tag="زياد صاحب عُمَر · الحساب", bg=(REDB, NAVY, PURP),
  hook=("فلوسك عند العميل", "من شهر؟"),
  v0=lambda im, d, t: (paper(d, CX - 150, 930, 340, 340, "الحساب", ["لسه"]), person(d, CX + 200, 980, .44, "زياد", t, mood="tired")),
  v1=lambda im, d, t: (bubble(d, CX + 60, 560, "الحساب إمتى؟", me=True, k=pop(t, 0)), bubble(d, CX - 60, 690, "بكره الصبح", k=pop(t, 1.3)), person(d, CX, 980, .5, "زياد", t, mood="proud" if t > 1.4 else "calm", talking=t < 1.2)),
  c1=[(0, ["بكره", "الصبح"], ())],
  v2=lambda im, d, t: (cal(d, CX, 690, "بكره", 1.1, n=min(4, 1 + int(t / .4))), person(d, CX, 1020, .42, "زياد", t, mood="shock" if t > 1.6 else "tired")),
  c2=[(0, ["4", "مرات"], ())],
  end=GIFT("3 رسايل تطلب بيهم حسابك"),
  sfx=[("م:بووم", (0, 0.0), -6, "بووم"), ("بوب", (1, 1.3), -12, "بوب"), ("م:خربشة_أسطوانة", (2, 1.2), -6, "خربشة أسطوانة")],
  why=[("شهر", "الورقة لسه مفتوحة"), ("بكره", "رد العميل"), ("بكره", "اتعادت تاني")])
R[522] = dict(n=522, cat="مدرسين", tag="الأستاذ سيد خال عُمَر · رسالة نص الليل", bg=(NAVY, PURP, REDB),
  hook=("ولي أمر بيكلّمك", "نص الليل؟"),
  v0=lambda im, d, t: (clock(d, CX - 180, 880, 140, 12, 0), person(d, CX + 170, 960, .5, "الأستاذ سيد", t, mood="tired")),
  v1=lambda im, d, t: (bubble(d, CX, 570, "ابني عمل إيه؟", k=pop(t, .9)), clock(d, CX - 240, 800, 85, 12, 0), person(d, CX + 60, 940, .52, "الأستاذ سيد", t, mood="shock" if t > 1 else "tired")),
  c1=[(0, ["ابني", "عمل", "إيه؟"], ())],
  v2=lambda im, d, t: (paper(d, CX - 150, 850, 360, 380, "الدفتر", ["أحمد", "منى", "علي"]), bubble(d, CX + 120, 560, "ده في مدرسة تانية", k=pop(t, 1.4)), person(d, CX + 200, 960, .44, "الأستاذ سيد", t, mood="shock" if t > 1.4 else "tired")),
  c2=[(0, ["مدرسة", "تانية"], ())],
  end=GIFT("رد محترم على رسايل الليل"),
  sfx=[("هزة_موبايل", (0, 0.0), -6, "هزة موبايل"), ("شهقة", (1, 1.0), -12, "شهقة"), ("م:صفعة", (2, 1.4), -6, "صفعة")],
  why=[("نص الليل", "الموبايل رن"), ("صحي", "اتخض"), ("تانية", "الضربة")])
R[407] = dict(n=407, cat="CV", tag="عُمَر في الإنترفيو · عن نفسك", bg=(REDB, NAVY, TEAL),
  hook=("سألوك عن نفسك", "ونسيت كل حاجة؟"),
  v0=lambda im, d, t: (bubble(d, CX - 60, 730, "كلّمنا عن نفسك", k=1.0), person(d, CX - 190, 970, .46, "المدير", t, talking=True), person(d, CX + 190, 970, .46, "عُمَر", t, mood="shock")),
  v1=lambda im, d, t: (bubble(d, CX + 40, 570, "أنا اتولدت يوم حد…", me=True, k=pop(t, .2)), person(d, CX - 190, 900, .46, "المدير", t), person(d, CX + 190, 900, .46, "عُمَر", t, talking=True, mood="proud")),
  c1=[(0, ["من", "يوم", "ما", "اتولد"], ())],
  v2=lambda im, d, t: (clock(d, CX, 620, 100, 10, t / 2.9 * 30), bubble(d, CX + 20, 800, "وفي تالتة ابتدائي…", me=True, k=pop(t, 1.2)), person(d, CX - 200, 1010, .38, "المدير", t, mood="tired"), person(d, CX + 200, 1010, .38, "عُمَر", t, talking=True, mood="proud")),
  c2=[(0, ["تالتة", "ابتدائي"], ())],
  end=GIFT("رد من 3 جمل على «كلّمنا عن نفسك»"),
  sfx=[("م:بوينج", (0, 0.0), -6, "بوينج"), ("احم", (1, .1), -11, "احم"), ("م:بونك", (2, 1.2), -6, "بونك")],
  why=[("نفسك", "السؤال نزل"), ("اتولد", "بيبدأ من الأول"), ("ابتدائي", "الضربة")])
R[714] = dict(n=714, cat="يوميات", tag="عُمَر وسجّادة النت", bg=(PURP, NAVY, REDB),
  hook=("طلبت من النت", "وجالك حاجة تانية؟"),
  v0=lambda im, d, t: (rug(d, CX - 150, 940, 130, 90), person(d, CX + 170, 970, .48, "عُمَر", t, mood="shock"), pill(d, CX - 150, 800, "الصورة: 3 متر", 42, INK, WHITE)),
  v1=lambda im, d, t: (rug(d, CX, 680, 520, 270), pill(d, CX + 190, 550, "نص السعر", 46, WHITE, RED, k=pop(t, .8)), person(d, CX, 1040, .38, "عُمَر", t, mood="proud")),
  c1=[(0, ["نص", "السعر"], ())],
  v2=lambda im, d, t: (rug(d, CX, 820, 230, 150), tea(d, CX, 800, 1.1) if t > 1.4 else None, person(d, CX - 220, 990, .42, "عُمَر", t, mood="shock"), person(d, CX + 220, 990, .42, "ماما", t, mood="proud")),
  c2=[(0, ["عليها", "الشاي"], ())],
  end=GIFT("5 حاجات تبص عليهم قبل ما تطلب"),
  sfx=[("م:صدمة", (0, 0.0), -6, "صدمة"), ("كليك", (1, .8), -12, "كليك"), ("م:بونك", (2, 1.4), -6, "بونك")],
  why=[("تانية", "الكرتونة اتفتحت"), ("طلب", "داس اطلب"), ("الشاي", "الضربة")])
R[806] = dict(n=806, cat="أصحاب مشاريع", tag="كريم صاحب عُمَر · ورق العرض", bg=(REDB, TEAL, NAVY),
  hook=("طبعت ألف ورقة", "ورقمك غلط؟"),
  v0=lambda im, d, t: (flyer(d, CX - 140, 965, .88, bad=True), person(d, CX + 210, 1000, .42, "كريم", t, mood="shock")),
  v1=lambda im, d, t: ([flyer(d, CX - 150 + i * 16, 790 - i * 12, .95) for i in range(1 + (0 if t < 1.4 else min(5, int((t - 1.4) / .15))))], person(d, CX + 220, 960, .42, "كريم", t, mood="proud")),
  c1=[(0, ["طبع", "ألف", "ورقة"], ())],
  v2=lambda im, d, t: (bubble(d, CX + 50, 570, "عايز برجر", me=True, k=pop(t, 0)), bubble(d, CX - 50, 700, "عندك غسالة إيه؟", k=pop(t, 1.3)), washer(d, CX - 190, 950, .6, 1.0), person(d, CX + 190, 980, .42, "كريم", t, mood="shock" if t > 1.4 else "calm")),
  c2=[(0, ["بيصلّح", "غسالات"], ())],
  end=GIFT("5 حاجات تراجعهم قبل الطباعة"),
  sfx=[("ختم", (0, 0.0), -6, "ختم"), ("تقليب_ورق", (1, .3), -11, "تقليب ورق"), ("م:بوينج", (2, 1.3), -6, "بوينج")],
  why=[("غلط", "الدايرة الحمرا"), ("طبع", "الورق طالع"), ("غسالات", "الضربة")])

# ---------- شات ----------
M.CHATS[711] = dict(n=711, cat="يوميات", who="زياد", bg=NAVY, hook=("صاحبك دايماً", "في السكة؟"),
  msgs=[(0, "انت فين؟", True), (2.6, "دقيقتين وأكون عندك", False), (4.0, "ابعت صورة المكان", True), (5.4, msg_street, False)], punch=(6.9, ""),
  end=END("أطول مرة استنيت حد قد إيه؟"),
  sfx=[("بوب", 2.6, -12, "بوب"), ("م:بوينج", 5.4, -11, "بوينج"), ("م:صفعة", 6.9, -6, "صفعة")], why=[("دقيقتين", "الكذبة المعتادة"), ("الشارع", "الصورة وصلت"), ("بلكونة", "الضربة")])
M.CHATS[713] = dict(n=713, cat="يوميات", who="عمتي", bg=PURP, hook=("بترد على الفويس", "من غير ما تسمعه؟"),
  msgs=[(0, msg_voice, False), (2.6, "حاضر", True), (4.0, "افتح الباب", False), (5.4, "هقعد عندك شهر", False)], punch=(6.9, ""),
  end=END("بتسمع الفويس ولا بترد حاضر؟"),
  sfx=[("بوب", 2.6, -12, "بوب"), ("خبطة", 4.0, -11, "خبط على الباب"), ("م:صدمة", 6.9, -6, "صدمة")], why=[("حاضر", "رد من غير ما يسمع"), ("الباب", "عمته وصلت"), ("شهر", "الضربة")])
M.CHATS[804] = dict(n=804, cat="طلبة", who="جروب المشروع", bg=TEAL, hook=("عليك مشروع جماعي", "وانت لوحدك؟"),
  msgs=[(0, "مين هيعرض؟", True), (2.6, note("شافها 5"), True), (4.0, msg_flower, False), (5.4, "كلنا جاهزين!", False)], punch=(6.9, ""),
  end=END("إيه أغرب عذر في شغل جماعي؟"),
  sfx=[("صرصار", 2.6, -11, "صرصار"), ("م:بوينج", 4.0, -11, "بوينج"), ("تصفيق", 6.9, -6, "تصفيق")], why=[("شافوا", "سكوت"), ("وردة", "الرد وصل"), ("أول صف", "الكل ظهر")])
M.CHATS[805] = dict(n=805, cat="مديرين", who="جروب الشغل", bg=REDB, hook=("رسالتك راحت", "للجروب الغلط؟"),
  msgs=[(0, "المدير قال نفس الكلام", True), (1.6, "3 مرات!", True), (2.6, note("الرسالة اتمسحت"), True), (4.0, "طب ودي الرابعة", False)], punch=(6.9, ""),
  end=END("إيه أسوأ رسالة راحت منك غلط؟"),
  sfx=[("كليك", 2.6, -11, "كليك"), ("شهقة", 4.0, -11, "شهقة"), ("م:بووم", 6.9, -6, "بووم")], why=[("مسحها", "داس مسح"), ("المدير", "شافها"), ("الرابعة", "الضربة")])
CUES = {711: [None, (1, 1), (2, 0), (2, 1)], 713: [None, (1, 1), (2, 0), (3, 0)], 804: [None, (1, 1), (2, 0), (3, 1)], 805: [None, (1, 1), (2, 1), (3, 1)]}
IDS = [711, 521, 806, 712, 804, 522, 407, 713, 805, 714]
