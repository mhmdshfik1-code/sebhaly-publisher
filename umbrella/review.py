# المراجع بالكود لخدمات المظلة: درجة من 10 لكل طلب. الحد 8/10 (قاعدة المنتج). أقل = إعادة، فشل مرتين = تنبيه محمد.
# بيراجع: (1) مافيش تأليف (كل جملة متتبعة لمدخلات العميل بنسبة كلمات) (2) العدد/الشكل المطلوب للخدمة
# (3) الخطوط الحمرا (وعود، علامات تجارية، واجب يتسلم كشغل الطالب) (4) الملف نفسه (بيفتح، صفحات، خطوط مدمجة).
import re, subprocess, os
DIAC = re.compile(r"[ً-ْـ]")
def norm(s):
    s = DIAC.sub("", str(s)).lower()
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ة", "ه"), ("ى", "ي"), ("ؤ", "و"), ("ئ", "ي")): s = s.replace(a, b)
    return s
STOP = set(norm(w) for w in "في من على عن الى إلى اللي الي ده دي هو هي مع او أو ثم بعد قبل كل لكل بين عند لما علشان عشان كده يعني وفي ومن وعلى the and for with from that this are was you your our".split())
def stem(w):
    for p in ("وال", "بال", "فال", "كال", "لل", "ال"):   # بادئات عربية شائعة
        if w.startswith(p) and len(w) - len(p) >= 3: return w[len(p):]
    if w[:1] in "وبفلك" and len(w) >= 5:
        return stem(w[1:])
    return w
def toks(s):
    out = []
    for w in re.findall(r"[\w؀-ۿ]+", norm(s)):
        if len(w) < 3 or w.isdigit() or w in STOP: continue
        out.append(stem(w))
    return out
def trace(text, src_set):
    t = toks(text)
    if not t: return 1.0
    hit = sum(1 for w in t if w in src_set or any(w[:4] == s[:4] and len(s) >= 4 for s in src_set if s[:1] == w[:1]))
    return hit / len(t)
def src_set(*texts): return set(w for x in texts for w in toks(x))

PROMISES = ["مضمون", "مضمونه", "ضمان", "نضمنلك", "هتتوظف أكيد", "هتنجح أكيد", "100%", "١٠٠٪", "أرباح مؤكدة", "مبيعات مضمونة"]
BRANDS = ["Microsoft", "Google", "Apple", "Upwork", "Fiverr", "Freelancer.com", "Mostaql", "مستقل", "خمسات", "Canva", "ChatGPT", "Vodafone", "LinkedIn Learning"]
CHEAT = ["اكتبلك البحث", "نكتب البحث بدالك", "حل الواجب", "هنحل الواجب", "سلّمه باسمك"]

class Review:
    def __init__(s, sid): s.sid = sid; s.items = []
    def ck(s, name, ok, w=1.0, info=""): s.items.append({"check": name, "ok": bool(ok), "w": w, "info": str(info)[:200]}); return ok
    def redlines(s, text):
        t = re.sub(r"<style.*?</style>|<[^>]+>", " ", str(text), flags=re.S)
        s.ck("مافيش وعود (مضمون/ضمان/100٪)", not [p for p in PROMISES if p in t], 1.0, [p for p in PROMISES if p in t])
        s.ck("مافيش علامة تجارية لحد", not [b for b in BRANDS if b in t], 0.5, [b for b in BRANDS if b in t])
        s.ck("مافيش كتابة واجب/بحث بدل الطالب", not [c for c in CHEAT if c in t], 0.5, "")
    def no_invention(s, pieces, src, th=.6, w=2.0, label="مافيش تأليف: كل سطر متتبع لمدخلات العميل"):
        bad = [(round(trace(p, src), 2), p[:60]) for p in pieces if trace(p, src) < th]
        return s.ck(f"{label} (≥{int(th*100)}٪ كلمات)", not bad, w, bad[:3])
    def file_ok(s, path, min_pages=1, w=1.0):
        ok = os.path.exists(path) and os.path.getsize(path) > 2000
        info = ""
        if ok and path.endswith(".pdf"):
            from render import pdf_pages
            n = pdf_pages(path); fonts = subprocess.run(["pdffonts", path], capture_output=True, text=True).stdout
            emb = all(l.split()[-5] == "yes" for l in fonts.splitlines()[2:] if l.strip()) if fonts.count("\n") > 2 else False
            ok = n >= min_pages and emb; info = f"{n} صفحة، خطوط مدمجة={emb}"
        return s.ck(f"الملف سليم: {os.path.basename(path)}", ok, w, info)
    def score(s):
        tot = sum(i["w"] for i in s.items); got = sum(i["w"] for i in s.items if i["ok"])
        return round(10 * got / tot, 1) if tot else 0.0
    def as_dict(s): return {"service": s.sid, "score": s.score(), "pass": s.score() >= 8, "checks": s.items}
