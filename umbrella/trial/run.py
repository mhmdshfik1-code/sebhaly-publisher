# تشغيل الـ 15 طلب تجريبي + المراجع + تجربة البدائل. الاستخدام: python3 umbrella/trial/run.py <out_dir>
import os, sys, json, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from catalog import SERVICES, net
import students, business, freelancers, teachers, managers
from render import *
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/umbrella_trial"
FN = {"S1": students.s1, "S2": students.s2, "S3": students.s3, "B1": business.b1, "B2": business.b2, "B3": business.b3,
      "F1": freelancers.f1, "F2": freelancers.f2, "F3": freelancers.f3, "T1": teachers.t1, "T2": teachers.t2, "T3": teachers.t3,
      "M1": managers.m1, "M2": managers.m2, "M3": managers.m3}
res = []
for sid, cat, name, price, ai, fmt, tool in SERVICES:
    d = os.path.join(OUT, f"{sid}_{name.replace('/', '-').replace(' ', '_')[:40]}")
    t0 = time.time(); attempts = []
    for attempt in (1, 2):   # أقل من 8 = إعادة مرة، فشل مرتين = تنبيه محمد
        try:
            files, rv = FN[sid](d); dd = rv.as_dict()
        except Exception as e:
            dd = {"service": sid, "score": 0, "pass": False, "checks": [{"check": "التشغيل", "ok": False, "w": 1, "info": traceback.format_exc()[-300:]}]}; files = []
        attempts.append(dd["score"])
        if dd["pass"]: break
    dd.update(category=cat, name=name, price=price, net=net(price, ai), formats=fmt, attempts=attempts, alert_mohamed=not dd["pass"],
              files=[os.path.relpath(f, OUT) for f in files], seconds=round(time.time() - t0, 1), sale_open=False)
    res.append(dd); print(sid, dd["score"], "PASS" if dd["pass"] else "FAIL", dd["seconds"], "ث")

# ---- تجربة البدائل (قاعدة البدائل §10) ----
FB = []; fbd = os.path.join(OUT, "_البدائل"); os.makedirs(fbd, exist_ok=True)
def tryit(tool, level, fn):
    try: p = fn(); ok = os.path.exists(p) and os.path.getsize(p) > 1500; FB.append({"tool": tool, "level": level, "ok": ok, "file": os.path.relpath(p, OUT)})
    except Exception as e: FB.append({"tool": tool, "level": level, "ok": False, "info": str(e)[:200]})
blocks = [("h1", "تجربة بديل"), ("p", "ملخص القوائم المالية: الأصول = الالتزامات + حقوق الملكية."), ("table", {"head": ["البند", "القيمة"], "rows": [["مجمل الربح", "200,000"]]})]
tryit("PDF", "أساسي: HTML + Playwright", lambda: pdf_playwright(html_doc(blocks), f"{fbd}/pdf_playwright.pdf"))
tryit("PDF", "بديل 1: WeasyPrint", lambda: pdf_weasy(html_doc(blocks), f"{fbd}/pdf_weasyprint.pdf"))
tryit("PDF", "بديل 2: reportlab", lambda: pdf_reportlab(blocks, f"{fbd}/pdf_reportlab.pdf"))
tryit("العروض", "أساسي: python-pptx", lambda: pptx_deck(students.S1_SLIDES[:3], f"{fbd}/slides_pptx.pptx"))
tryit("العروض", "بديل 1: HTML + Playwright (PDF)", lambda: slides_pdf(students.S1_SLIDES, f"{fbd}/slides_html.pdf"))
def xw():
    import xlsxwriter
    p = f"{fbd}/excel_xlsxwriter.xlsx"; wb = xlsxwriter.Workbook(p); ws = wb.add_worksheet("الداشبورد"); ws.right_to_left()
    for i, row in enumerate([["المؤشر", "يناير", "فبراير"], ["عدد التذاكر", 1350, 1280]]): ws.write_row(i, 0, row)
    ws.write_formula(1, 3, "=AVERAGE(B2:C2)"); ch = wb.add_chart({"type": "line"}); ch.add_series({"values": "=الداشبورد!$B$2:$C$2"}); ws.insert_chart("A5", ch); wb.close(); return p
def opx():
    from openpyxl import Workbook
    p = f"{fbd}/excel_openpyxl.xlsx"; wb = Workbook(); ws = wb.active; ws.append(["المؤشر", 1, 2]); ws["D1"] = "=SUM(B1:C1)"; wb.save(p); return p
tryit("Excel", "أساسي: openpyxl", opx); tryit("Excel", "بديل 1: xlsxwriter", xw)
FB += [{"tool": "العروض", "level": "بديل 2: Google Slides API", "ok": None, "info": "مااتجربش: محتاج مفتاح Google Cloud (مجاني) على مشروع منفصل لسيبهالي"},
       {"tool": "Excel", "level": "بديل 2: Google Sheets API", "ok": None, "info": "مااتجربش: نفس المفتاح"},
       {"tool": "الكتابة", "level": "أساسي: Claude API", "ok": None, "info": "مااتجربش: مدفوع، بعد أول دخل (صفر صرف)"},
       {"tool": "الكتابة", "level": "بديل 1: موديل أرخص لنفس البرومبت", "ok": None, "info": "مااتجربش: مدفوع، بعد أول دخل"},
       {"tool": "الكتابة", "level": "بديل 2: Claude من المشروع يدوي في الطابور", "ok": True, "info": "اتجرب: الـ 15 طلب كلهم اتكتبوا بالطريقة دي"}]
for f in FB: print("بديل", f["tool"], f["level"], f["ok"])
json.dump({"generated": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "threshold": 8, "orders": res, "fallbacks": FB}, open(os.path.join(OUT, "نتيجة_المراجع.json"), "w"), ensure_ascii=False, indent=1)
