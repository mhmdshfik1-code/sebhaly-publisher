"""ملفات مراجع v3 لنسخ 616 و619–621 (قالب v4) من نفس الكود والكابشنات، وبعدها الدرجة.
python3 winners_reels/specs_61x.py <فولدر الريلز اللي فيه gen.json> content/schedule.csv [أرقام]"""
import csv, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "daily_reels"))
sys.path.insert(0, os.path.join(ROOT, "v3", "reviewer"))
from score_v3 import coverage
import make_62x, schedule_62x as S6
import make_daily_reels as M
from schedule_week1 import caption
P = {"facebook": "فيسبوك", "instagram": "إنستجرام", "tiktok": "تيك توك", "youtube": "يوتيوب Shorts"}
COVER = {"619": "يا سيد", "616": "جرس الصبح", "620": "العميل رقم 25", "621": "الفصل فاضي"}
TPL = {"705": "شات", "514": "شات", "708": "شات", "802": "شات", "613": "شات", "614": "شات", "620": "شات", "616": "شات", "405": "عُمَر v2", "406": "عُمَر v2"}
rows = [r for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")) if r["اليوم"].isdigit()]
order = []
for r in sorted(rows, key=lambda r: (r["التاريخ"], r["الساعة_القاهرة"])):
    if not order or order[-1] != r["رقم_الريل"]: order.append(r["رقم_الريل"])
bad = 0
for n in sys.argv[3:] or ["619", "616", "620", "621"]:
    g = json.load(open(os.path.join(sys.argv[1], f"{n}.mp4.gen.json"), encoding="utf-8")); Sp = M.CHATS.get(int(n)) or M.R[int(n)]; i = order.index(n)
    spec = dict(reel=int(n), hook=" ".join(Sp["hook"]), narrator=g["narrator"]["line"], template=TPL.get(n, "مظلة"), title=S6.W.C[n][4], cover=COVER[n], ask="سؤال",
                narrator_at=g["narrator"]["start"], narrator_end=g["narrator"]["end"], **coverage(g["narrator"].get("segments"), g["duration"]), duration=g["duration"], captions={k: caption(n, v, S6.W.C) for k, v in P.items()},
                previous_templates=[TPL.get(x, "مظلة") for x in order[max(0, i - 4):i]])
    f = os.path.join(ROOT, "v3", "specs", f"{n}.json"); json.dump(spec, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = json.loads(subprocess.run([sys.executable, os.path.join(ROOT, "v3", "reviewer", "score_v3.py"), "reel", f], capture_output=True, text=True).stdout)
    bad += not r["ok"]; print(n, r["score"], "✓" if r["ok"] else "✗", r["hard_rejects"], r["misses"], spec["previous_templates"])
sys.exit(bad > 0)
