"""يضيف نسخ «النجاح يتعاد» 611–614 (تحليل 2026-12-25) لخانات «نسخة كسبان» في خطة 30/12. python3 winners_reels/schedule_61x.py content/schedule.csv
تشغيله مرتين مابيكررش، وخانة مشغولة بريل تاني = خطأ."""
import csv, sys, os, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "daily_reels"))
import schedule_week1 as W
W.C.update({  # مافيش «اكتب كلمة» ولا «منشن» (قاعدة v3)، سؤال مفتوح واحد
 "611": ("النجاح يتعاد 611 (قالب قبل وبعد): «رسالة الجروب»", "قبل: 12 سطر ومحدش رد. بعد: سطر واحد و14 رد 📱", "إيه أطول رسالة جاتلك في الجروب؟", ["#جروب_العيلة", "#يوميات"], "رسالتك للجروب محدش بيقراها؟"),
 "612": ("النجاح يتعاد 612 (قالب قبل وبعد): «طلبات البيت»", "«هات حاجات للبيت»… ورجع بشيبسي 🛒", "بترجع من السوبرماركت بإيه زيادة؟", ["#يوميات", "#البيت"], "بتنزل السوبرماركت ترجع بإيه؟"),
 "613": ("النجاح يتعاد 613 (هوك 403): «المكرونة اتحرقت 5 مرات»", "المكرونة اتحرقت 5 مرات… وأخيراً عرف السبب 🍝", "آخر حاجة اتحرقت منك كانت إيه؟", ["#مطبخ", "#يوميات"], "الأكل بيتحرق منك وانت على الموبايل؟"),
 "614": ("النجاح يتعاد 614 (هوك 403): «النت بيفصل 9 بالليل»", "النت بيفصل كل يوم 9 بالليل… وأخيراً كريم عرف السبب 📶", "النت عندك بيفصل إمتى؟", ["#واي_فاي", "#يوميات"], "النت بيفصل عندك كل يوم الساعة 9؟"),
})
SLOTS = [("2026-12-31", "13:00", "611"), ("2027-01-01", "21:00", "613"), ("2027-01-03", "21:00", "612"), ("2027-01-05", "21:00", "614")]
if __name__ == "__main__":
    f = sys.argv[1]; only = set(sys.argv[2:]) or {n for *_, n in SLOTS}
    rows = list(csv.DictReader(open(f, encoding="utf-8-sig"))); cols = list(rows[0].keys())
    days = [r for r in rows if r["اليوم"].isdigit()]; busy = {(r["التاريخ"], r["الساعة_القاهرة"]): r["رقم_الريل"] for r in days}
    base = next(int(r["اليوم"]) for r in days if r["التاريخ"] == "2026-12-29"); new = []
    for date, hour, n in SLOTS:
        if n not in only or busy.get((date, hour)) == n: continue
        assert (date, hour) not in busy, f"{date} {hour} مشغولة بريل {busy[(date, hour)]}"
        for p in ("تيك توك", "يوتيوب Shorts", "إنستجرام", "فيسبوك"):
            new.append({"اليوم": str(base + (dt.date.fromisoformat(date) - dt.date(2026, 12, 29)).days), "التاريخ": date, "الساعة_القاهرة": hour,
                        "الساعة_الكويت": "14:00" if hour == "13:00" else "22:00", "المنصة": p, "رقم_الريل": n, "الريل": W.C[n][0],
                        "عنوان_يوتيوب": f"{W.C[n][4]} | سيبهالي #Shorts" if p.startswith("يوتيوب") else "", "الكابشن": W.caption(n, p), "علامة_AI_على_البوست": "نعم"})
    i1 = rows.index(days[-1]) + 1; rows[i1:i1] = new
    w = csv.DictWriter(open(f, "w", encoding="utf-8-sig", newline=""), fieldnames=cols); w.writeheader(); w.writerows(rows); print("صفوف جديدة", len(new))
