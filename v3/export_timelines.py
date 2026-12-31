"""اللي بيتقال/يتكتب على الشاشة عند كل ثانية، لكل ريل -> v3/timelines.json (بيدخل للمحلل).
بيتقري من مواصفات المولّد نفسها (الهوك والكابشن بتوقيتهم + صوت الراوي)، مش تخمين. الريلز القديمة: بدايات المشاهد بس.
شغّله بعد أي دفعة ريلز جديدة: python3 v3/export_timelines.py [ملف .gen.json ...]"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PF = "/mnt/project-files/"
sys.path[:0] = [PF + "مظلة/ريلز", os.path.join(ROOT, "daily_reels"), os.path.join(ROOT, "winners_reels")]
f = os.path.join(HERE, "timelines.json"); T = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
sys.path.insert(0, os.path.join(HERE, "reviewer"))
from score_v3 import coverage
import make_umbrella_reels as U
for mod in ("make_daily_reels", "week2", "week3", "make_6xx"):
    try: __import__(mod)
    except Exception as e: print("تخطّي", mod, type(e).__name__, e)
specs = dict(U.R)
for m in list(sys.modules.values()):
  for name in ("R", "W6"):
    r = getattr(m, name, None)
    if isinstance(r, dict): specs.update({k: v for k, v in r.items() if isinstance(v, dict) and "hook" in v and "c1" in v})
st = [sum(U.D[:i]) for i in range(len(U.D))]
DR = sys.modules.get("make_daily_reels"); V3, CHATS = getattr(DR, "V3", set()), getattr(DR, "CHATS", {})
for n, s in specs.items():
    if T.get(str(n), {}).get("v4"): continue      # اتعمل بقالب v4: توقيته من ملف المولّد بتاعه بس
    D = [3.0, 2.9, 2.9, 2.2] if n in V3 else U.D; st = [sum(D[:i]) for i in range(len(D))]      # ريلز v3 مشاهدها أطول (الراوي في الأول)
    cues = [[0.0, " ".join(s["hook"])]]
    for i, k in ((1, "c1"), (2, "c2")): cues += [[round(st[i] + c[0], 2), " ".join(c[1])] for c in s[k]]
    cues.append([round(st[3], 2), s["end"][-1][2]])
    T[str(n)] = {**T.get(str(n), {}), "cues": cues, "duration": round(sum(D), 2), "template": "مظلة", "exact": True}
for n, s in CHATS.items():
    if T.get(str(n), {}).get("v4"): continue
    cues = [[0.0, " ".join(s["hook"])]] + [[m[0], m[1]] for m in s["msgs"][1:] if isinstance(m[1], str)] + [[s["punch"][0], s["punch"][1]], [8.8, s["end"][-1][2]]]
    T[str(n)] = {**T.get(str(n), {}), "cues": cues, "duration": 11.0, "template": "شات", "exact": True}
for g in sys.argv[1:] or glob.glob(PF + "مظلة/ريلز/فيديوهات_بصوت_الراوي/*.gen.json") + glob.glob(PF + "فيديوهات/ريل_*/*.gen.json"):
    j = json.load(open(g, encoding="utf-8")); m = re.search(r"ريل_(\d+)", os.path.basename(g)) or re.match(r"(\d+)", os.path.basename(g))
    n = str(j.get("reel") or m.group(1)); e = T.setdefault(n, {"template": "قديم"})
    e["duration"] = j["duration"]; v = [s[1] for s in j["sfx"] if "راوي" in s[0]]
    if v: e["narrator_at"], e["narrator"] = round(v[0], 2), j["narrator"]["line"]
    if j.get("v4"):
        bare = lambda x: re.sub(r"[\u064b-\u0652]", "", x)
        e["v4"] = e["exact"] = True; e.update(coverage(j["narrator"]["segments"], j["duration"])); e["cues"] = [[0.0, j["hook"]]] + [[a, bare(l)] for (a, _), l in zip(j["narrator"]["segments"][1:], j["narrator"]["lines"][1:])]
    if "cues" not in e:
        hk = j.get("hook"); e["cues"] = [[round(s, 2), (hk if hk and i == 0 else f"مشهد {i + 1}")] for i, s in enumerate(j.get("starts") or [0])]; e["exact"] = False
for n, h, dur in (("401", "ليه محدش بيرد على الـ CV بتاعك؟", None), ("403", "اترفض 47 مرة وأخيراً عرف السبب", None), ("404", "قدّم على 200 وظيفة في يوم واحد", 10.4)):
    T.setdefault(n, {"template": "عُمَر v2", "cues": [[0.0, h]], "exact": False, **({"duration": dur} if dur else {})})
json.dump(dict(sorted(T.items(), key=lambda x: int(x[0]))), open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(T), "ريل،", sum(t.get("exact", False) for t in T.values()), "بتوقيت دقيق")
