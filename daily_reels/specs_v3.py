"""ملفات مراجع v3 (v3/specs/<n>.json) لريلز أسبوع 30/12 من نفس الكود والكابشنات، وبعدها درجة كل ريل.
python3 daily_reels/specs_v3.py <فولدر الريلز اللي فيه gen.json> <أرقام>"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "v3", "reviewer"))
from score_v3 import coverage
import make_daily_reels as M
import week2, week3
from schedule_week1 import C as C1, caption
from schedule_week2 import C as C2
from schedule_week3 import C as C3, PLAN as PLAN3
from plan import P as PLAN
C = {**C1, **C2, **C3}
P = {"facebook": "فيسبوك", "instagram": "إنستجرام", "tiktok": "تيك توك", "youtube": "يوتيوب Shorts"}
COVER = {"511": "ليلة الامتحان", "512": "الخاص مقفول", "513": "شاي على الدرجات", "514": "نسخة رقم عشرين", "515": "محضر الاجتماع", "705": "رعب الشات", "706": "قايمة 2027", "707": "23 منبّه",
         "517": "كيس فاضي", "708": "بطاطس العيد", "516": "5 ساعات تلوين", "801": "الصورة المهزوزة", "803": "بعد ساعتين", "518": "اسأل محمود", "802": "صباع واحد", "520": "خامس فصل", "709": "المرة التامنة", "710": "كشكول خالتي",
         "711": "صورة من البلكونة", "521": "بكره الصبح", "806": "برجر ولا غسالة", "712": "دش في الساقعة", "804": "خمسة وواحدة", "522": "مدرسة تانية", "407": "تالتة ابتدائي", "713": "7 دقايق فويس", "805": "شافها المدير", "714": "سجّادة قد الكف"}
ORDER = [p[3] for p in PLAN if p[3]] + [p[3] for p in PLAN3 if p[3]]      # ترتيب النشر من الخطة
TPL = {"705": "شات", "514": "شات", "708": "شات", "802": "شات", "613": "شات", "614": "شات", "711": "شات", "804": "شات", "713": "شات", "805": "شات"}; bad = 0
for n in sys.argv[2:]:
    g = json.load(open(os.path.join(sys.argv[1], f"{n}.mp4.gen.json"), encoding="utf-8")); S = M.CHATS.get(int(n)) or M.R[int(n)]
    at = [s[1] for s in g["sfx"] if "راوي" in s[0]][0]; i = ORDER.index(n)
    spec = dict(reel=int(n), hook=" ".join(S["hook"]), narrator=g["narrator"]["line"], template=TPL.get(n, "مظلة"), title=C[n][4], cover=COVER[n], ask="هدية" if "🎁" in C[n][2] else "سؤال",
                narrator_at=at, narrator_end=g["narrator"]["end"], **coverage(g["narrator"].get("segments"), g["duration"]), duration=g["duration"], captions={k: caption(n, v, C) for k, v in P.items()}, previous_templates=[TPL.get(x, "مظلة") for x in ORDER[max(0, i - 4):i]])
    f = os.path.join(ROOT, "v3", "specs", f"{n}.json"); json.dump(spec, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = json.loads(subprocess.run([sys.executable, os.path.join(ROOT, "v3", "reviewer", "score_v3.py"), "reel", f], capture_output=True, text=True).stdout)
    bad += not r["ok"]; print(n, r["score"], "✓" if r["ok"] else "✗", r["hard_rejects"], r["misses"])
sys.exit(bad > 0)
