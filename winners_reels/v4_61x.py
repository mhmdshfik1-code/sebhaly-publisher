# «النجاح يتعاد» 611–614 على قالب v4 (ملاحظة محمد 2026-12-27: الراوي على طول الريل والنص ثابت لحد ما يتقري).
# 611 و612 مشاهد «قبل وبعد» (رسوماتهم من make_61x.py)، و613 و614 شات علشان مايبقاش فيه 5 ريلز مشاهد ورا بعض.
# python3 winners_reels/v4_61x.py <out_dir> [611 612 613 614]
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "daily_reels")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_61x      # بيسجّل R[611..614]
import make_daily_reels as M, v4
from make_daily_reels import NAVY, PURP, END

M.CHATS[613] = dict(n=613, cat="يوميات", who="ماما", bg=NAVY, hook=("الأكل بيتحرق منك", "وانت على الموبايل؟"),
  msgs=[(0, "ريحة حريق يا عُمَر؟", False), (2.6, "لأ دي المكرونة", True), (3.8, "تاني؟! خامس مرة", False), (5.2, "كنت بتفرج على فيديو", True)], punch=(6.9, "فيديو طبخ!"),
  end=END("إيه أكتر أكلة اتحرقت منك؟"),
  sfx=[("م:غلط", 2.6, -6, "غلط"), ("شهقة", 3.8, -12, "شهقة"), ("م:بونك", 6.9, -6, "بونك")], why=[("حريق", "ماما شمّت"), ("خامس مرة", "التكرار"), ("فيديو طبخ", "الضربة")])
M.CHATS[614] = dict(n=614, cat="يوميات", who="زياد", bg=PURP, hook=("النت بيفصل عندك", "كل يوم الساعة 9؟"),
  msgs=[(0, "النت فصل تاني", True), (2.6, "الساعة كام؟", False), (3.8, "9 بالظبط، كل يوم", True), (5.2, "ده نت جارك يا كريم", False)], punch=(6.9, "الجار بينام 9"),
  end=END("النت عندك بيفصل إمتى؟"),
  sfx=[("هزة_موبايل", 2.6, -12, "هزة موبايل"), ("م:زوم_درامي", 3.8, -6, "زوم درامي"), ("م:صفعة", 6.9, -6, "صفعة")], why=[("فصل", "النت وقع"), ("9 بالظبط", "الميعاد"), ("نت جارك", "الضربة")])
v4.CHAT_CUES.update({613: [None, (1, 1), (2, 0), (2, 1)], 614: [None, (1, 1), (2, 0), (3, 0)]})

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in [int(x) for x in sys.argv[2:]] or [611, 612, 613, 614]: v4.make_v4(n, os.path.join(out, f"{n}.mp4"))
