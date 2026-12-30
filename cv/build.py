"""تجربة الـ 20 CV: من written.py ← JSON (شكل ملف 14) + PDF + DOCX + فحص بالكود.
python cv/build.py <فولدر المخرجات>"""
import sys, os, re, json, subprocess, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "trial"), os.path.join(HERE, "..", "umbrella")]
import written as T, intake_trial as QT, intake
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
# Almarai مش Naskh ولا Cairo: القياس 2026-12-30 بيقول إن النص العربي بيطلع من الـ PDF مقطّع بـ Naskh (27٪ من الكلمات سليمة) وده بيبوّظ الـ ATS
FACES = "".join(f"@font-face{{font-family:{n};src:url('file://{HERE}/fonts/almarai-{s}-{w}-normal.woff2');font-weight:{w}}}" for s, n in (("arabic", "AlmA"), ("latin", "AlmL")) for w in (400, 700))
MIL = {"أدى الخدمة": ("Completed", "أدى الخدمة"), "مؤجل": ("Postponed", "مؤجل"), "معافى": ("Exempted", "معافى"), "إعفاء نهائي": ("Exempted (final)", "إعفاء نهائي")}
STD = {"Summary", "Executive Summary", "Key Achievements", "Experience", "Education", "Skills", "Languages", "Certifications", "Projects", "Activities", "Internships"}
ORDER = {"طلبة": ["Education", ("Projects", "Internships", "Experience"), "Activities", "Skills"], "خريجين": ["Summary", "Education", ("Experience", "Internships", "Projects"), "Skills"],
         "موظفين": ["Summary", "Experience", "Education", "Skills"], "مديرين": ["Executive Summary", "Key Achievements", "Experience", "Education"]}
MAXP = {"طلبة": 1, "خريجين": 1, "موظفين": 2, "مديرين": 2}

def orders():
    out = {}
    for o in json.load(open(os.path.join(HERE, "trial", "orders.json"), encoding="utf-8")):
        o.pop("_test_focus", None)          # الكاتب والمراجع مايشوفوهاش
        if o["order_id"] == "TEST-06": o["notes"] = "عايزة الـ CV فيه ألوان وصورتي"   # الفهرس بيقول دي الحالة، والطلب ناقص في الملف الأصلي
        out[o["order_id"]] = o
    return out

def contact(o, k):
    p = [] if not o["city"] else [{"القاهرة": ("Cairo", "القاهرة")}[o["city"]][k]]
    p += [o["phone"], o["email"]] + ([o["linkedin"]] if o["linkedin"] else [])
    if o["market"] == "مصر" and o["military_status"] in MIL: p.append(("Military Status: ", "الموقف من التجنيد: ")[k] + MIL[o["military_status"]][k])
    return " | ".join(p)

def side(w, o, k):
    secs = []
    for t, items in w["secs"]:
        ent = []
        for kind, en, ar in items:
            s = (en, ar)[k]
            if kind == "h": ent.append({"head": s, "bullets": []})
            else:
                if not ent: ent.append({"head": "", "bullets": []})
                ent[-1]["bullets"].append(s)
        secs.append({"title": t[k], "entries": ent})
    return {"name": w["name"][k], "target_role": w["job"][k], "contact": contact(o, k), "sections": secs}

def to_json(w, o):
    if w["status"] != "ok": return {"status": w["status"], "message_to_client": w["note"], "questions": w["questions"], "missing_keywords": w["missing"]}
    return {"status": "ok", "questions": [], "cv_en": side(w, o, 0), "cv_ar": side(w, o, 1), "keywords_used": w["used"], "missing_keywords": w["missing"], "tips_for_client": w["tips"]}

PARA = {"Summary", "Executive Summary", "الملخص", "الملخص التنفيذي"}
def page(c, ar):
    e = html.escape; b = [f"<h1>{e(c['name'])}</h1><p class=r>{('الوظيفة المستهدفة: ' if ar else 'Target role: ')}{e(c['target_role'])}</p><p class=c>{' | '.join('<bdi>'+e(x)+'</bdi>' for x in c['contact'].split(' | '))}</p>"]
    for s in c["sections"]:
        b.append(f"<h2>{e(s['title'])}</h2>")
        for x in s["entries"]:
            if x["head"]: b.append(f"<h3>{e(x['head'])}</h3>")
            if s["title"] in PARA: b += [f"<p>{e(i)}</p>" for i in x["bullets"]]
            elif x["bullets"]: b.append("<ul>" + "".join(f"<li>{e(i)}</li>" for i in x["bullets"]) + "</ul>")
    return f"""<!DOCTYPE html><html lang={'ar' if ar else 'en'} dir={'rtl' if ar else 'ltr'}><head><meta charset=utf-8><title>{e(c['name'])}</title><style>
{FACES}
@page{{size:A4;margin:18mm}} body{{font:{'11pt/1.7 AlmA,AlmL' if ar else '11pt/1.5 Liberation Sans,Arial'},sans-serif;color:#111;margin:0}}
h1{{font-size:21pt;margin:0;line-height:1.4}} p{{margin:0 0 4pt}} .r{{font-weight:700}} .c{{color:#333}}
h2{{font-size:13pt;margin:14pt 0 5pt;border-bottom:1px solid #444;break-after:avoid}} h3{{font-size:1em;margin:6pt 0 1pt;break-after:avoid}} ul{{margin:0 0 5pt;padding-inline-start:16pt}}</style></head><body>{''.join(b)}</body></html>"""

def docx(c, ar, out):
    d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(1.8)
    font = "Arial"
    for n in ("Normal", "Heading 1", "Heading 2", "List Bullet"):
        st = d.styles[n]; st.font.name = font; rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(rf.attrib): del rf.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), font)
    def P(t, style="Normal", size=11, bold=False):
        p = d.add_paragraph(style=style); r = p.add_run(t); r.font.size = Pt(size); r.bold = bold; r.font.color.rgb = __import__("docx").shared.RGBColor(17, 17, 17)
        p.paragraph_format.space_after = Pt(3); p.paragraph_format.space_before = Pt(10 if style == "Heading 2" else 0)
        rp = r._r.get_or_add_rPr(); cs = OxmlElement("w:szCs"); cs.set(qn("w:val"), str(size * 2)); rp.append(cs)
        if ar:
            p._p.get_or_add_pPr().insert_element_before(OxmlElement("w:bidi"), "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind", "w:jc", "w:rPr")
            if bold: x = OxmlElement("w:bCs"); rp.insert_element_before(x, "w:i", "w:color", "w:sz", "w:szCs")
            rp.append(OxmlElement("w:rtl"))
    P(c["name"], "Heading 1", 20, True); P(("الوظيفة المستهدفة: " if ar else "Target role: ") + c["target_role"], bold=True); P(c["contact"], size=10)
    for sec in c["sections"]:
        P(sec["title"], "Heading 2", 13, True)
        for x in sec["entries"]:
            if x["head"]: P(x["head"], bold=True)
            for i in x["bullets"]: P(i, "Normal" if sec["title"] in PARA else "List Bullet")
    d.core_properties.author = ""; d.core_properties.title = c["name"]; d.save(out)

def flat(c): return "\n".join([c["name"], c["target_role"], c["contact"]] + [y for s in c["sections"] for x in s["entries"] for y in [s["title"], x["head"], *x["bullets"]] if y])
NUM = lambda t: sorted(re.findall(r"\d+", t.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))))
LAT = lambda t: set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9]+", t))

def check(j, o, src, files):
    bad = []
    if j["status"] != "ok": return [] if 1 <= len(j["questions"]) <= 3 else ["عدد الأسئلة لازم 1–3"]
    en, ar = flat(j["cv_en"]), flat(j["cv_ar"]); S = json.dumps(src, ensure_ascii=False)
    x = set(NUM(en) + NUM(ar)) - set(NUM(S)); x and bad.append(f"أرقام مالهاش أصل: {sorted(x)}")
    lost = [n for e in o["experience"] for n in NUM(e["tasks"]) if n not in NUM(en)]; lost and bad.append(f"رقم حقيقي ضاع: {lost}")
    sorted(set(NUM(en))) != sorted(set(NUM(ar))) and bad.append("أرقام العربي غير الإنجليزي")
    y = LAT(ar) - LAT(S) - {"adobe"} - ({"canva"} if "كانفا" in S else set()); y and bad.append(f"مصطلح لاتيني مالوش أصل: {sorted(y)}")
    k = [m for m in j["missing_keywords"] if m.lower() in en.lower()]; k and bad.append(f"كلمة ناقصة ظهرت في الـ CV: {k}")
    bl = lambda c: " ".join(b for s in c["sections"] if s["title"] not in PARA for x in s["entries"] for b in x["bullets"])
    n = len(re.findall(r"\bب?ساعد", " ".join(d for i in (src.get("intake") or {}).get("items", []) for d in i["did"])))
    if min(len(re.findall(r"\b(?:assist|help)", bl(j["cv_en"]).lower())), len(re.findall(r"مساعد", bl(j["cv_ar"])))) < n: bad.append("العميل قال «ساعدت» والـ CV كبّر الدور")
    t = [s["title"] for s in j["cv_en"]["sections"]]; set(t) - STD and bad.append("عنوان مش قياسي")
    pos = [min([t.index(g) for g in ((q,) if isinstance(q, str) else q) if g in t], default=None) for q in ORDER[o["segment"]]]; pos = [p for p in pos if p is not None]
    pos != sorted(pos) and bad.append(f"ترتيب الأقسام: {t}")
    for f in files:
        if f.endswith(".pdf"):
            n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", f], capture_output=True, text=True).stdout)[1]); n > MAXP[o["segment"]] and bad.append(f"{n} صفحات")
            txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
            if f.endswith("_ar.pdf"):
                import pypdf, unicodedata
                cl = lambda t: set(re.findall(r"[ء-ي]+", re.sub("[ً-ْ]", "", unicodedata.normalize("NFKC", t))))
                W = [w for w in re.findall(r"[ء-ي]{3,}", re.sub("[ً-ْ]", "", ar))]
                for nm, tt, lim in (("pypdf", "\n".join(p.extract_text() for p in pypdf.PdfReader(f).pages), .97), ("poppler", txt, .95)):
                    w_ = [w for w in W if nm == "pypdf" or not re.search("ل[اأإآ]", w)]   # poppler بيقلب حرفي «لا» في كل الخطوط، مش عيب الملف
                    r = sum(w in cl(tt) for w in w_) / len(w_); r < lim and bad.append(f"نص الـ PDF العربي مقطّع ({nm} {r:.0%})")
            o["email"] not in txt and bad.append("الإيميل مش مقري من الـ PDF")
        else:
            d = Document(f); (d.tables or d.inline_shapes) and bad.append("جدول/صورة في DOCX")
    return bad

def items():
    O = orders()
    for i, o in O.items(): yield i, o, o, T.W[i]
    for i, w in T.W2.items(): yield i + "-R2", O[i], dict(O[i], client_answers=T.ANS[i], questions_we_asked=T.W[i]["questions"]), w
    for i, w in QT.C.items(): yield i + "-Q", O[i], dict(O[i], intake=QT.A[i]), w

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out + "/json", exist_ok=True); allj = {}; rep = {}; jobs = []
    for i, o, src, w in items():
        j = to_json(w, o); allj[i] = j; json.dump(j, open(f"{out}/json/{i}.json", "w"), ensure_ascii=False, indent=1)
        if j["status"] == "ok":
            for ar, k in ((0, "en"), (1, "ar")):
                b = f"{out}/{i}_{k}"; docx(j["cv_" + k], ar, b + ".docx"); jobs.append([page(j["cv_" + k], ar), b + ".pdf"])
    json.dump(jobs, open("/tmp/jobs.json", "w"))
    subprocess.run(["node", "-e", """const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const [h,o] of JSON.parse(fs.readFileSync('/tmp/jobs.json'))){fs.writeFileSync('/tmp/p.html',h);await p.goto('file:///tmp/p.html');await p.evaluate(()=>document.fonts.ready);await p.pdf({path:o,preferCSSPageSize:true})}await b.close()})()"""], check=True)
    for i, o, src, w in items():
        fs = [f"{out}/{i}_{k}.{x}" for k in ("en", "ar") for x in ("pdf", "docx")] if allj[i]["status"] == "ok" else []
        rep[i] = check(allj[i], o, src, fs); print(i, allj[i]["status"], "✓" if not rep[i] else rep[i])
    json.dump(rep, open(f"{out}/code_check.json", "w"), ensure_ascii=False, indent=1)
