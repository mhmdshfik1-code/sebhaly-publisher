# محركات التسليم لخدمات المظلة (المرحلة 4، قرار محمد 2026-12-15).
# قاعدة البدائل (ARCHITECTURE.md §10): لكل أداة أساسي + بديل 1 + بديل 2.
#   PDF:    HTML + Playwright (pdf_playwright)  ← بديل 1: WeasyPrint (pdf_weasy)  ← بديل 2: reportlab (pdf_reportlab)
#   عروض:   python-pptx (pptx_deck)             ← بديل 1: HTML + Playwright (slides_pdf)  ← بديل 2: Google Slides API (محتاج مفتاح)
#   Excel:  openpyxl (في services)               ← بديل 1: xlsxwriter                      ← بديل 2: Google Sheets API (محتاج مفتاح)
import os, html, subprocess, shutil, tempfile, json
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
ORG = "#f26a1b"; INK = "#1c1f24"; MUT = "#6b7280"; SOFT = "#fff3eb"
E = html.escape

CSS = """
@font-face{font-family:Cairo;src:url('file://%(fd)s/Cairo-VF.ttf');font-weight:200 1000}
@font-face{font-family:Naskh;src:url('file://%(fd)s/NotoNaskhArabic-VF.ttf');font-weight:400 700}
@page{size:A4;margin:18mm 16mm 20mm 16mm;@bottom-center{content:counter(page);font:10pt Cairo;color:#999}}
*{box-sizing:border-box}
body{font-family:Cairo,Naskh,sans-serif;color:%(ink)s;font-size:11.5pt;line-height:1.75;margin:0}
h1{font-size:22pt;margin:0 0 6pt;color:%(ink)s;font-weight:800}
h2{font-size:15pt;margin:16pt 0 6pt;color:%(org)s;font-weight:800;border-bottom:2px solid %(soft)s;padding-bottom:3pt;break-after:avoid}
h3{font-size:12.5pt;margin:10pt 0 4pt;font-weight:700;break-after:avoid}
p{margin:0 0 7pt;text-align:justify}
ul,ol{margin:0 0 8pt;padding-inline-start:20pt} li{margin:2pt 0}
table{width:100%%;border-collapse:collapse;margin:6pt 0 10pt;font-size:10.5pt;break-inside:auto}
th{background:%(ink)s;color:#fff;font-weight:700;padding:5pt 6pt;text-align:right}
td{border-bottom:1px solid #e5e7eb;padding:5pt 6pt;vertical-align:top} tr{break-inside:avoid}
td.num,th.num{text-align:left;direction:ltr;unicode-bidi:plaintext;white-space:nowrap}
.note{background:%(soft)s;border-inline-start:4px solid %(org)s;padding:7pt 10pt;margin:8pt 0;font-size:10.5pt;break-inside:avoid}
.cover{height:245mm;display:flex;flex-direction:column;justify-content:center;break-after:page}
.cover .band{background:%(org)s;color:#fff;padding:28pt 24pt;border-radius:10pt}
.cover h1{color:#fff;font-size:30pt;line-height:1.3}
.cover .sub{font-size:14pt;opacity:.95;margin-top:6pt}
.cover .meta{margin-top:22pt;color:%(mut)s;font-size:11pt}
.kv{display:grid;grid-template-columns:auto 1fr;gap:3pt 12pt;margin:4pt 0 10pt}.kv b{color:%(mut)s;font-weight:600}
.card{border:1px solid #e5e7eb;border-radius:8pt;padding:9pt 12pt;margin:7pt 0;break-inside:avoid}
.card h3{margin-top:0}
.pb{break-after:page}
.ltr{direction:ltr;text-align:left;unicode-bidi:plaintext}
.foot{margin-top:14pt;color:%(mut)s;font-size:9pt;border-top:1px solid #eee;padding-top:5pt}
.menu-cat{break-inside:avoid;margin-bottom:10pt}
.menu-item{display:flex;justify-content:space-between;gap:8pt;border-bottom:1px dotted #ccc;padding:3pt 0}
.menu-item .d{color:%(mut)s;font-size:9.5pt;display:block}
.menu-item .pr{font-weight:800;color:%(org)s;white-space:nowrap}
.cols2{columns:2;column-gap:18pt}
"""

def _css(extra=""):
    return CSS % dict(fd=FONT_DIR, ink=INK, org=ORG, soft=SOFT, mut=MUT) + extra

def blocks_html(blocks):
    """blocks: [(نوع, محتوى)] → HTML. الأنواع: cover h1 h2 h3 p ul ol table note kv card break raw foot ltr"""
    o = []
    for b in blocks:
        k, v = b[0], (b[1] if len(b) > 1 else None)
        if k == "cover":
            o.append(f"<div class=cover><div class=band><h1>{E(v['title'])}</h1><div class=sub>{E(v.get('sub',''))}</div></div>"
                     f"<div class=meta>{'<br>'.join(E(x) for x in v.get('meta', []))}</div></div>")
        elif k in ("h1", "h2", "h3"): o.append(f"<{k}>{E(v)}</{k}>")
        elif k == "p": o.append(f"<p>{E(v)}</p>")
        elif k == "ltr": o.append(f"<p class=ltr>{E(v)}</p>")
        elif k in ("ul", "ol"): o.append(f"<{k}>" + "".join(f"<li>{E(x)}</li>" for x in v) + f"</{k}>")
        elif k == "table":
            nums = set(v.get("num", []))
            th = "".join(f"<th class={'num' if i in nums else ''}>{E(str(h))}</th>" for i, h in enumerate(v["head"]))
            rows = "".join("<tr>" + "".join(f"<td class={'num' if i in nums else ''}>{E(str(c))}</td>" for i, c in enumerate(r)) + "</tr>" for r in v["rows"])
            o.append(f"<table><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>")
        elif k == "note": o.append(f"<div class=note>{E(v)}</div>")
        elif k == "kv": o.append("<div class=kv>" + "".join(f"<b>{E(a)}</b><span>{E(str(c))}</span>" for a, c in v) + "</div>")
        elif k == "card":
            body = blocks_html(v["blocks"]); o.append(f"<div class=card><h3>{E(v['title'])}</h3>{body}</div>")
        elif k == "break": o.append("<div class=pb></div>")
        elif k == "foot": o.append(f"<div class=foot>{E(v)}</div>")
        elif k == "raw": o.append(v)
    return "\n".join(o)

def html_doc(blocks, title="سيبهالي", extra_css=""):
    return (f"<!DOCTYPE html><html lang=ar dir=rtl><head><meta charset=utf-8><title>{E(title)}</title>"
            f"<style>{_css(extra_css)}</style></head><body>{blocks_html(blocks)}</body></html>")

def pdf_playwright(html_s, out, landscape=False):
    """الأساسي."""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f: f.write(html_s)
    subprocess.run(["node", os.path.join(HERE, "pdf.js"), f.name, out] + (["landscape"] if landscape else []), check=True,
                   env=dict(os.environ, NODE_PATH=os.environ.get("NODE_PATH", "")))
    os.unlink(f.name); return out

def pdf_weasy(html_s, out):
    """بديل 1 (نفس الـ HTML)."""
    import weasyprint
    weasyprint.HTML(string=html_s, base_url=HERE).write_pdf(out); return out

def pdf_reportlab(blocks, out, title="سيبهالي"):
    """بديل 2: من غير متصفح خالص. شكل أبسط، بس بيطلع ملف سليم عربي (reshaper + bidi)."""
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, PageBreak
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_RIGHT
    import arabic_reshaper
    from bidi.algorithm import get_display
    pdfmetrics.registerFont(TTFont("Naskh", os.path.join(FONT_DIR, "NotoNaskhArabic-VF.ttf")))
    A = lambda s: get_display(arabic_reshaper.reshape(str(s)))
    st = {k: ParagraphStyle(k, fontName="Naskh", fontSize=z, leading=z * 1.6, alignment=TA_RIGHT) for k, z in (("p", 11), ("h1", 20), ("h2", 15), ("h3", 12))}
    story = []
    for b in blocks:
        k, v = b[0], (b[1] if len(b) > 1 else None)
        if k == "cover": story += [Paragraph(A(v["title"]), st["h1"]), Paragraph(A(v.get("sub", "")), st["h2"]), PageBreak()]
        elif k in st: story.append(Paragraph(A(v), st[k]))
        elif k in ("ul", "ol"): story += [Paragraph(A(("• " if k == "ul" else f"{i+1}. ") + x), st["p"]) for i, x in enumerate(v)]
        elif k == "note": story.append(Paragraph(A(v), st["p"]))
        elif k == "table":
            data = [[Paragraph(A(c), st["p"]) for c in reversed(r)] for r in [v["head"]] + v["rows"]]
            story.append(Table(data, repeatRows=1))
        elif k == "kv": story += [Paragraph(A(f"{a}: {c}"), st["p"]) for a, c in v]
        elif k == "card": story += [Paragraph(A(v["title"]), st["h3"])]
        elif k == "break": story.append(PageBreak())
        story.append(Spacer(1, 4))
    SimpleDocTemplate(out, pagesize=A4, title=title).build(story); return out

# ---------- العروض ----------
def _rtl(par):
    pPr = par._p.get_or_add_pPr(); pPr.set("rtl", "1"); pPr.set("algn", "r")

def pptx_deck(slides, out, title_font="Arial", accent=(0xF2, 0x6A, 0x1B)):
    """الأساسي للعروض. slides = [{title, bullets?, sub?, table?, chart?, note?}] → .pptx 16:9 RTL.
    chart = {"type": "bar"|"line"|"pie", "cats": [...], "series": {"اسم": [...]}}"""
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    ACC = RGBColor(*accent); INKC = RGBColor(0x1C, 0x1F, 0x24); MUTC = RGBColor(0x6B, 0x72, 0x80)
    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    def tb(sl, x, y, w, h, lines, size, color=INKC, bold=False, bullet=False):
        box = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = box.text_frame; tf.word_wrap = True
        for i, s in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); _rtl(p)
            r = p.add_run(); r.text = ("• " if bullet else "") + s; f = r.font; f.size = Pt(size); f.bold = bold; f.color.rgb = color; f.name = title_font
            rPr = r._r.get_or_add_rPr(); rPr.set("lang", "ar-EG")
            cs = rPr.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}cs", {"typeface": title_font}); rPr.append(cs)
            p.space_after = Pt(size * .55)
        return box
    for i, s in enumerate(slides):
        sl = prs.slides.add_slide(blank)
        if i == 0 or s.get("cover"):
            bg = sl.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height); bg.fill.solid(); bg.fill.fore_color.rgb = ACC; bg.line.fill.background()
            tb(sl, .8, 2.3, 11.7, 1.6, [s["title"]], 40, RGBColor(255, 255, 255), True)
            if s.get("sub"): tb(sl, .8, 3.9, 11.7, 1.4, s["sub"] if isinstance(s["sub"], list) else [s["sub"]], 20, RGBColor(255, 255, 255))
            continue
        bar = sl.shapes.add_shape(1, Inches(12.93), 0, Inches(.4), prs.slide_height); bar.fill.solid(); bar.fill.fore_color.rgb = ACC; bar.line.fill.background()
        tb(sl, .6, .35, 12.1, 1.0, [s["title"]], 36, INKC, True)
        top = 1.45; right_w = 12.1
        if s.get("chart") or s.get("table"): right_w = 5.6
        if s.get("bullets"): tb(sl, 13.333 - .6 - right_w - .4, top, right_w, 5.4, s["bullets"], 28 if right_w > 6 else 22, INKC, False, True)
        if s.get("chart"):
            c = s["chart"]; cd = CategoryChartData(); cd.categories = c["cats"]
            for n, vals in c["series"].items(): cd.add_series(n, vals)
            typ = {"bar": XL_CHART_TYPE.COLUMN_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS, "pie": XL_CHART_TYPE.PIE}[c["type"]]
            gf = sl.shapes.add_chart(typ, Inches(.5), Inches(top), Inches(6.4), Inches(5.3), cd); ch = gf.chart
            ch.has_legend = len(c["series"]) > 1 or c["type"] == "pie"
            if ch.has_legend: ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
            ch.font.size = Pt(12); ch.font.name = title_font
            if c["type"] != "pie":
                for j, ser in enumerate(ch.series):
                    ser.format.fill.solid() if c["type"] == "bar" else None
                    col = ACC if j == 0 else INKC
                    if c["type"] == "bar": ser.format.fill.fore_color.rgb = col
                    else: ser.format.line.color.rgb = col
        if s.get("table"):
            t = s["table"]; R, C = len(t["rows"]) + 1, len(t["head"])
            gt = sl.shapes.add_table(R, C, Inches(.5), Inches(top), Inches(6.6), Inches(.45 * R)).table
            for ci, h in enumerate(reversed(t["head"])):
                cell = gt.cell(0, ci); cell.text = str(h); p = cell.text_frame.paragraphs[0]; _rtl(p)
                p.runs[0].font.size = Pt(13); p.runs[0].font.bold = True; p.runs[0].font.name = title_font
            for ri, row in enumerate(t["rows"]):
                for ci, v in enumerate(reversed(row)):
                    cell = gt.cell(ri + 1, ci); cell.text = str(v); p = cell.text_frame.paragraphs[0]; _rtl(p)
                    p.runs[0].font.size = Pt(12); p.runs[0].font.name = title_font
        if s.get("note"): tb(sl, .6, 6.75, 12.1, .5, [s["note"]], 12, MUTC)
        if s.get("notes"): sl.notes_slide.notes_text_frame.text = s["notes"]
    prs.save(out); return out

def slides_pdf(slides, out):
    """بديل 1 للعروض: نفس المحتوى شرايح HTML ← PDF بالعرض."""
    css = "@page{size:A4 landscape;margin:0}.s{height:209mm;padding:18mm 22mm;break-after:page;position:relative;border-inline-start:14px solid %s}.s h1{font-size:28pt}.s li{font-size:17pt;margin:6pt 0}.c{background:%s;color:#fff;display:flex;flex-direction:column;justify-content:center}.c h1{color:#fff;font-size:38pt}" % (ORG, ORG)
    parts = []
    for i, s in enumerate(slides):
        if i == 0: parts.append(f"<div class='s c'><h1>{E(s['title'])}</h1><p>{E(s.get('sub','') if isinstance(s.get('sub',''),str) else ' · '.join(s['sub']))}</p></div>")
        else:
            b = "".join(f"<li>{E(x)}</li>" for x in s.get("bullets", []))
            if s.get("table"): b += blocks_html([("table", s["table"])])
            parts.append(f"<div class=s><h1>{E(s['title'])}</h1><ul>{b}</ul></div>")
    doc = f"<!DOCTYPE html><html lang=ar dir=rtl><head><meta charset=utf-8><style>{_css(css)}</style></head><body>{''.join(parts)}</body></html>"
    return pdf_playwright(doc, out, landscape=True)

# ---------- معاينات للمراجعة ----------
def to_pdf_soffice(path, outdir):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", outdir, path], check=True, capture_output=True, timeout=180)
    return os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + ".pdf")

def preview(pdf, out_png_prefix, pages=(1, 3)):
    subprocess.run(["pdftoppm", "-png", "-r", "45", "-f", str(pages[0]), "-l", str(pages[1]), pdf, out_png_prefix], check=True)

def pdf_pages(pdf):
    o = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    for ln in o.splitlines():
        if ln.startswith("Pages:"): return int(ln.split()[1])
    return 0

def pdf_text(pdf):
    return subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
