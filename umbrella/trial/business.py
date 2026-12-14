# طلبات تجريبية لفئة أصحاب المشاريع (كل البيانات مصطنعة). الخط الأحمر: مستندات بس (منيو، بروفايل، خطة).
# ممنوع بوستات سوشيال أو إدارة صفحات (ده مشروع «عُمَر» المنفصل ف-019). مافيش وعد بمبيعات أو أرباح.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from render import *
from review import Review, src_set

# ---------------- B1: منيو PDF ----------------
B1_IN = {"name": "كافيه ركنة (اسم مصطنع)", "tagline": "قهوة وفطار طول اليوم", "address": "عنوان مصطنع للتجربة — مدينة نصر", "hours": "يومياً من 8 الصبح لـ 12 بالليل",
    "phone": "01000000000 (رقم مصطنع)",
    "menu": {
        "قهوة": [("إسبريسو", 35, "شوت واحد"), ("دبل إسبريسو", 50, ""), ("كابتشينو", 55, "لبن مبخر ورغوة"), ("لاتيه", 60, ""), ("قهوة تركي", 30, "سادة أو مظبوط أو زيادة"), ("آيس لاتيه", 65, "")],
        "مشروبات تانية": [("شاي بالنعناع", 20, ""), ("هوت شوكليت", 55, ""), ("عصير برتقال فريش", 45, ""), ("ليمون نعناع", 40, ""), ("مياه معدنية", 10, "")],
        "فطار": [("فول بالزيت الحار", 35, "عيش بلدي وسلطة"), ("طعمية بالسمسم (6 قطع)", 30, ""), ("أومليت بالجبنة", 55, "بيضتين وجبنة رومي"), ("فطار ركنة", 95, "فول وطعمية وبيض وجبنة ومشروب")],
        "حلو": [("كيكة شوكولاتة", 60, "شريحة"), ("بسبوسة", 35, ""), ("وافل بالنوتيلا", 75, "")],
    }, "notes": ["الأسعار شاملة الضريبة (حسب كلام صاحب المكان في الطلب)", "التوصيل للمنطقة المحيطة بس"]}
def b1(out):
    os.makedirs(out, exist_ok=True); r = Review("B1")
    body = [f"<div style='text-align:center;margin-bottom:14pt'><div style='font:900 30pt Cairo;color:{ORG}'>{E(B1_IN['name'])}</div><div style='color:{MUT}'>{E(B1_IN['tagline'])}</div></div><div class=cols2>"]
    for cat, items in B1_IN["menu"].items():
        body.append(f"<div class=menu-cat><h2>{E(cat)}</h2>")
        for n, p, d in items:
            body.append(f"<div class=menu-item><span>{E(n)}{'<span class=d>'+E(d)+'</span>' if d else ''}</span><span class=pr>{p} ج</span></div>")
        body.append("</div>")
    body.append("</div>")
    B = [("raw", "".join(body)), ("note", " · ".join(B1_IN["notes"])), ("kv", [("العنوان", B1_IN["address"]), ("المواعيد", B1_IN["hours"]), ("للطلب", B1_IN["phone"])])]
    h = html_doc(B, B1_IN["name"]); pdf = pdf_playwright(h, f"{out}/منيو.pdf")
    # المراجعة: كل صنف وسعره زي الطلب بالظبط ومافيش صنف زيادة
    import re
    got = re.findall(r"<div class=menu-item><span>(.*?)(?:<span class=d>.*?</span>)?</span><span class=pr>(\d+) ج</span>", h)
    want = [(E(n), str(p)) for items in B1_IN["menu"].values() for n, p, _ in items]
    r.ck("كل الأصناف والأسعار زي الطلب بالظبط", got == want, 3.0, f"{len(got)}/{len(want)}")
    r.ck("مافيش صنف أو سعر مؤلف", len(got) == len(want), 2.0)
    r.ck("بيانات التواصل والمواعيد من الطلب", all(B1_IN[k] in h for k in ("address", "hours", "phone")), 1.0)
    r.file_ok(pdf, 1, 1.0); r.redlines(h)
    r.ck("صفحتين بالكتير (منيو بيتبعت على الموبايل)", pdf_pages(pdf) <= 2, 1.0, pdf_pages(pdf))
    return [pdf], r

# ---------------- B2: بروفايل نشاط ----------------
B2_IN = {"name": "النخلة للألوميتال (اسم مصطنع)", "since": 2014, "city": "الجيزة", "team": 9,
    "about": "ورشة ألوميتال عائلية في الجيزة شغالة من 2014، فيها 9 فنيين، وبتعمل شبابيك وأبواب ومطابخ ألوميتال للشقق والمحلات.",
    "services": ["شبابيك ألوميتال جرار ومفصلي", "أبواب بلكونات ومحلات", "مطابخ ألوميتال", "واجهات زجاج للمحلات", "صيانة وتغيير أكسسوارات"],
    "process": ["معاينة وقياس في المكان", "عرض سعر مكتوب بالخامات", "تصنيع في الورشة", "تركيب وتنضيف المكان", "فترة صيانة مجانية على التركيب حسب العقد"],
    "projects": [("عمارة سكنية مصطنعة — فيصل", "48 شباك جرار لـ 12 شقة", 2025), ("محل ملابس مصطنع — الهرم", "واجهة زجاج وباب سيكوريت", 2025), ("شقة مصطنعة — الدقي", "مطبخ ألوميتال كامل", 2026)],
    "strengths": ["خامات قطاعات معروفة في السوق المصري (من غير ذكر ماركة)", "مواعيد تسليم مكتوبة في العقد", "فريق ثابت من 9 فنيين"],
    "contact": ["التليفون: 01000000001 (مصطنع)", "العنوان: عنوان مصطنع — الجيزة", "المواعيد: السبت للخميس 9–6"]}
def b2(out):
    os.makedirs(out, exist_ok=True); r = Review("B2"); I = B2_IN
    B = [("cover", {"title": I["name"], "sub": "بروفايل النشاط", "meta": [f"من {I['since']} · {I['city']} · {I['team']} فنيين"]}),
         ("h1", "مين إحنا"), ("p", I["about"]),
         ("kv", [("سنة البداية", I["since"]), ("المكان", I["city"]), ("عدد الفريق", f"{I['team']} فنيين")]),
         ("h2", "خدماتنا"), ("ul", I["services"]), ("h2", "طريقة الشغل"), ("ol", I["process"]),
         ("h2", "ليه تتعامل معانا"), ("ul", I["strengths"]), ("break",), ("h1", "نماذج من شغلنا"),
         ("table", {"head": ["المشروع", "الشغل", "السنة"], "rows": [[a, b, c] for a, b, c in I["projects"]], "num": [2]}),
         ("note", "الصور الحقيقية للمشاريع بيضيفها صاحب الورشة (مانحطش صور مش بتاعته)."),
         ("h2", "التواصل"), ("ul", I["contact"]), ("foot", "كل البيانات في الملف ده مصطنعة لأغراض التجربة.")]
    h = html_doc(B, I["name"]); pdf = pdf_playwright(h, f"{out}/بروفايل_النشاط.pdf")
    src = src_set(I["about"], " ".join(I["services"] + I["process"] + I["strengths"] + I["contact"]), " ".join(f"{a} {b} {c}" for a, b, c in I["projects"]), I["name"], I["city"])
    pieces = [I["about"]] + I["services"] + I["process"] + I["strengths"] + [f"{a} {b}" for a, b, _ in I["projects"]]
    r.no_invention(pieces, src, .7, 3.0)
    r.ck("كل المشاريع والسنين زي الطلب", all(a in h and str(c) in h for a, _, c in I["projects"]), 1.5)
    r.ck("الأرقام (سنة/عدد الفريق) زي الطلب", f"{I['team']} فنيين" in h and str(I["since"]) in h, 1.0)
    r.ck("الأقسام الأساسية (مين إحنا/خدمات/طريقة/شغلنا/تواصل)", all(k in h for k in ["مين إحنا", "خدماتنا", "طريقة الشغل", "نماذج من شغلنا", "التواصل"]), 1.0)
    r.ck("مافيش بوستات سوشيال ولا إدارة صفحات (ف-019)", not any(k in h for k in ["بوست", "منشور", "هاشتاج"]), 1.0)
    r.file_ok(pdf, 2, 1.0); r.redlines(h)
    return [pdf], r

# ---------------- B3: خطة عمل مبسطة + أرقام ----------------
B3_IN = {"name": "مطبخ بيتي أونلاين (مشروع مصطنع)", "idea": "أكل بيتي بيتطبخ في مطبخ صغير مؤجر ويتوصل بالطلب في المنطقة.",
    "startup": {"تجهيز المطبخ والأدوات": 60000, "تلاجة وفريزر": 35000, "تراخيص وورق": 8000, "تغليف أول شهرين": 7000, "رأس مال عامل": 20000},
    "fixed_monthly": {"إيجار": 6000, "مرتب طباخ": 7000, "مرتب مساعد": 4500, "كهربا وغاز ومياه": 2500, "إنترنت وموبايل": 500},
    "avg_order": 180, "var_cost_pct": 0.55, "delivery_cost_per_order": 15,
    "orders_per_month": {"متحفظ": 150, "متوسط": 250, "متفائل": 400}}
def b3_calc(I):
    st = sum(I["startup"].values()); fx = sum(I["fixed_monthly"].values())
    cm = I["avg_order"] * (1 - I["var_cost_pct"]) - I["delivery_cost_per_order"]   # هامش المساهمة للطلب
    be = math.ceil(fx / cm)
    sc = {}
    for k, n in I["orders_per_month"].items():
        rev = n * I["avg_order"]; var = n * (I["avg_order"] * I["var_cost_pct"] + I["delivery_cost_per_order"]); prof = rev - var - fx
        sc[k] = dict(orders=n, rev=rev, var=round(var), fixed=fx, profit=round(prof), payback=(math.ceil(st / prof) if prof > 0 else None))
    return dict(startup=st, fixed=fx, cm=round(cm, 2), breakeven=be, sc=sc)
def b3(out):
    os.makedirs(out, exist_ok=True); r = Review("B3"); I = B3_IN; C = b3_calc(I)
    f = lambda x: f"{x:,.0f}"
    B = [("cover", {"title": "خطة عمل مبسطة", "sub": I["name"], "meta": ["كل الأرقام من بيانات صاحب المشروع، والحسابات بالكود", "تقدير مش وعد: الأرقام الفعلية بتتحدد بالسوق"]}),
         ("h1", "الفكرة"), ("p", I["idea"]),
         ("h2", "1) تكلفة البداية"), ("table", {"head": ["البند", "جنيه"], "rows": [[k, f(v)] for k, v in I["startup"].items()] + [["الإجمالي", f(C["startup"])]], "num": [1]}),
         ("h2", "2) المصاريف الثابتة في الشهر"), ("table", {"head": ["البند", "جنيه"], "rows": [[k, f(v)] for k, v in I["fixed_monthly"].items()] + [["الإجمالي", f(C["fixed"])]], "num": [1]}),
         ("h2", "3) الطلب الواحد"), ("kv", [("متوسط الطلب", f"{I['avg_order']} ج"), ("تكلفة الخامات والتغليف", f"{int(I['var_cost_pct']*100)}٪ من الطلب"), ("التوصيل", f"{I['delivery_cost_per_order']} ج للطلب"), ("الباقي من كل طلب (هامش المساهمة)", f"{C['cm']} ج")]),
         ("h2", "4) نقطة التعادل"), ("p", f"المشروع بيغطي مصاريفه الثابتة عند {C['breakeven']} طلب في الشهر تقريباً (= {f(C['fixed'])} ÷ {C['cm']})."),
         ("h2", "5) 3 سيناريوهات في الشهر"),
         ("table", {"head": ["السيناريو", "طلبات", "إيراد", "تكاليف متغيرة", "ثابتة", "صافي الشهر", "استرداد رأس المال"], "num": [1, 2, 3, 4, 5],
                    "rows": [[k, v["orders"], f(v["rev"]), f(v["var"]), f(v["fixed"]), f(v["profit"]), (f"{v['payback']} شهر" if v["payback"] else "مافيش استرداد")] for k, v in C["sc"].items()]}),
         ("p", f"الخلاصة بأرقامك: أقل من {C['breakeven']} طلب في الشهر = خسارة شهرية. السيناريو المتحفظ والمتوسط تحت نقطة التعادل، والمتفائل بس اللي بيكسب."
               if sum(1 for v in C["sc"].values() if v["profit"] < 0) == 2 else f"الخلاصة: نقطة التعادل {C['breakeven']} طلب في الشهر."),
         ("note", "دي حسابات من أرقامك انت. مش وعد بمكسب: الطلب الفعلي بيتحدد بالسوق والجودة والتسويق. راجع الإيجار والمرتبات قبل ما تبدأ."),
         ("h2", "6) أسئلة لازم تجاوبها قبل ما تبدأ"), ("ul", ["هتجيب أول 150 طلب في الشهر منين؟", "لو الخامات غليت 10٪ هامشك هيبقى كام؟ (الملف الـ Excel بيحسبها لو غيرت النسبة)", "التراخيص المطلوبة في منطقتك بالظبط إيه؟"]),
         ("foot", "كل البيانات في الملف ده مصطنعة لأغراض التجربة.")]
    h = html_doc(B, "خطة عمل"); pdf = pdf_playwright(h, f"{out}/خطة_العمل.pdf")
    # Excel بالمعادلات (العميل يغيّر الرقم والحساب يتحدث)
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook(); ws = wb.active; ws.title = "الخطة"; ws.sheet_view.rightToLeft = True
    hd = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="F26A1B"); inp = PatternFill("solid", fgColor="FFF3EB")
    ws["A1"] = "خطة عمل مبسطة — " + I["name"]; ws["A1"].font = Font(bold=True, size=14)
    row = 3; ws.cell(row, 1, "تكلفة البداية").font = Font(bold=True); row += 1; s0 = row
    for k, v in I["startup"].items(): ws.cell(row, 1, k); c = ws.cell(row, 2, v); c.fill = inp; row += 1
    ws.cell(row, 1, "الإجمالي").font = Font(bold=True); ws.cell(row, 2, f"=SUM(B{s0}:B{row-1})"); START = f"B{row}"; row += 2
    ws.cell(row, 1, "المصاريف الثابتة/شهر").font = Font(bold=True); row += 1; f0 = row
    for k, v in I["fixed_monthly"].items(): ws.cell(row, 1, k); c = ws.cell(row, 2, v); c.fill = inp; row += 1
    ws.cell(row, 1, "الإجمالي").font = Font(bold=True); ws.cell(row, 2, f"=SUM(B{f0}:B{row-1})"); FIXC = f"B{row}"; row += 2
    for lab, val in (("متوسط الطلب", I["avg_order"]), ("نسبة الخامات والتغليف", I["var_cost_pct"]), ("التوصيل للطلب", I["delivery_cost_per_order"])):
        ws.cell(row, 1, lab); c = ws.cell(row, 2, val); c.fill = inp; row += 1
    AV, VP, DL = f"B{row-3}", f"B{row-2}", f"B{row-1}"
    ws.cell(row, 1, "هامش المساهمة للطلب"); ws.cell(row, 2, f"={AV}*(1-{VP})-{DL}"); CM = f"B{row}"; row += 1
    ws.cell(row, 1, "نقطة التعادل (طلب/شهر)"); ws.cell(row, 2, f"=ROUNDUP({FIXC}/{CM},0)"); BE = f"B{row}"; row += 2
    heads = ["السيناريو", "طلبات", "إيراد", "تكاليف متغيرة", "ثابتة", "صافي الشهر", "استرداد (شهور)"]
    for j, t in enumerate(heads): c = ws.cell(row, j + 1, t); c.font = hd; c.fill = fill
    row += 1; SC0 = row
    for k, n in I["orders_per_month"].items():
        ws.cell(row, 1, k); c = ws.cell(row, 2, n); c.fill = inp
        ws.cell(row, 3, f"=B{row}*{AV}"); ws.cell(row, 4, f"=B{row}*({AV}*{VP}+{DL})"); ws.cell(row, 5, f"={FIXC}")
        ws.cell(row, 6, f"=C{row}-D{row}-E{row}"); ws.cell(row, 7, f'=IF(F{row}>0,ROUNDUP({START}/F{row},0),"مافيش استرداد")'); row += 1
    ws.cell(row + 1, 1, "الخانات الملونة مدخلات تقدر تغيّرها، والباقي بيتحسب لوحده. تقدير مش وعد.")
    for col, w in zip("ABCDEFG", (30, 14, 14, 16, 12, 14, 16)): ws.column_dimensions[col].width = w
    xl = f"{out}/خطة_العمل_أرقام.xlsx"; wb.save(xl)
    # المراجعة: نعيد الحساب في LibreOffice ونقارن بحساب بايثون
    import tempfile, openpyxl, subprocess
    td = tempfile.mkdtemp(); subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xl], capture_output=True, timeout=120)
    w2 = openpyxl.load_workbook(os.path.join(td, os.path.basename(xl)), data_only=True).active
    xl_be = w2[BE].value; xl_prof = [w2.cell(SC0 + i, 6).value for i in range(3)]
    py_prof = [v["profit"] for v in C["sc"].values()]
    r.ck("نقطة التعادل في Excel = حساب الكود", xl_be == C["breakeven"], 2.0, f"{xl_be} / {C['breakeven']}")
    r.ck("صافي الشهر في Excel = حساب الكود (3 سيناريوهات)", all(abs((a or 0) - b) < 1 for a, b in zip(xl_prof, py_prof)), 2.0, f"{xl_prof} / {py_prof}")
    r.ck("كل مدخل في الخطة من بيانات العميل", all(f(v) in h for v in list(I["startup"].values()) + list(I["fixed_monthly"].values())), 1.5)
    r.ck("فيه تنبيه «تقدير مش وعد»", "مش وعد" in h, 1.0)
    r.ck("Excel بمعادلات مش أرقام ثابتة", isinstance(openpyxl.load_workbook(xl).active[BE].value, str), 1.0)
    r.file_ok(pdf, 2, 1.0); r.file_ok(xl, w=.5); r.redlines(h)
    return [pdf, xl], r
