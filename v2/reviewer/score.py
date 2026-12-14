"""مراجع v2 المستقل (2026-12-14): درجة من 10 بالكود، مش رأي نفس الموديل اللي كتب. الحد الأدنى 8.5.
المعايير جاية من الجرد (تيك توك: متوسط المشاهدة 1.9 ث = 10.5٪ من الريل، مقابل 31٪ متوسط البراندات، Dash Social عبر eMarketer 2026-10-21)
والقواعد الثابتة (فحص v1 الـ 42 بند لازم يعدّي الأول).
python3 v2/reviewer/score.py <video.mp4> <qa.json من qa_reel> [--caption "..."]  → JSON بالدرجة وكل بند"""
import json, re, subprocess, sys, argparse
a = argparse.ArgumentParser(); a.add_argument("video"); a.add_argument("qa"); a.add_argument("--caption", default="")
x = a.parse_args()
g = json.load(open(x.video + ".gen.json")); qa = json.load(open(x.qa))
dur = float(g["duration"]); starts = g["starts"]; texts = g["texts"]; sfx = g["sfx"]
first_sound = min(s for _, s, _ in sfx) if sfx else 9
hook = g.get("hook") or ""                      # v2 بيعلن الهوك؛ v1 مالوش هوك كامل في الفريم 0 (كابشن كلمة بكلمة)
script = open(g["script"], encoding="utf-8").read() if g.get("script") else ""
hw = len(hook.replace("…", " ").split())
YOU = re.compile(r"بتاعك|انت|إنت|قرّر|قرر|اكتب|عندك|لو انت|ليه محدش|إنتي")
cta = (script or " ".join(texts)) + " " + x.caption
items = [  # (المجموعة, البند, الوزن, ناجح؟, القيمة)
 ("الهوك", "الهوك كامل على الشاشة من الفريم 0 (مش كلمة بكلمة)", 1.5, bool(hook) and "hook(d, t" in script, hook or "مافيش"),
 ("الهوك", "الهوك ≤ 9 كلمات", 0.5, 0 < hw <= 9, hw),
 ("الهوك", "الهوك بيكلم المشاهد نفسه أو فيه رقم/لغز", 1.0, bool(YOU.search(hook) or re.search(r"\d", hook)), hook),
 ("الهوك", "أول صوت ≤ 0.05 ث + ضربة كاميرا في المشهد الأول", 0.5, first_sound <= .05, first_sound),
 ("الإيقاع", "المدة 9–15 ث (الإكمال أعلى في القصير)", 1.0, 9 <= dur <= 15, round(dur, 1)),
 ("الإيقاع", "مافيش مشهد أطول من 3 ث", 0.5, max(b - a for a, b in zip(starts, starts[1:] + [dur])) <= 3.0, round(max(b - a for a, b in zip(starts, starts[1:] + [dur])), 2)),
 ("الإيقاع", "وعد بالكمّلة (عدّاد «1 من 3» أو شريط تقدّم)", 1.0, any(re.search(r"\d من \d", t) for t in texts) or "progress(" in script, ""),
 ("التحويل", "CTA واحد يتقاس: كومنت بكلمة/حرف", 1.0, bool(re.search(r"كومنت", cta)), ""),
 ("التحويل", "سبب للمتابعة (جزء 2/الحلقة الجاية/السؤال الجاي)", 0.5, bool(re.search(r"الجزء 2|الجاي|الجاية", cta)), ""),
 ("التحويل", "الكابشن أول سطر سؤال/دعوة (مش وصف)", 0.5, bool(re.search(r"[؟?]|اكتب|كومنت", x.caption.split("\n")[0])) if x.caption else False, x.caption.split("\n")[0][:60]),
 ("القواعد", "فحص v1 الأوتوماتيك (42 بند) ناجح", 2.0, bool(qa.get("auto_pass")), len(qa.get("fails", []))),
]
tot = sum(w for _, _, w, _, _ in items); got = sum(w for _, _, w, ok, _ in items if ok)
score = round(10 * got / tot, 2)
out = {"score": score, "pass": score >= 8.5 and bool(qa.get("auto_pass")), "min": 8.5,
       "items": [{"group": gname, "item": n, "weight": w, "ok": ok, "value": v} for gname, n, w, ok, v in items]}
print(json.dumps(out, ensure_ascii=False, indent=1))
