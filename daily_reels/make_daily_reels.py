# ريلز «يوميات» 7xx (طلب محمد 2026-12-23: قلّل الـ CV وخد الفكرة لمنطقة تانية خالص).
# مواقف البيت والعيلة والموبايل: مافيش وظايف ولا CV ولا خدمة بعينها، والنهاية بالشعار وسؤال كومنت من القصة نفسها.
# عُمَر هنا بني آدم (هودي برتقالي) مش ورقة CV. نفس قالب المظلة (11 ث) + الراوي + كارت اسم المؤثر، من غير موسيقى.
# الاستخدام: python3 make_daily_reels.py <out_dir> <voice_lines_dir> [701 ...]
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = "/mnt/project-files/مظلة/ريلز"
sys.path.insert(0, LIB)
import make_umbrella_reels as U
from make_umbrella_reels import *

# ---------- شخصيات البيت (مصطنعة) ----------
U.CAST.update({"ماما": ((150, 60, 120), "scarf"), "عُمَر": ((255, 122, 47), "hoodie")})
_person = U.person
def person(d, cx, cy, s, who, t=0.0, **kw):
    _person(d, cx, cy, s, who, t, **kw)
    if who == "ماما":      # طرحة حوالين الوش
        c = (120, 200, 190)
        d.chord((cx - 124 * s, cy - 200 * s, cx + 124 * s, cy + 10 * s), 180, 360, fill=c)
        for sx in (-1, 1): d.polygon([(cx + sx * 124 * s, cy - 100 * s), (cx + sx * 84 * s, cy - 100 * s), (cx + sx * 74 * s, cy + 40 * s), (cx + sx * 130 * s, cy + 90 * s)], fill=c)
        d.rounded_rectangle((cx - 128 * s, cy + 42 * s, cx + 128 * s, cy + 120 * s), int(34 * s), fill=c)
    if who == "عُمَر":      # هودي + علامة الصح بتاعة اللوجو
        d.arc((cx - 100 * s, cy + 10 * s, cx + 100 * s, cy + 110 * s), 0, 180, fill=(200, 85, 20), width=int(16 * s))
        d.line([(cx - 38 * s, cy + 200 * s), (cx - 8 * s, cy + 230 * s), (cx + 46 * s, cy + 165 * s)], fill=WHITE, width=int(18 * s), joint="curve")
U.person = person

def pot(d, cx, cy, s, fill=(190, 196, 208)):
    d.rounded_rectangle((cx - 90 * s, cy - 50 * s, cx + 90 * s, cy + 70 * s), int(22 * s), fill=fill, outline=INK, width=int(7 * s))
    d.rounded_rectangle((cx - 104 * s, cy - 72 * s, cx + 104 * s, cy - 46 * s), int(12 * s), fill=fill, outline=INK, width=int(7 * s))
    d.ellipse((cx - 16 * s, cy - 98 * s, cx + 16 * s, cy - 68 * s), fill=INK)
    for sx in (-1, 1): d.arc((cx + sx * 100 * s - 24 * s, cy - 20 * s, cx + sx * 100 * s + 24 * s, cy + 28 * s), 0, 360, fill=INK, width=int(8 * s))
def washer(d, cx, cy, s, t=0.0):
    x = cx + (6 * math.sin(t * 60) if t < .5 else 0)
    d.rounded_rectangle((x - 170 * s, cy - 200 * s, x + 170 * s, cy + 200 * s), int(24 * s), fill=(236, 240, 246), outline=INK, width=int(9 * s))
    d.ellipse((x - 110 * s, cy - 90 * s, x + 110 * s, cy + 130 * s), fill=(120, 170, 210), outline=INK, width=int(12 * s))
    d.rounded_rectangle((x - 140 * s, cy - 175 * s, x - 20 * s, cy - 125 * s), int(10 * s), fill=INK)
    d.ellipse((x + 90 * s, cy - 175 * s, x + 135 * s, cy - 130 * s), fill=RED)
def lock(d, cx, cy, label, bad=False):
    card(d, (cx - 300, cy - 90, cx + 300, cy + 90), fill=WHITE, r=30)
    d.rounded_rectangle((cx - 300, cy - 90, cx + 300, cy + 90), 30, outline=RED if bad else GRN, width=9)
    txt(d, (cx, cy), label, 50, INK, WHITE, sw=0)

END = lambda ask: [(.15, "pill_w", "أي حاجة رقمية تاعباك"), (.4, "text", "قولّي عايز إيه.."), (.7, "pill_ink", ask)]
R = U.R
R[701] = dict(n=701, cat="يوميات", tag="نور وماما · وصفة المحشي", bg=(REDB, TEAL, PURP),
  hook=("وصفة ماما بالظبط:", "«رشّة كده بالنظر»"),
  v0=lambda im, d, t: (person(d, CX, 930, .6, "ماما", t, talking=True), pot(d, CX + 270, 1080, .8)),
  v1=lambda im, d, t: (bubble(d, CX + 60, 560, "الملح قد إيه؟", me=True, k=pop(t, 0)), bubble(d, CX - 60, 690, "لحد ما تحسّي", k=pop(t, 1.4)), person(d, CX - 190, 940, .48, "نور", t, talking=t < 1.2, mood="shock" if t > 1.9 else "calm"), person(d, CX + 190, 940, .48, "ماما", t, talking=t > 1.4)),
  c1=[(0, ["نور:", "الملح", "قد", "إيه؟"], ()), (1.4, ["ماما:", "لحد", "ما", "تحسّي"], ("تحسّي",))],
  v2=lambda im, d, t: (pot(d, CX, 730, 1.9), person(d, CX - 250, 1010, .38, "نور", t, mood="tired"), person(d, CX + 250, 1010, .38, "ماما", t, talking=t > 1.3)),
  c2=[(0, ["ويستوي", "إمتى؟"], ()), (1.3, ["لما", "ريحتها", "تنادي"], ("تنادي",))],
  end=END("اكتب أغرب مقاس قالته ماما"),
  sfx=[("م:بوينج", (0, 0.0), -6, "بوينج"), ("قلم", (1, .2), -11, "قلم"), ("شهقة", (1, 1.9), -12, "شهقة"), ("م:بونك", (2, .2), -6, "بونك")],
  why=[("بالنظر", "مقاس مالوش وجود"), ("قد إيه", "نور بتكتب"), ("تحسّي", "نور اتخضت"), ("إمتى", "السؤال وقع")])
R[702] = dict(n=702, cat="يوميات", tag="عُمَر وجروب العيلة", bg=(NAVY, PURP, REDB),
  hook=("جروب العيلة: 214 رسالة", "علشان عزومة الجمعة"),
  v0=lambda im, d, t: (person(d, CX, 960, .55, "عُمَر", t, mood="shock"), pill(d, CX + 215, 800, str(min(214, 90 + int(t * 110))), 62, WHITE, RED)),
  v1=lambda im, d, t: (bubble(d, CX + 40, 540, "مين هيجيب إيه؟", me=True, k=pop(t, 0)), bubble(d, CX - 70, 655, "أنا هجيب رز", k=pop(t, .6)), bubble(d, CX - 20, 770, "صباح الورد للجميع", k=pop(t, 1.4)), bubble(d, CX - 70, 885, "وأنا كمان رز", k=pop(t, 2.0)), person(d, CX + 250, 1040, .3, "عُمَر", t, mood="tired")),
  c1=[(0, ["عُمَر:", "مين", "هيجيب", "إيه؟"], ()), (1.4, ["«صباح", "الورد", "للجميع»"], ("الورد",))],
  v2=lambda im, d, t: [pot(d, CX + (i % 4 - 1.5) * 185 + (92 if i > 3 else 0), 690 + (i // 4) * 210, .8) for i in range(min(7, 1 + int(t / .16)))],
  c2=[(0, ["يوم", "الجمعة:"], ()), (1.3, ["7", "حلل", "رز", "ومفيش", "لحمة"], ("لحمة",))],
  end=END("منشن اللي بيجيب رز كل مرة"),
  sfx=[("هزة_موبايل", (0, 0.0), -6, "هزة موبايل"), ("بوب", (1, .6), -12, "بوب"), ("بوب", (1, 2.0), -13, None), ("خبطة", (2, .1), -11, "خبطة حلل"), ("م:بونك", (2, 2.6), -6, "بونك")],
  why=[("214", "الموبايل مابيسكتش"), ("رز", "رسالة"), ("رز", "رسالة تانية"), ("الجمعة", "الحلل نزلت"), ("لحمة", "ضربة الإفيه")])
R[703] = dict(n=703, cat="يوميات", tag="كريم والباسورد", bg=(REDB, NAVY, TEAL),
  hook=("الباسورد غلط", "للمرة الخامسة"),
  v0=lambda im, d, t: (lock(d, CX, 830, "* * * * * *", bad=True), person(d, CX, 1060, .32, "كريم", t, mood="shock")),
  v1=lambda im, d, t: (lock(d, CX, 640, "اسم القطة؟" if t < .8 else "اسم القطة 1؟" if t < 1.5 else "كلمة سر جديدة", bad=t < 1.5), person(d, CX, 950, .5, "كريم", t, mood="tired" if t < 1.5 else "calm")),
  c1=[(0, ["كريم", "جرّب", "كل", "حاجة"], ()), (1.5, ["قال", "أعمل", "واحد", "جديد"], ("جديد",))],
  v2=lambda im, d, t: (lock(d, CX, 640, "دي كلمة السر القديمة", bad=True), person(d, CX, 950, .5, "كريم", t, mood="shock")),
  c2=[(0, ["والجديد؟"], ()), (1.2, ["طلع", "هو", "القديم"], ("القديم",))],
  end=END("بتنسى الباسورد كام مرة في الشهر؟"),
  sfx=[("م:غلط", (0, 0.0), -6, "غلط"), ("كيبورد", (1, .2), -11, "كيبورد"), ("إيرور", (1, .8), -13, None), ("م:صدمة", (2, 0.0), -6, "صدمة")],
  why=[("غلط", "رفض"), ("جرّب", "بيكتب"), ("القطة 1", "رفض تاني"), ("والجديد", "اتصدم")])
R[704] = dict(n=704, cat="يوميات", tag="عُمَر والغسالة", bg=(TEAL, NAVY, REDB),
  hook=("الغسالة وقفت", "والضمان فين؟"),
  v0=lambda im, d, t: (washer(d, CX, 960, .95, t), person(d, CX + 270, 1050, .3, "عُمَر", t, mood="shock")),
  v1=lambda im, d, t: ([paper(d, CX - 60 + i * 24, 700 - i * 14, 420, 320, None, []) for i in range(1 + min(5, int(t / .35)))], txt(d, (CX + 20, 680), "ضمان راديو" if t < 1.4 else "فاتورة 2009", 50, INK, WHITE, sw=0), person(d, CX, 1020, .4, "عُمَر", t, mood="tired")),
  c1=[(0, ["عُمَر", "فتح", "درج", "الورق"], ()), (1.4, ["فيه", "كل", "حاجة", "إلا", "هو"], ("إلا",))],
  v2=lambda im, d, t: (paper(d, CX, 700, 460, 340, "ضمان الغسالة", ["ساري سنتين"]), pill(d, CX, 760, "خلصان", 80, WHITE, RED, k=pop(t, .75)), person(d, CX, 1040, .38, "عُمَر", t, mood="calm" if t < .75 else "shock")),
  c2=[(0, ["وأخيراً", "لقاه"], ()), (1.2, ["خلصان", "من", "امبارح"], ("امبارح",))],
  end=END("منشن اللي عنده درج الورق ده"),
  sfx=[("م:تكسير_إزاز", (0, 0.0), -6, "حاجة اتكسرت"), ("تقليب_ورق", (1, .2), -11, "تقليب ورق"), ("لمعة", (2, .1), -12, "لمعة"), ("ختم", (2, .75), -6, "ختم")],
  why=[("وقفت", "العطل"), ("الورق", "بيدوّر"), ("لقاه", "فرحة ثانية"), ("خلصان", "الختم نزل")])

if __name__ == "__main__":
    os.environ.setdefault("VOICE_SCRIPT", os.path.join(HERE, "..", "voice", "scripts", "daily_701_704.txt"))
    if len(sys.argv) < 4: sys.argv += ["701", "702", "703", "704"]
    runpy.run_path(os.path.join(LIB, "make_umbrella_reels_voice.py"), run_name="__main__")
