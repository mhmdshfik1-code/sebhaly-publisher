"""نسخ تحليل 2027-01-01 (616 و619 و620 و621) بنفس طريقة schedule_61x.py. python3 winners_reels/schedule_62x.py content/schedule.csv
الأصل: يضيف نسخ «النجاح يتعاد» 611–614 (تحليل 2026-12-25) لخانات «نسخة كسبان» في خطة 30/12. python3 winners_reels/schedule_61x.py content/schedule.csv
تشغيله مرتين مابيكررش، وخانة مشغولة بريل تاني = خطأ."""
import csv, sys, os, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "daily_reels"))
import schedule_week1 as W
W.C.update({  # سؤال مفتوح واحد، مافيش «اكتب كلمة» ولا «منشن» (قاعدة v3)
 "619": ("النجاح يتعاد 619 (من 509): «ممتاز، استمر × 40»", "40 شهادة «ممتاز، استمر»… وآخر واحدة «يا سيد» ✍️", "إيه الجملة اللي بتكتبها كل يوم؟", ["#مدرسين", "#يوميات"], "بتكتب نفس الجملة 40 مرة؟"),
 "616": ("النجاح يتعاد 616 (هوك 403): «الغسالة بترن»", "الغسالة بترن 3 مرات وهي فاضية… وأخيراً عُمَر عرف السبب 🧺", "إيه أغرب منبّه صحّاك؟", ["#البيت", "#يوميات"], "الغسالة بترن عندك كل شوية؟"),
 "620": ("النجاح يتعاد 620 (من 509): «السعر كام؟»", "«السعر كام؟» وهو مكتوب في البوست… العميل رقم 25 النهارده 💬", "إيه السؤال اللي بيتكرر عليك كل يوم؟", ["#فريلانس", "#يوميات"], "بترد على نفس السؤال طول اليوم؟"),
 "621": ("النجاح يتعاد 621 (509 جزء 2): «الحصة اتلغت»", "حضّر الجمعة كلها… ولقى الفصل فاضي 📚", "إيه أكتر حاجة حضّرتها على الفاضي؟", ["#مدرسين", "#يوميات"], "بتتعب في التحضير والحصة تطير؟"),
})
SLOTS = [("2027-01-07", "13:00", "619"), ("2027-01-08", "21:00", "616"), ("2027-01-10", "21:00", "620"), ("2027-01-12", "13:00", "621")]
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
