"""v2 A/B: يحط ريلز v2 في 20٪ من الخانات (6 من 28 بين 16 و29 ديسمبر (اتقدّمت 2026-12-15 بطلب محمد «مانستناش»)، 3 الضهر و3 بالليل).
الريلز اللي v2 أخد خانتها مابتتمسحش: بتتنقل لأول خانة فاضية «ريل جديد». python3 v2/ab/assign_slots.py content/schedule.csv"""
import csv, sys
P = sys.argv[1]
D = "فيديو بالذكاء الاصطناعي، وكل الشخصيات والأسامي والبيانات مصطنعة."
V2 = {  # (تاريخ, ساعة): (رقم, اسم, عنوان يوتيوب, السطر الأول, هاشتاج المحتوى)
 ("2026-12-16", "13:00"): ("401", "v2: ليه محدش بيرد على الـ CV بتاعك؟ (3 أسباب)", "ليه محدش بيرد على الـ CV بتاعك؟ 3 أسباب", "ليه محدش بيرد؟ 3 أسباب في ثواني 👇 اكتب «CV» في كومنت للجزء 2", "#نصايح_CV"),
 ("2026-12-17", "21:00"): ("402", "v2: لعبة قرّر قبل العداد (مسؤول عن ولا رقم)", "قرّر قبل العداد: مين اللي هيتقبل؟", "قرّر قبل العداد ⏱️ أ ولا ب؟ اكتب إجابتك في كومنت قبل ما تشوف الحل", "#لعبة_CV"),
 ("2026-12-19", "13:00"): ("403", "v2: عُمَر اترفض 47 مرة وأخيراً عرف السبب", "عُمَر اترفض 47 مرة… وأخيراً عرف السبب", "إيه الجملة اللي في الـ CV بتاعك؟ اكتبها في كومنت ونحاكمها 👇", "#عمر_السيرة_الذاتية"),
}
PLACEHOLDER = {("2026-12-24", "13:00"), ("2026-12-26", "21:00"), ("2026-12-28", "13:00")}  # 404–406: بتتعمل بعد أول أسبوع
def caption(plat, first, tag):
    if plat == "تيك توك": return f"{first} {D}\n#سيبهالي #CV #خريجين {tag} #صنع_بالذكاء_الاصطناعي"
    base = f"{first}\n{D}\n\n#سيبهالي #سيرة_ذاتية #CV #وظائف_مصر #خريجين #صنع_بالذكاء_الاصطناعي {tag}"
    if plat == "فيسبوك": return f"{first}\n{D}\n\n#سيبهالي #سيرة_ذاتية #CV #صنع_بالذكاء_الاصطناعي {tag}"
    return base + (" #Shorts" if plat == "يوتيوب Shorts" else "")
LT = "\r\n" if b"\r\n" in open(P, "rb").read() else "\n"
rows = list(csv.DictReader(open(P, encoding="utf-8-sig"))); F = list(rows[0].keys())
slot = lambda r: (r["التاريخ"], r["الساعة_القاهرة"])
moved = {}
for s in V2:  # الريل v1 اللي كان في الخانة يتنقل لأول خانة فاضية بعدها
    old = [r for r in rows if slot(r) == s]
    if old[0]["رقم_الريل"] and old[0]["رقم_الريل"] not in {v[0] for v in V2.values()}:
        free = sorted({slot(r) for r in rows if not r["رقم_الريل"] and slot(r) > s and slot(r) not in V2 and slot(r) not in PLACEHOLDER and r["التاريخ"]})
        tgt = free[0]; moved[old[0]["رقم_الريل"]] = tgt
        keep = {r["المنصة"]: dict(r) for r in old}
        for r in rows:
            if slot(r) == tgt and r["المنصة"] in keep:
                for k in ("رقم_الريل", "الريل", "عنوان_يوتيوب", "الكابشن"): r[k] = keep[r["المنصة"]][k]
for r in rows:
    if slot(r) in V2:
        n, name, yt, first, tag = V2[slot(r)]
        r.update({"رقم_الريل": n, "الريل": name, "عنوان_يوتيوب": f"{yt} | سيبهالي #Shorts" if r["المنصة"] == "يوتيوب Shorts" else "",
                  "الكابشن": caption(r["المنصة"], first, tag)})
    elif slot(r) in PLACEHOLDER and not r["رقم_الريل"]: r["الريل"] = "ريل جديد (v2 تجربة A/B)"
with open(P, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=F, lineterminator=LT); w.writeheader(); w.writerows(rows)
print("v2 slots:", {k: v[0] for k, v in V2.items()}, "| v1 reels moved:", moved, "| placeholders:", sorted(PLACEHOLDER))
