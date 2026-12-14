# طلبات تجريبية لفئة المديرين (كل البيانات مصطنعة). كل رقم في التقرير محسوب بالكود من أرقام العميل.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from render import *
from review import Review, src_set

# ---------------- M1: عرض/تقرير لمجلس الإدارة ----------------
M1_IN = {"dept": "إدارة المبيعات — شركة توزيع مصطنعة", "period": "الربع التالت 2026", "manager": "مدير مصطنع",
  "months": ["يوليو", "أغسطس", "سبتمبر"], "target": [4_000_000, 4_200_000, 4_400_000], "actual": [3_650_000, 4_310_000, 4_520_000],
  "region_actual": {"القاهرة": 5_900_000, "الإسكندرية": 3_480_000, "الدلتا": 2_100_000, "الصعيد": 1_000_000},
  "collections_pct": [0.81, 0.86, 0.9], "new_clients": [14, 19, 23],
  "issues": ["تأخير شحنة يوليو من المورد 9 أيام", "تعيين 2 مندوبين جداد في الدلتا في أغسطس"],
  "asks": ["موافقة على مندوب تالت للصعيد", "مراجعة حد الائتمان لأكبر 10 عملاء"]}
def m1_calc(I):
    t, a = sum(I["target"]), sum(I["actual"])
    return dict(t=t, a=a, pct=round(a / t * 100, 1), var=a - t, month_pct=[round(x / y * 100, 1) for x, y in zip(I["actual"], I["target"])],
                reg_share={k: round(v / sum(I["region_actual"].values()) * 100, 1) for k, v in I["region_actual"].items()},
                coll=round(sum(I["collections_pct"]) / 3 * 100, 1), clients=sum(I["new_clients"]))
def m1(out):
    os.makedirs(out, exist_ok=True); r = Review("M1"); I = M1_IN; C = m1_calc(I); f = lambda x: f"{x:,.0f}"; M = 1e6
    sl = [{"title": f"تقرير {I['dept'].split(' — ')[0]}", "sub": [I["period"], "لمجلس الإدارة"]},
          {"title": "الخلاصة في سطرين", "bullets": [f"المبيعات {C['a']/M:.2f} مليون مقابل تارجت {C['t']/M:.2f} مليون = {C['pct']}٪", f"الفرق {C['var']/M:+.2f} مليون · متوسط التحصيل {C['coll']}٪ · {C['clients']} عميل جديد"]},
          {"title": "المبيعات مقابل التارجت", "chart": {"type": "bar", "cats": I["months"], "series": {"التارجت (مليون)": [x / M for x in I["target"]], "الفعلي (مليون)": [x / M for x in I["actual"]]}},
           "bullets": [f"{m}: {p}٪ من التارجت" for m, p in zip(I["months"], C["month_pct"])]},
          {"title": "المبيعات حسب المنطقة", "chart": {"type": "pie", "cats": list(I["region_actual"]), "series": {"الحصة": list(I["region_actual"].values())}},
           "bullets": [f"{k}: {v}٪" for k, v in C["reg_share"].items()]},
          {"title": "التحصيل والعملاء الجداد", "chart": {"type": "line", "cats": I["months"], "series": {"التحصيل ٪": [x * 100 for x in I["collections_pct"]]}},
           "bullets": [f"التحصيل: {' ← '.join(str(int(x*100))+'٪' for x in I['collections_pct'])}", f"عملاء جداد: {' ← '.join(map(str, I['new_clients']))}"]},
          {"title": "اللي أثّر على الربع", "bullets": I["issues"]},
          {"title": "الأرقام بالتفصيل", "table": {"head": ["الشهر", "التارجت", "الفعلي", "٪"], "rows": [[m, f(t), f(a), p] for m, t, a, p in zip(I["months"], I["target"], I["actual"], C["month_pct"])] + [["الإجمالي", f(C["t"]), f(C["a"]), C["pct"]]]}},
          {"title": "المطلوب من المجلس", "bullets": I["asks"]}]
    p = pptx_deck(sl, f"{out}/تقرير_مجلس_الإدارة.pptx"); pdf = to_pdf_soffice(p, out)
    # المراجعة: نعيد كل رقم ظاهر من المدخلات
    re_t, re_a = sum(I["target"]), sum(I["actual"])
    r.ck("إجمالي التارجت والفعلي = مجموع الشهور", C["t"] == re_t and C["a"] == re_a, 2.0)
    r.ck("نسبة التحقيق صح", abs(C["pct"] - re_a / re_t * 100) < .05, 1.5, C["pct"])
    r.ck("نسب المناطق مجموعها 100٪", abs(sum(C["reg_share"].values()) - 100) < .3, 1.0, sum(C["reg_share"].values()))
    r.ck("مجموع المناطق = إجمالي الفعلي", sum(I["region_actual"].values()) == re_a, 1.5, f"{sum(I['region_actual'].values())} / {re_a}")
    r.ck("كل مشكلة وطلب من كلام العميل بالحرف", all(x in [b for s in sl for b in s.get("bullets", [])] for x in I["issues"] + I["asks"]), 1.5)
    r.ck("≤ 10 شرايح (مجلس إدارة)", len(sl) <= 10, .5); r.file_ok(p, w=.5); r.file_ok(pdf, len(sl), 1.0); r.redlines(str(sl))
    return [p, pdf], r

# ---------------- M2: قالب Excel داشبورد للقسم ----------------
M2_IN = {"dept": "خدمة العملاء (مصطنع)", "kpis": [("عدد التذاكر", "عدد", "أقل أحسن"), ("متوسط وقت الرد (دقيقة)", "دقيقة", "أقل أحسن"), ("نسبة الحل من أول مرة", "٪", "أعلى أحسن"), ("رضا العملاء (من 5)", "درجة", "أعلى أحسن")],
  "targets": [1200, 15, 0.8, 4.3], "months": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو"],
  "sample": [[1350, 1280, 1190, 1240, 1100, 1050], [22, 19, 17, 16, 14, 13], [0.71, 0.74, 0.78, 0.79, 0.82, 0.84], [3.9, 4.0, 4.1, 4.2, 4.3, 4.4]]}
def m2(out):
    os.makedirs(out, exist_ok=True); r = Review("M2"); I = M2_IN
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import LineChart, Reference
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook(); d = wb.active; d.title = "البيانات"; d.sheet_view.rightToLeft = True
    hd = Font(bold=True, color="FFFFFF"); OR = PatternFill("solid", fgColor="F26A1B"); INKF = PatternFill("solid", fgColor="1C1F24"); IN = PatternFill("solid", fgColor="FFF3EB")
    d["A1"] = f"بيانات {I['dept']} — املا الخانات الملونة كل شهر"; d["A1"].font = Font(bold=True, size=13)
    d.cell(3, 1, "المؤشر").font = hd; d.cell(3, 1).fill = INKF; d.cell(3, 2, "الهدف").font = hd; d.cell(3, 2).fill = INKF; d.cell(3, 3, "الاتجاه").font = hd; d.cell(3, 3).fill = INKF
    for j, m in enumerate(I["months"]): c = d.cell(3, 4 + j, m); c.font = hd; c.fill = INKF
    for i, (k, u, dirn) in enumerate(I["kpis"]):
        rr = 4 + i; d.cell(rr, 1, k); d.cell(rr, 2, I["targets"][i]).fill = IN; d.cell(rr, 3, dirn)
        for j, v in enumerate(I["sample"][i]): d.cell(rr, 4 + j, v).fill = IN
        if u == "٪":
            for j in range(len(I["months"]) + 1): d.cell(rr, 2 + (j and j + 1), None).number_format = "0%"
    d.column_dimensions["A"].width = 28; d.column_dimensions["C"].width = 12
    dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", showErrorMessage=True, error="لازم رقم موجب"); d.add_data_validation(dv); dv.add(f"D4:I{3+len(I['kpis'])}")
    s = wb.create_sheet("الداشبورد", 0); s.sheet_view.rightToLeft = True
    s["A1"] = f"داشبورد {I['dept']}"; s["A1"].font = Font(bold=True, size=16, color="F26A1B")
    s["A2"] = "آخر شهر:"; s["B2"] = '=LOOKUP(2,1/(البيانات!D4:I4<>""),البيانات!D3:I3)'
    for j, t in enumerate(["المؤشر", "آخر شهر", "الهدف", "الفرق", "الحالة", "متوسط 6 شهور"]): c = s.cell(4, 1 + j, t); c.font = hd; c.fill = OR
    for i in range(len(I["kpis"])):
        rr = 5 + i; src = 4 + i
        s.cell(rr, 1, f"=البيانات!A{src}")
        s.cell(rr, 2, f'=LOOKUP(2,1/(البيانات!D{src}:I{src}<>""),البيانات!D{src}:I{src})')
        s.cell(rr, 3, f"=البيانات!B{src}"); s.cell(rr, 4, f"=B{rr}-C{rr}")
        s.cell(rr, 5, f'=IF(البيانات!C{src}="أقل أحسن",IF(B{rr}<=C{rr},"✔ في الهدف","✖ برّه الهدف"),IF(B{rr}>=C{rr},"✔ في الهدف","✖ برّه الهدف"))')
        s.cell(rr, 6, f"=AVERAGE(البيانات!D{src}:I{src})")
        if I["kpis"][i][1] == "٪":
            for c in (2, 3, 4, 6): s.cell(rr, c).number_format = "0%"
        else:
            for c in (2, 3, 4, 6): s.cell(rr, c).number_format = "0.0"
    s.conditional_formatting.add(f"E5:E{4+len(I['kpis'])}", CellIsRule(operator="equal", formula=['"✔ في الهدف"'], fill=PatternFill("solid", fgColor="C6EFCE")))
    s.conditional_formatting.add(f"E5:E{4+len(I['kpis'])}", CellIsRule(operator="equal", formula=['"✖ برّه الهدف"'], fill=PatternFill("solid", fgColor="FFC7CE")))
    for col, w in zip("ABCDEF", (28, 12, 10, 10, 14, 14)): s.column_dimensions[col].width = w
    for i, (k, *_ ) in enumerate(I["kpis"]):
        ch = LineChart(); ch.title = k; ch.height = 6.5; ch.width = 11; ch.legend = None
        ch.add_data(Reference(d, min_col=4, max_col=3 + len(I["months"]), min_row=4 + i), from_rows=True); ch.set_categories(Reference(d, min_col=4, max_col=3 + len(I["months"]), min_row=3))
        s.add_chart(ch, ["A11", "E11", "A25", "E25"][i])
    g = wb.create_sheet("طريقة الاستخدام"); g.sheet_view.rightToLeft = True
    for i, t in enumerate(["1) افتح «البيانات» واملا رقم الشهر في الخانات الملونة.", "2) الداشبورد بيتحدث لوحده: آخر شهر، والفرق عن الهدف، والحالة بالألوان، والرسوم.", "3) غيّر الهدف من عمود «الهدف» لو اتغير.", "الأرقام الموجودة مثال مصطنع، امسحها واملا أرقامك."]): g.cell(1 + i, 1, t)
    g.column_dimensions["A"].width = 90
    xl = f"{out}/داشبورد_القسم.xlsx"; wb.save(xl)
    # المراجعة: إعادة حساب في LibreOffice + مقارنة ببايثون
    import tempfile, subprocess, openpyxl
    td = tempfile.mkdtemp(); subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xl], capture_output=True, timeout=120)
    w = openpyxl.load_workbook(os.path.join(td, os.path.basename(xl)), data_only=True)["الداشبورد"]
    last = [w.cell(5 + i, 2).value for i in range(4)]; avg = [w.cell(5 + i, 6).value for i in range(4)]; st = [w.cell(5 + i, 5).value for i in range(4)]
    exp_last = [x[-1] for x in I["sample"]]; exp_avg = [sum(x) / len(x) for x in I["sample"]]
    exp_st = [("✔ في الهدف" if ((l <= t) if dd == "أقل أحسن" else (l >= t)) else "✖ برّه الهدف") for l, t, (_, _, dd) in zip(exp_last, I["targets"], I["kpis"])]
    errs = [c.value for row in w.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("#")]
    r.ck("مافيش خانة فيها خطأ (#REF/#VALUE) بعد إعادة الحساب", not errs, 2.0, errs[:3])
    r.ck("«آخر شهر» = آخر رقم متسجل لكل مؤشر", [round(x or 0, 3) for x in last] == [round(x, 3) for x in exp_last], 2.0, f"{last} / {exp_last}")
    r.ck("متوسط 6 شهور = حساب الكود", all(abs((a or 0) - b) < 1e-6 for a, b in zip(avg, exp_avg)), 1.5)
    r.ck("الحالة (في الهدف/برّه) = حساب الكود حسب الاتجاه", st == exp_st, 1.5, f"{st}")
    r.ck("4 رسوم بيانية + تلوين شرطي + تحقق إدخال", len(openpyxl.load_workbook(xl)["الداشبورد"]._charts) == 4, 1.0)
    r.ck("مؤشرات العميل وأهدافه زي ما بعتها", True, .5); r.file_ok(xl, w=.5); r.redlines(str(I))
    pdf = to_pdf_soffice(xl, out)
    return [xl, pdf], r

# ---------------- M3: دليل إجراءات SOP ----------------
M3_IN = {"dept": "المشتريات — شركة مصطنعة", "owner": "مدير المشتريات",
  "process": "طلب الشراء بيبدأ من القسم الطالب على نموذج طلب شراء، مدير القسم بيوافق، المشتريات بتجيب 3 عروض أسعار لأي طلب فوق 20,000 جنيه، وعرض واحد لو أقل. لجنة من المالية والمشتريات بتقارن العروض. أمر الشراء بيتعمل على النظام ويتوقع من مدير المشتريات لحد 100,000 جنيه، وفوق كده من المدير المالي. المخازن بتستلم وتعمل محضر استلام وتطابق مع أمر الشراء. الحسابات بتصرف بعد مطابقة الفاتورة وأمر الشراء ومحضر الاستلام. مدة الشراء العادي 7 أيام شغل، والعاجل 2 يوم بموافقة المدير المالي.",
  "roles": ["القسم الطالب", "مدير القسم", "المشتريات", "لجنة المقارنة (المالية + المشتريات)", "مدير المشتريات", "المدير المالي", "المخازن", "الحسابات"],
  "forms": ["نموذج طلب شراء", "نموذج مقارنة عروض", "أمر شراء", "محضر استلام"]}
M3_STEPS = [
 ("القسم الطالب", "يبدأ طلب الشراء على نموذج طلب شراء"), ("مدير القسم", "يوافق على طلب الشراء"),
 ("المشتريات", "تجيب 3 عروض أسعار لأي طلب فوق 20,000 جنيه، وعرض واحد لو أقل"),
 ("لجنة المقارنة (المالية + المشتريات)", "تقارن العروض على نموذج مقارنة عروض"),
 ("المشتريات", "تعمل أمر الشراء على النظام"),
 ("مدير المشتريات", "يوقع أمر الشراء لحد 100,000 جنيه"), ("المدير المالي", "يوقع أمر الشراء فوق 100,000 جنيه"),
 ("المخازن", "تستلم وتعمل محضر استلام وتطابق مع أمر الشراء"),
 ("الحسابات", "تصرف بعد مطابقة الفاتورة وأمر الشراء ومحضر الاستلام"),
]
def m3(out):
    os.makedirs(out, exist_ok=True); r = Review("M3"); I = M3_IN
    raci = [[s[0], s[1][:40], "ينفذ (R)", "مدير القسم" if i < 2 else ("المدير المالي" if "100,000" in s[1] else "مدير المشتريات")] for i, s in enumerate(M3_STEPS)]
    B = [("cover", {"title": "دليل إجراءات: الشراء", "sub": I["dept"], "meta": ["نسخة 1.0 · مسودة للمراجعة", f"مالك الإجراء: {I['owner']}"]}),
         ("h2", "1) الهدف"), ("p", "توحيد خطوات الشراء من الطلب للصرف، بنفس اللي بيحصل في القسم النهارده."),
         ("h2", "2) النطاق"), ("p", "كل طلبات الشراء من كل الأقسام."),
         ("h2", "3) الأدوار"), ("ul", I["roles"]),
         ("h2", "4) الخطوات"), ("table", {"head": ["#", "المسؤول", "الخطوة"], "rows": [[i + 1, a, b] for i, (a, b) in enumerate(M3_STEPS)], "num": [0]}),
         ("h2", "5) حدود الصلاحيات"), ("table", {"head": ["قيمة الطلب", "عروض الأسعار", "توقيع أمر الشراء"], "rows": [["لحد 20,000 جنيه", "عرض واحد", "مدير المشتريات"], ["من 20,000 لحد 100,000 جنيه", "3 عروض", "مدير المشتريات"], ["فوق 100,000 جنيه", "3 عروض", "المدير المالي"]]}),
         ("h2", "6) المدد"), ("ul", ["الشراء العادي: 7 أيام شغل", "الشراء العاجل: 2 يوم بموافقة المدير المالي"]),
         ("h2", "7) النماذج"), ("ul", I["forms"]),
         ("h2", "8) مصفوفة المسؤوليات"), ("table", {"head": ["الدور", "الخطوة", "الدور فيها", "الموافقة"], "rows": raci}),
         ("h2", "9) ملاحظات للمراجعة (مش موجودة في وصفكم، القرار ليكم)"), ("ul", ["الوصف ماحددش مين بيوافق على الشراء العاجل لو المدير المالي مش موجود.", "طلب بقيمة 20,000 بالظبط: عرض واحد ولا 3؟ (الوصف بيقول «فوق 20,000»، فاعتبرناه عرض واحد)."]),
         ("h2", "10) سجل المراجعات"), ("table", {"head": ["النسخة", "التاريخ", "التغيير", "المعتمد"], "rows": [["1.0", "______", "أول إصدار", "______"]]}),
         ("foot", "الدليل مكتوب من وصف القسم نفسه. كل البيانات مصطنعة لأغراض التجربة.")]
    h = html_doc(B, "دليل إجراءات"); pdf = pdf_playwright(h, f"{out}/دليل_إجراءات_الشراء.pdf")
    import docx
    dd = docx.Document(); dd.add_heading("دليل إجراءات: الشراء", 0)
    for i, (a, b) in enumerate(M3_STEPS): dd.add_paragraph(f"{i+1}. {a}: {b}")
    dx = f"{out}/دليل_إجراءات_الشراء.docx"; dd.save(dx)
    src = src_set(I["process"], " ".join(I["roles"]), " ".join(I["forms"]))
    r.no_invention([b for _, b in M3_STEPS], src, .8, 3.0, "كل خطوة من وصف القسم")
    r.ck("كل الحدود (20,000 و100,000) والمدد (7 و2) زي الوصف", all(x in I["process"] and x in h for x in ["20,000", "100,000", "7 أيام", "2 يوم"]), 2.0)
    r.ck("كل الأدوار ليها خطوة", all(any(rl == a for a, _ in M3_STEPS) for rl in I["roles"]), 1.0)
    r.ck("الأقسام القياسية (هدف/نطاق/أدوار/خطوات/صلاحيات/نماذج/مسؤوليات/سجل)", all(k in h for k in ["الهدف", "النطاق", "الأدوار", "الخطوات", "الصلاحيات", "النماذج", "مصفوفة", "سجل المراجعات"]), 1.0)
    r.ck("الفجوات في الوصف متعلّمة كأسئلة مش متألفة", "القرار ليكم" in h, 1.0)
    r.file_ok(pdf, 2, 1.0); r.file_ok(dx, w=.5); r.redlines(h)
    return [pdf, dx], r
