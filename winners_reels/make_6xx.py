# «النجاح يتعاد» نسخ 601–603 من الكسبان ريل 5 «محاكمة: CV مصطنع» (تحليل 2026-12-15).
# نفس قالب المظلة (reelkit2 + kit_v2 + كارت اسم المؤثر)، 11 ث، من غير موسيقى. كل الأسامي والبيانات مصطنعة.
# python3 winners_reels/make_6xx.py <out_dir> [601 602 603]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "umbrella"))
from make_umbrella_reels import *
import reelkit2 as K

def judge(im, t, x=CX, y=1000, s=.7, angry=True, talk_=False):
    layer(im, lambda g: ats(g, x, y, s, eye="angry" if angry else "happy", mouth_open=talk_ and int(t * 9) % 2 == 0))
def strike(d, cx, cy, s, k, size=50):
    pill(d, cx, cy, s, size, WHITE, RED)
    if k > 0: w = min(300, d.textlength(s, font=F(size), direction="rtl", language="ar") / 2 + 26); d.line([(cx - w, cy), (cx - w + 2 * w * min(1, k), cy)], fill=INK, width=10)

W6 = {}
W6[601] = dict(n=601, cat="النجاح يتعاد", tag="محكمة الـ CV · الحكم الأول", bg=(REDB, NAVY, PURP),
  hook=("الحكم: الجملة دي", "تتشال من الـ CV"),
  v0=lambda im, d, t: (judge(im, t, y=1050, s=.6), strike(d, CX, 820, "«بحب الشغل تحت ضغط»", pop(t, .3, .6))),
  v1=lambda im, d, t: (laptop(d, CX, 700, ["الاسم: عُمَر", "بحب الشغل تحت ضغط"][: 1 + int(t > 1.2)]), OM(im, CX, 1060, .42, mood="proud")),
  c1=[(0, ["قبلها", "بساعة…"], ("بساعة…",)), (1.2, ["عُمَر", "كتبها", "بكل", "فخر"], ("فخر",))],
  v2=lambda im, d, t: (judge(im, t, y=980, s=.62, talk_=t < 1.2), pill(d, CX, 640, "نفس الجملة في 400 CV", 50, INK, YEL, k=pop(t, .2))),
  c2=[(0, ["والـ", "HR", "شافها"], ()), (1.3, ["في", "كل", "CV", "النهارده"], ("كل",))],
  end=[(.15, "pill_w", "CV بجملك انت مش جمل الكل"), (.4, "text", "من كلامك وخبرتك بس"), (.7, "pill_ink", "اكتب «حكم» في كومنت")],
  sfx=[("ختم", (0, 0.0), -6, "شاكوش"), ("كيبورد", (1, 1.2), -11, "كيبورد"), ("م:غلط", (2, 1.3), -2, "غلط")],
  why=[("الحكم", "ضربة الشاكوش"), ("كتبها", "بيكتب الجملة"), ("كل CV", "الجملة متكررة")])
W6[602] = dict(n=602, cat="النجاح يتعاد", tag="محكمة خطاب التقديم", bg=(PURP, NAVY, REDB),
  hook=("بتبدأ بـ «إلى من يهمه الأمر»؟", "يبقى انت متهم"),
  v0=lambda im, d, t: (judge(im, t, y=1050, s=.6), pill(d, CX, 840, "متهم", 64, WHITE, RED, k=pop(t, .5))),
  v1=lambda im, d, t: paper(d, CX, 760, 560, 560, "خطاب تقديم", ["إلى من يهمه الأمر", "أنا شخص مجتهد", "وأحب التعلم"][: 1 + min(2, int(t / .8))]),
  c1=[(0, ["الخطاب", "كله"], ()), (1.2, ["ماينفعش", "أي", "شركة"], ("أي",))],
  v2=lambda im, d, t: (judge(im, t, y=980, s=.62, talk_=True), bubble(d, CX, 620, "مين اللي يهمه بالظبط؟", k=pop(t, .2))),
  c2=[(0, ["القاضي", "سأل"], ()), (1.2, ["ومحدش", "رد"], ("رد",))],
  end=[(.15, "pill_w", "خطاب باسم الشركة والوظيفة"), (.4, "text", "من خبرتك انت"), (.7, "pill_ink", "اكتب «خطاب» في كومنت")],
  sfx=[("ختم", (0, 0.0), -6, "شاكوش"), ("تقليب_ورق", (1, .4), -11, "تقليب ورق"), ("م:بونك", (2, 1.2), -6, "بونك")],
  why=[("متهم", "الحكم"), ("الخطاب", "الورق"), ("محدش رد", "ضربة الإفيه")])
W6[603] = dict(n=603, cat="النجاح يتعاد", tag="محكمة الـ CV · جزء 2", bg=(NAVY, PURP, TEAL),
  hook=("الاستئناف:", "عُمَر رجع المحكمة"),
  v0=lambda im, d, t: (OM(im, CX, 1000, .55, mood="angry" if False else "shock"), pill(d, CX, 820, "جزء 2", 60, INK, YEL, k=pop(t, .4))),
  v1=lambda im, d, t: (judge(im, t, x=CX + 200, y=1050, s=.42, talk_=t > 1.3), OM(im, CX - 200, 1060, .4, mood="proud"), bubble(d, CX - 60, 640, "بحب الشغل تحت ضغط!", me=True, k=pop(t, 0)), bubble(d, CX + 60, 780, "الدليل؟", k=pop(t, 1.3))),
  c1=[(0, ["عُمَر:", "أنا", "فعلاً"], ()), (1.3, ["القاضي:", "الدليل؟"], ("الدليل؟",))],
  v2=lambda im, d, t: paper(d, CX, 760, 600, 420, "السطر الجديد", ["سلّمت 40 طلب", "في أسبوع العيد"], hl=t > 1.4),
  c2=[(0, ["الجملة", "اتشالت"], ()), (1.4, ["والدليل", "دخل", "مكانها"], ("الدليل",))],
  end=[(.15, "pill_w", "جملتك + دليل من شغلك انت"), (.4, "text", "مافيش ولا كلمة متألفة"), (.7, "pill_ink", "اكتب «دليل» في كومنت")],
  sfx=[("م:زوم_درامي", (0, 0.0), -6, "زوم درامي"), ("م:صدمة", (1, 1.3), -6, "صدمة"), ("لمعة", (2, 1.4), -7, "لمعة")],
  why=[("الاستئناف", "عودة درامية"), ("الدليل؟", "السؤال اللي بيقفشه"), ("الدليل", "الجملة بقت أحسن")])

if __name__ == "__main__":
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for n in (map(int, sys.argv[2:]) if len(sys.argv) > 2 else sorted(W6)):
        K.VIOL.clear(); K.TEXTS.clear(); K.CUES.clear()
        make(W6[n], os.path.join(OUT, f"{n}.mp4"))
