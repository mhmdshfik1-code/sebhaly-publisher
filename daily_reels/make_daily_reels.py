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

# ---------- أسبوع 30/12/2026: يوميات 705–707 + الفئات 511–515، بقواعد «الفريق v3»: الراوي في أول ثانيتين، وطلب واحد (سؤال مفتوح أو هدية في الكابشن) ----------
GIFT = lambda what: [(.15, "pill_w", what), (.4, "text", "الهدية في الكابشن"), (.7, "pill_ink", "احفظها")]   # الهدية نصها كامل في الكابشن (schedule_week1.py)
R[706] = dict(n=706, cat="يوميات", tag="عُمَر وأهداف السنة", bg=(PURP, NAVY, TEAL),
  hook=("أهدافك هي هي", "كل سنة"),
  v0=lambda im, d, t: (paper(d, CX - 160, 900, 280, 300, "2026", ["أصحى بدري", "أقرا كتاب"]), paper(d, CX + 160, 900, 280, 300, "2027", ["أصحى بدري", "أقرا كتاب"])),
  v1=lambda im, d, t: (paper(d, CX, 680, 440, 420, "أهداف السنة", ["أصحى بدري", "أتعلم سباحة", "أقرا كتاب"][: 1 + min(2, int(t / .5))]), person(d, CX, 1040, .36, "عُمَر", t)),
  c1=[(0, ["عُمَر", "فتح", "قايمة", "2026"], ()), (1.4, ["ولا", "واحدة", "عليها", "صح"], ("ولا",))],
  v2=lambda im, d, t: (paper(d, CX, 680, 440, 420, "أهداف 2026" if t < .7 else "أهداف 2027", ["أصحى بدري", "أتعلم سباحة", "أقرا كتاب"]), person(d, CX, 1040, .36, "عُمَر", t, mood="calm" if t > .7 else "tired")),
  c2=[(0, ["الحل؟"], ()), (1.2, ["غيّر", "الرقم", "وبس"], ("وبس",))],
  end=END("إيه الهدف اللي بيتنقل معاك؟"),
  sfx=[("م:خربشة_أسطوانة", (0, 0.0), -6, "خربشة أسطوانة"), ("تقليب_ورق", (1, .2), -11, "تقليب ورق"), ("ختم", (2, .6), -6, "ختم")],
  why=[("2026", "نفس القايمة"), ("فتح", "الورقة القديمة"), ("الحل", "السنة اتغيرت")])
R[707] = dict(n=707, cat="يوميات", tag="عُمَر والمنبّه", bg=(NAVY, REDB, PURP),
  hook=("بتصحى بعد", "كام منبّه؟"),
  v0=lambda im, d, t: (clock(d, CX + (8 * math.sin(t * 70)), 890, 150, 7, 0), person(d, CX + 250, 1060, .3, "عُمَر", t, mood="tired")),
  v1=lambda im, d, t: ([pill(d, CX + (i % 2 - .5) * 300, 540 + (i // 2) * 110, ("7:00", "7:01", "7:02", "7:03", "7:04", "7:05")[i], 52, INK, WHITE, k=pop(t, i * .22), rtl=False) for i in range(6)], person(d, CX, 1010, .42, "عُمَر", t, mood="tired")),
  c1=[(0, ["منبّه", "كل", "دقيقة"], ()), (1.4, ["وكله", "على", "الغفوة"], ("الغفوة",))],
  v2=lambda im, d, t: (person(d, CX - 230, 660, .34, "كريم", t, mood="shock"), person(d, CX, 660, .34, "ماما", t, mood="shock"), person(d, CX + 230, 660, .34, "زياد", t, mood="shock"), person(d, CX, 1010, .42, "عُمَر", 0.0, mood="tired")),
  c2=[(0, ["النتيجة:"], ()), (1.2, ["صحّى", "الجيران", "وهو", "نايم"], ("نايم",))],
  end=END("عندك كام منبّه؟"),
  sfx=[("هزة_موبايل", (0, 0.0), -6, "هزة موبايل"), ("كليك", (1, 1.4), -12, "كليك"), ("م:بوينج", (2, .1), -6, "بوينج")],
  why=[("منبّه", "الموبايل بيرن"), ("الغفوة", "داس غفوة"), ("النتيجة", "الجيران صحيوا")])
R[511] = dict(n=511, cat="طلبة", tag="نور أخت عُمَر · جروب الدفعة", bg=(REDB, NAVY, PURP),
  hook=("الامتحان بكره", "وانت تايه؟"),
  v0=lambda im, d, t: (person(d, CX, 940, .58, "نور", t, mood="shock"), pill(d, CX + 220, 790, "99", 60, WHITE, RED, rtl=False)),
  v1=lambda im, d, t: (bubble(d, CX - 40, 550, "من الفصل الأول", k=pop(t, 0)), bubble(d, CX + 40, 670, "لأ من التالت", k=pop(t, .7)), bubble(d, CX - 40, 790, "هو فيه امتحان؟", k=pop(t, 1.4)), person(d, CX, 1030, .36, "نور", t, mood="tired")),
  c1=[(0, ["كل", "واحد", "بيقول", "حاجة"], ()), (1.4, ["«هو", "فيه", "امتحان؟»"], ("امتحان؟»",))],
  v2=lambda im, d, t: (paper(d, CX, 680, 460, 380, "ورقة الامتحان", ["الجزء الملغي"]), person(d, CX, 1020, .38, "نور", t, mood="shock")),
  c2=[(0, ["وطلع", "الامتحان"], ()), (1.2, ["في", "الجزء", "اللي", "اتلغى"], ("اتلغى",))],
  end=GIFT("خطة ليلة الامتحان في 3 ساعات"),
  sfx=[("هزة_موبايل", (0, 0.0), -6, "هزة موبايل"), ("بوب", (1, .7), -12, "بوب"), ("بوب", (1, 1.4), -13, None), ("م:صدمة", (2, .1), -6, "صدمة")],
  why=[("الدفعة", "الجروب ولّع"), ("حاجة", "رسالة"), ("امتحان", "رسالة تانية"), ("وطلع", "الورقة اتفتحت")])
R[512] = dict(n=512, cat="أصحاب مشاريع", tag="كريم صاحب عُمَر · الأسعار", bg=(TEAL, PURP, REDB),
  hook=("زبونك بيسأل بكام", "وبيمشي؟"),
  v0=lambda im, d, t: (bubble(d, CX, 820, "بكام؟"), person(d, CX, 1040, .38, "كريم", t, talking=True)),
  v1=lambda im, d, t: ([bubble(d, CX + (-90, 90, -90)[i], 560 + i * 110, "بكام؟", k=pop(t, i * .4)) for i in range(3)], person(d, CX, 1000, .42, "كريم", t, talking=t > 1.4)),
  c1=[(0, ["30", "واحد", "سأل"], ("30",)), (1.4, ["كلهم:", "تعالى", "خاص"], ("خاص",))],
  v2=lambda im, d, t: (lock(d, CX, 640, "الرسايل مقفولة", bad=True), person(d, CX, 960, .48, "كريم", t, mood="shock")),
  c2=[(0, ["راحوا", "الخاص"], ()), (1.2, ["والخاص", "مقفول"], ("مقفول",))],
  end=GIFT("3 ردود جاهزة على «بكام؟»"),
  sfx=[("م:بوينج", (0, 0.0), -6, "بوينج"), ("بوب", (1, .4), -12, "بوب"), ("باب", (2, .1), -6, "باب اتقفل")],
  why=[("خاص", "الرد المعتاد"), ("سأل", "رسالة ورا رسالة"), ("الخاص", "الباب مقفول")])
R[513] = dict(n=513, cat="مدرسين", tag="الأستاذ سيد خال عُمَر · الدرجات", bg=(NAVY, TEAL, REDB),
  hook=("درجات فصلك", "ضاعت؟"),
  v0=lambda im, d, t: (paper(d, CX - 120, 900, 320, 360, "الدرجات", ["نسخة واحدة"]), person(d, CX + 210, 980, .42, "الأستاذ سيد", t)),
  v1=lambda im, d, t: (paper(d, CX, 680, 440, 400, "الدرجات", ["أحمد 18", "منى 20", "علي 17"][: 1 + min(2, int(t / .45))]), person(d, CX, 1030, .36, "الأستاذ سيد", t)),
  c1=[(0, ["كتبها", "في", "3", "ساعات"], ("3",)), (1.4, ["ومفيش", "منها", "صورة"], ("صورة",))],
  v2=lambda im, d, t: (paper(d, CX, 680, 440, 400, "الدرجات", []), d.ellipse((CX - 60 - 150 * min(1, t / .4), 700 - 110 * min(1, t / .4), CX + 60 + 130 * min(1, t / .4), 740 + 100 * min(1, t / .4)), fill=(150, 90, 40)), person(d, CX, 1030, .36, "الأستاذ سيد", t, mood="shock")),
  c2=[(0, ["ثانية", "واحدة…"], ()), (1.2, ["والشاي", "وقع", "عليها"], ("والشاي",))],
  end=GIFT("3 خطوات تحمي درجات فصلك"),
  sfx=[("م:بووم", (0, 0.0), -6, "بووم"), ("قلم", (1, .2), -11, "قلم"), ("م:سبلات", (2, .05), -6, "سبلات")],
  why=[("واحدة", "الخطر باين"), ("كتبها", "القلم شغال"), ("ثانية", "الشاي وقع")])
R[515] = dict(n=515, cat="مديرين", tag="عُمَر ومديره · الاجتماع", bg=(TEAL, NAVY, PURP),
  hook=("ضيّعوا يومك", "في اجتماع؟"),
  v0=lambda im, d, t: (clock(d, CX - 190, 900, 130, 11, 0), person(d, CX + 170, 940, .48, "المدير", t, talking=True)),
  v1=lambda im, d, t: (clock(d, CX, 640, 140, 11, t * 22), person(d, CX - 210, 980, .4, "عُمَر", t, mood="tired"), person(d, CX, 980, .4, "المدير", t, talking=True), person(d, CX + 210, 980, .4, "الأستاذ سيد", t, mood="tired")),
  c1=[(0, ["ساعة", "كاملة", "كلام"], ()), (1.4, ["والموضوع", "سطرين"], ("سطرين",))],
  v2=lambda im, d, t: (paper(d, CX, 660, 460, 340, "محضر الاجتماع", ["1: نتقابل تاني"]), person(d, CX - 180, 1010, .38, "عُمَر", t, mood="shock"), person(d, CX + 180, 1010, .38, "المدير", t)),
  c2=[(0, ["وطلعنا", "بقرار"], ()), (1.2, ["واتفقنا", "على", "اجتماع", "تاني"], ("تاني",))],
  end=END("أطول اجتماع حضرته كان كام ساعة؟"),
  sfx=[("م:بووم", (0, 0.0), -6, "بووم"), ("شفطة_شاي", (1, .3), -11, "شفطة شاي"), ("ختم", (2, .1), -6, "ختم")],
  why=[("ساعة", "حجم الكارثة"), ("كلام", "الشاي شغال"), ("بقرار", "القرار اتختم")])

# ---------- شكل تاني (ريل من كل 4 على الأقل، سياسة يوتيوب عن القالب المتكرر): شات واحد متواصل من غير قطع ----------
CHATS = {}
CHATS[705] = dict(n=705, cat="يوميات", who="البيت", bg=NAVY, hook=("بتخاف من", "الرد القصير؟"),
  msgs=[(0, "هتأخر نص ساعة", True), (2.6, "تمام.", False), (4.0, "انتي زعلانة؟", True), (5.4, "لا.", False)], punch=(6.9, "نقطتين يا عُمَر"),
  end=END("إيه أكتر رد بيخوّفك؟"),
  sfx=[("م:بووم", 2.6, -6, "بووم"), ("شهقة", 4.0, -12, "شهقة"), ("ختم", 6.9, -6, "ختم")], why=[("تمام.", "الرعب"), ("زعلانة", "عُمَر اتخض"), ("نقطتين", "الضربة")])
CHATS[514] = dict(n=514, cat="فريلانسرز", who="العميل", bg=TEAL, hook=("عميلك عايز", "تعديل بسيط؟"),
  msgs=[(0, "تعديل بسيط بس", False), (2.6, "كبّر اللوجو", False), (3.8, "لأ صغّره", False), (5.2, "رجّعه زي الأول", False)], punch=(6.9, "النسخة رقم 20"),
  end=GIFT("رد جاهز على «تعديل بسيط»"),
  sfx=[("م:بونك", 2.6, -6, "بونك"), ("بوب", 3.8, -12, "بوب"), ("م:صفعة", 6.9, -6, "صفعة")], why=[("كبّر", "أول تعديل"), ("صغّره", "رسالة"), ("النسخة", "الضربة")])
THUMB = "صباع"      # رسالة بترسم 👍 (الخط مافيهوش إيموجي)
def thumb(d, cx, cy, s=1.0):
    c = (255, 205, 90); d.rounded_rectangle((cx - 8 * s, cy - 8 * s, cx + 40 * s, cy + 36 * s), int(10 * s), fill=c, outline=INK, width=int(4 * s))
    d.polygon([(cx - 6 * s, cy + 2 * s), (cx + 6 * s, cy - 42 * s), (cx + 24 * s, cy - 38 * s), (cx + 18 * s, cy + 2 * s)], fill=c, outline=INK); d.rounded_rectangle((cx - 34 * s, cy - 4 * s, cx - 12 * s, cy + 36 * s), int(5 * s), fill=(80, 130, 220), outline=INK, width=int(4 * s))
def chat_frame(S, im, d, t):
    bg(im, S["bg"]); progress(d, t / 11.0)
    for i, l in enumerate(S["hook"]): txt(d, (CX, 401 + i * 105), l, min(84, 84 * 640 / max(1, d.textlength(l, font=F(84), direction="rtl", language="ar"))), YEL if i else WHITE, INK, sw=10)
    card(d, (150, 590, 840, 1250), fill=(28, 34, 52), r=44); d.rounded_rectangle((150, 590, 840, 680), 44, fill=(44, 52, 78)); txt(d, (CX, 635), S["who"], 40, WHITE, INK, sw=0)
    for i, (t0, m, me) in enumerate(S["msgs"]):
        nxt = t0 - .8 <= t < t0 and i and not me
        if nxt: pill(d, 225, 760 + i * 125, "." * (1 + int(t * 5) % 3), 44, INK, CHAT, rtl=False)
        k = 1.0 if t0 == 0 else pop(t, t0)
        if m is THUMB:
            if k > .02: d.rounded_rectangle((178, 700 + i * 125, 178 + 130 * k, 820 + i * 125), 30, fill=CHAT); thumb(d, 178 + 65 * k, 762 + i * 125, 1.15 * k)
            continue
        hw = d.textlength(m, font=F(46), direction="rtl", language="ar") / 2 + 24      # الفقاعة لازقة في ناحيتها جوه الشات
        if k > .02: pill(d, 812 - hw if me else 178 + hw, 760 + i * 125, m, 46, INK, ME if me else CHAT, k=k, pad=24)
    t0, p = S["punch"]
    if t >= t0: pill(d, CX, 1318, p, 62, INK, YEL, k=pop(t, t0))
    for nm, at, db, c in S["sfx"]:
        if at - .02 <= t <= at + .8 and at < t0: pill(d, CX, 1318, f"صوت: {c}", 30, INK, YEL, k=pop(t, at, .15), pad=16)
def make_chat(S, OUT, render):
    M = "../ميمز/"; path = lambda n: M + n[2:] if n.startswith("م:") else n
    SC = [(lambda im, d, t: chat_frame(S, im, d, t), 8.8, [m[0] for m in S["msgs"][1:]] + [S["punch"][0]]), (lambda im, d, t: (bg(im, ORGB), end_card(d, t, S["end"])), 2.2, [0])]
    sfx = [(path(n), at, db) for n, at, db, _ in S["sfx"]]
    sfx += [(M + "بلوب", m[0], -13) for m in S["msgs"][1:] if not any(abs(m[0] - x[1]) < .2 for x in sfx)] + [(M + "ووش_سريع", 0.0, -20), ("كليك", 8.2, -16), (M + "بلوب", 8.95, -14), ("كليك", 10.0, -14)]
    return render(OUT, SC, sfx, [at for _, at, db, _ in S["sfx"] if db >= -7], os.path.abspath(__file__),
                  extra={"v2": True, "umbrella": S["cat"], "reel": S["n"], "form": "chat", "hook": " ".join(S["hook"]), "cta": S["end"][-1][2],
                         "sfx_table": [{"الكلمة": w, "المؤثر": n.replace("م:", ""), "ليه": y} for (n, _, _, _), (w, y) in zip(S["sfx"], S["why"])]})

# ---------- الراوي في الأول (v3): يبدأ 0.12 ث ويخلص قبل 2.5 ث ----------
V3 = {706, 707, 511, 512, 513, 515} | set(CHATS); VS = .12
def make_v3(n, OUT, voice_dir, line):
    import subprocess, make_umbrella_reels_voice as W
    K = U.K; mp3 = os.path.join(K.rk.LIB, "راوي", f"{n}.mp3")
    trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(voice_dir, f"{n}.wav"), "-af", trim + ",loudnorm=I=-15:TP=-2:LRA=7,aresample=44100", "-ac", "2", "-b:a", "192k", mp3], check=True)
    vd = W.dur(mp3); assert VS + vd <= 2.5, f"{n}: الراوي بيخلص عند {VS + vd:.2f} ث"
    def render(OUT_, SC, SFX, heroes, script, disc=None, extra=None):
        def SFX2(st):
            base = SFX(st) if callable(SFX) else SFX; out = [(nm, t, min(db, -20) if t < VS + vd and db <= -7 else db) for nm, t, db in base]
            ts = sorted({0, VS + vd, 10.9} | {x[1] for x in out if x[1] >= VS + vd and x[2] >= -15})      # مافيش سكوت أطول من 1.5 ث: كليك خفيف في نص أي فجوة
            gaps = [(p, q) for p, q in zip(ts, ts[1:]) if q - p > .9 and p >= VS + vd]
            out += [("../ميمز/بلوب" if i % 2 else "كليك", p + (q - p) * k / (int((q - p) / .9) + 1), -12) for i, (p, q) in enumerate(gaps) for k in range(1, int((q - p) / .9) + 1)]
            return out + [(f"../راوي/{n}", VS, 0)]
        ex = dict(extra or {}); ex["narrator"] = {"voice": "Gemini Charon", "line": line, "file": f"{n}.mp3", "start": VS, "end": round(VS + vd, 2)}
        return W._render(OUT_, SC, SFX2, heroes, os.path.abspath(__file__), disc, ex)
    K.VIOL.clear(); K.TEXTS.clear(); K.CUES.clear(); print(n, "الراوي", VS, "←", round(VS + vd, 2))
    if n in CHATS: return make_chat(CHATS[n], OUT, render)
    S = R[n]; U.D[:] = [3.0, 2.9, 2.9, 2.2]; U.T0[:] = [sum(U.D[:i]) for i in range(4)]
    S["sfx"] = [(nm, (0, round(VS + vd + .08, 2)) if at[0] == 0 else at, db, c) for nm, at, db, c in S["sfx"]]   # مؤثر الهوك بعد الراوي مش فوقه
    old = U.render; U.render = render
    try: return U.make(S, OUT)
    finally: U.render = old

if __name__ == "__main__":
    import glob      # python3 make_daily_reels.py <out_dir> <voice_lines_dir> <أرقام>
    if len(sys.argv) < 4: raise SystemExit("اكتب أرقام الريلز")
    out, vdir, ids = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]; os.makedirs(out, exist_ok=True)
    SCR = os.path.join(HERE, "..", "voice", "scripts"); lines = {}
    for f in sorted(glob.glob(os.path.join(SCR, "daily_*.txt")) + glob.glob(os.path.join(SCR, "v3_*.txt"))):      # v3_fix قبل v3_week: أول سطر بيكسب
        for l in open(f, encoding="utf-8"):
            if "|" in l and not l.startswith("#"): i, x = l.strip().split("|", 1); lines.setdefault(int(i), x)
    for n in [x for x in ids if x in V3]: make_v3(n, os.path.join(out, f"{n}.mp4"), vdir, lines[n])
    if [x for x in ids if x not in V3]:
        os.environ["VOICE_SCRIPT"] = os.path.join(SCR, "daily_701_704.txt")
        sys.argv = ["", out, vdir] + [str(x) for x in ids if x not in V3]
        runpy.run_path(os.path.join(LIB, "make_umbrella_reels_voice.py"), run_name="__main__")
