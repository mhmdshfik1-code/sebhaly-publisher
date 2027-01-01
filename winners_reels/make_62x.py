# «النجاح يتعاد» نسخ تحليل 2027-01-01 على قالب v4 (الراوي على طول الريل، ملاحظة محمد 2026-12-27). مش CV (قرار محمد 2026-12-23).
# الكسبانين: 509 «تحضير الشهر» (الأستاذ سيد، الشغل المتكرر اللي بياكل الإجازة) و403 (اترفض كذا مرة وأخيراً عرف السبب).
# 619 = 509 أ (هوك جديد) · 620 = 509 ب (نفس الوجع على زياد، شات) · 621 = 509 ج (جزء 2) · 616 = 403 أ (الغسالة، من طابور 25/12).
# كل الأسامي والبيانات مصطنعة. python3 winners_reels/make_62x.py <out_dir> [أرقام]
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "daily_reels"))
import make_daily_reels as M, v4
from make_daily_reels import *

def cert(d, cx, cy, s, line, k=1.0, name="شهادة"):
    if k <= .02: return
    card(d, (cx - 230 * s, cy - 150 * s, cx + 230 * s, cy + 150 * s), fill=(255, 250, 235), r=int(18 * s))
    d.rounded_rectangle((cx - 210 * s, cy - 130 * s, cx + 210 * s, cy + 130 * s), int(12 * s), outline=(200, 160, 60), width=int(6 * s))
    txt(d, (cx, cy - 70 * s), name, 40 * s, INK, (255, 250, 235), sw=0); txt(d, (cx, cy + 30 * s), line, 44 * s, (30, 90, 200), (255, 250, 235), sw=0)
def door(d, cx, cy, s, sign):
    d.rounded_rectangle((cx - 150 * s, cy - 260 * s, cx + 150 * s, cy + 260 * s), int(14 * s), fill=(150, 100, 60), outline=INK, width=int(8 * s))
    d.ellipse((cx + 90 * s, cy, cx + 120 * s, cy + 30 * s), fill=YEL); pill(d, cx, cy - 150 * s, sign, 40 * s, INK, WHITE)

R[619] = dict(n=619, cat="مدرسين", tag="الأستاذ سيد · الشهادات", bg=(PURP, NAVY, REDB),
  hook=("بتكتب نفس الجملة", "40 مرة؟"),
  v0=lambda im, d, t: (cert(d, CX, 960, 1.0, "ممتاز، استمر"), person(d, CX + 260, 1180, .26, "الأستاذ سيد", t, mood="tired")),
  v1=lambda im, d, t: ([cert(d, CX - 60 + i * 24, 800 - i * 20, .85, "ممتاز، استمر") for i in range(min(5, 1 + int(t / .5)))], pill(d, CX, 470, f"شهادة {min(40, 1 + int(t * 9))} من 40", 44, INK, YEL), person(d, CX + 270, 1120, .28, "الأستاذ سيد", t, mood="tired")),
  v2=lambda im, d, t: (cert(d, CX, 780, 1.1, "ممتاز، استمر يا سيد" if t > .8 else "ممتاز، استمر", name="شهادة 40"), person(d, CX + 250, 1120, .3, "الأستاذ سيد", t, mood="shock" if t > 1.4 else "tired")),
  end=END("إيه الجملة اللي بتكتبها كل يوم؟"),
  sfx=[("م:زوم_درامي", (0, 0.0), -6, "زوم درامي"), ("قلم", (1, .2), -11, "قلم"), ("تقليب_ورق", (1, 1.5), -12, None), ("م:خربشة_أسطوانة", (2, .8), -6, "خربشة أسطوانة")],
  why=[("40 مرة", "التكرار"), ("شهادة", "بيكتب"), ("يا سيد", "الضربة")])
R[621] = dict(n=621, cat="مدرسين", tag="الأستاذ سيد · جزء 2", bg=(NAVY, TEAL, REDB),
  hook=("حضّرت الدرس", "والحصة اتلغت؟"),
  v0=lambda im, d, t: (paper(d, CX, 940, 440, 380, "تحضير الأسبوع", ["30 صفحة"]), person(d, CX + 260, 1180, .26, "الأستاذ سيد", t, mood="proud")),
  v1=lambda im, d, t: (paper(d, CX - 120, 820, 380, 360, "التحضير", ["جاهز ✓"]), clock(d, CX + 220, 620, 70, 7, 0), person(d, CX + 200, 1100, .32, "الأستاذ سيد", t, mood="proud", talking=t < 1.2)),
  v2=lambda im, d, t: (door(d, CX - 120, 830, 1.0, "الفصل"), pill(d, CX + 40, 560, "إجازة نص السنة", 48, WHITE, RED, k=pop(t, .9)), person(d, CX + 250, 1110, .32, "الأستاذ سيد", t, mood="shock" if t > .9 else "calm")),
  end=END("إيه أكتر حاجة حضّرتها على الفاضي؟"),
  sfx=[("م:بوينج", (0, 0.0), -6, "بوينج"), ("باب", (1, .3), -12, "باب"), ("م:صدمة", (2, .9), -6, "صدمة")],
  why=[("حضّرت", "التعب"), ("الصبح بدري", "رايح"), ("إجازة", "الضربة")])
R[616] = dict(n=616, cat="يوميات", tag="عُمَر والغسالة", bg=(TEAL, NAVY, PURP),
  hook=("الغسالة بترن عندك", "كل شوية؟"),
  v0=lambda im, d, t: (washer(d, CX, 960, .9, t), person(d, CX + 260, 1180, .26, "عُمَر", t, mood="tired")),
  v1=lambda im, d, t: (washer(d, CX - 120, 860, .8, t % 1.0), pill(d, CX, 480, f"الجرية رقم {min(3, 1 + int(t / 1.0))}", 44, INK, YEL), person(d, CX + 220, 1100, .3, "عُمَر", t, mood="tired")),
  v2=lambda im, d, t: (washer(d, CX - 160, 860, .7), person(d, CX + 220, 1040, .34, "ماما", t, talking=t < 1.4), pill(d, CX, 520, "منبّه: اصحى يا عُمَر", 44, WHITE, RED, k=pop(t, .6)), person(d, CX - 160, 1180, .24, "عُمَر", t, mood="shock" if t > .6 else "calm")),
  end=END("إيه أغرب منبّه صحّاك؟"),
  sfx=[("م:بووم", (0, 0.0), -6, "بووم"), ("زرار", (1, .3), -12, "زرار"), ("م:زحليقة", (1, 1.6), -6, "زحليقة"), ("م:بونك", (2, .6), -6, "بونك")],
  why=[("بترن", "الجرس"), ("3 مرات", "بيجري"), ("منبّه", "الضربة")])
M.CHATS[620] = dict(n=620, cat="فريلانسرز", who="عميل جديد", bg=NAVY, hook=("بترد على نفس", "السؤال طول اليوم؟"),
  msgs=[(0, "السعر كام؟", False), (2.6, "مكتوب في البوست", True), (3.8, "طيب السعر كام؟", False), (5.2, "نفس اللي في البوست", True)], punch=(6.9, "العميل رقم 25"),
  end=END("إيه السؤال اللي بيتكرر عليك كل يوم؟"),
  sfx=[("بوب", 2.6, -12, "بوب"), ("م:غلط", 3.8, -6, "غلط"), ("م:صفعة", 6.9, -6, "صفعة")], why=[("السعر", "السؤال"), ("تاني", "التكرار"), ("رقم 25", "الضربة")])
v4.CHAT_CUES[620] = [None, (1, 1), (2, 1), (3, 0)]

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in [int(x) for x in sys.argv[2:]] or [619, 616, 620, 621]: v4.make_v4(n, os.path.join(out, f"{n}.mp4"))
