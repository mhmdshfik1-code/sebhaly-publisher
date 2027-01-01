"""العين الأخيرة: بيقرا النص العربي من صور الريل النهائي (tesseract، على السيرفر) ويقارنه بالمكتوب المفروض. طلب محمد 2026-12-30.
  apt-get install -y tesseract-ocr tesseract-ocr-ara
  python3 tools/final_eye.py <out.json> <ريل.mp4> [...]
حروف مفصولة أو نص معكوس أو متغطي = مابيتقريش فبيقع. وبيقيس كمان إن أول كلمة هي اللي على اليمين، وإن النص جوه الكادر.
النص المفروض: reading من gen.json، وإلا جمل السكريبت + هوك v3/specs. حدوده: لو نص اتقرا في صورة واتغطى بعدها مابيمسكهوش (حصل في 611)، فشيت الفريمات لازم يتشاف بالعين كمان. exit: 0 نضيف · 1 فيه مشكلة · 3 الأداة مش راكبة."""
import csv, difflib, io, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from final_ear import norm, script
STEP, MIN, EDGE, W, H = .4, .58, 30, 1080, 1920
os.environ["OMP_THREAD_LIMIT"] = "1"

def side_texts(j):
    """باقي الكلام على الشاشة (كروت وفقاعات) غير الكابشن: 4 حروف عربي فأكتر، ومن غير الإفصاح وكارت «صوت:» (صغيرين، وليهم فحصهم)."""
    seen = {t for t, _ in j["reading"]}
    return [t for t in j.get("texts", []) if t not in seen and "الاصطناعي" not in t and not t.startswith("صوت:") and "سيبهالي" not in t and len(re.sub(r"[^ء-ي]", "", t)) >= 4]

def expected(v):
    g = v + ".gen.json"; n = re.match(r"\d+", os.path.basename(v))[0]; s = os.path.join(ROOT, "v3", "specs", f"{n}.json")
    if os.path.exists(g) and json.load(open(g, encoding="utf-8")).get("reading"): j = json.load(open(g, encoding="utf-8")); return [t for t, _ in j["reading"]] + side_texts(j)
    hook = [json.load(open(s, encoding="utf-8"))["hook"]] if os.path.exists(s) else []
    return hook + [p for l in script(v)[0][1:-1] for p in re.split("[،؟.] ?", l) if len(norm(p)) > 1]

def ocr(im, psm="11"):
    """[(كلمة، x1، x2، سطر)] بترتيب القراية."""
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        im.save(f.name); tsv = subprocess.run(["tesseract", f.name, "-", "-l", "ara", "--psm", psm, "tsv"], capture_output=True, text=True).stdout
    out = []
    for r in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        w = "".join(norm(r["text"] or ""))
        if w and float(r["conf"]) > 0: x = int(r["left"]); out.append((w, x, x + int(r["width"]), (r["block_num"], r["par_num"], r["line_num"])))
    return out

def lit_mask(frame): a = frame.astype(np.int16); return (a.min(2) > 200) | ((a[..., 0] > 210) & (a[..., 1] > 170) & (a[..., 2] < 120))      # الأبيض والأصفر (كلام الشاشة)
def look(frame):
    lit = lit_mask(frame); return ocr(Image.fromarray(np.where(lit, 0, 255).astype("uint8"))), ocr(Image.fromarray(frame))      # والصورة زي ما هي (كلام غامق على كارت)

sim = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
def look_harder(frame):
    """للنص اللي ماتقراش أول مرة: كلام غامق على كارت فاتح، وتقسيم سطور تاني، وتكبير."""
    ink = Image.fromarray(np.where(frame.max(2) < 90, 0, 255).astype("uint8")); lit = Image.fromarray(np.where(lit_mask(frame), 0, 255).astype("uint8"))
    big = lambda im: im.crop((0, 290, W, 1430)).resize((W * 3 // 2, 1710), Image.LANCZOS); half = lambda ws: [(w, a * 2 // 3, b * 2 // 3, l) for w, a, b, l in ws]
    return ocr(ink), ocr(lit, "6"), half(ocr(big(lit))), half(ocr(big(ink))), half(ocr(big(Image.fromarray(frame))))

LINES = (1212, 1262, 1305, 1323)      # أماكن سطور الكابشن في v4 (مشاهد: 1212 و1262 و1305، والشات: الكارت الأصفر 1323)
def look_line(frame):
    """آخر محاولة: كل سطر كابشن لوحده كسطر واحد (psm 7). tesseract ساعات بيعدّي الكارت الأصفر كله وهو واضح (805)."""
    out = []
    for y in LINES:
        a = frame[y - 52:y + 52]; x = np.where(((a[..., 0] > 210) & (a[..., 1] > 170) & (a[..., 2] < 120)).sum(0) > 60)[0]      # كارت أصفر: نقرا اللي جواه بس
        if len(x) > 80: a = a[:, x[0] + 8:x[-1] - 8]; m = a.max(2) < 90; off = int(x[0]) + 8
        else: m = lit_mask(a); off = 0
        if m.sum() < 400: continue
        im = Image.fromarray(np.pad(np.where(m, 0, 255).astype("uint8"), 20, constant_values=255)); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        out.append([(w, c // 2 - 20 + off, d // 2 - 20 + off, l) for w, c, d, l in ocr(im, "7")])
    return out

def rtl(hit):
    """أول كلمة هي اللي على اليمين في كل سطر (المكرر بيتساب)."""
    for ln in {w[3] for w in hit}:
        row = [w for w in hit if w[3] == ln]
        if len(set(row)) == len(row) > 1 and sum(a[2] < b[2] for a, b in zip(row, row[1:])) > (len(row) - 1) / 2: return False
    return True
def best(text, looks):
    """أحسن صورة اتقرا فيها النص: نسبة حروف الكلمات اللي ليها كلمة شبهها (أو جوه كلمة ملزوقة) في نفس الصورة."""
    words, top = norm(text), (0, [])
    for f in looks:
        for ws in f:
            hit = []
            for a in words:
                c = max(ws, key=lambda w: sim(a, w[0]), default=None)
                hit.append(c if c and sim(a, c[0]) >= .6 else next((w for w in ws if len(a) > 2 and a in w[0]), None))
            s = sum(len(a) for a, h in zip(words, hit) if h) / max(1, sum(map(len, words))) + (.001 if rtl([h for h in hit if h]) else 0)      # عند التعادل: القراية اللي اتجاهها سليم
            if s > top[0]: top = (s, hit)
    return top

def check(v):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"fps=1/{STEP}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); issues, res = [], {}
    with ThreadPoolExecutor(os.cpu_count()) as ex: looks = list(ex.map(look, F))
    E = expected(v); hard = [t for t in E if best(t, looks)[0] < MIN]
    if hard:
        with ThreadPoolExecutor(os.cpu_count()) as ex: looks = [a + b for a, b in zip(looks, ex.map(look_harder, F))]
    if any(best(t, looks)[0] < MIN for t in hard):
        with ThreadPoolExecutor(os.cpu_count()) as ex: looks = [list(a) + b for a, b in zip(looks, ex.map(look_line, F))]
    out = [round(i * STEP, 1) for i, f in enumerate(F) for m in [lit_mask(f)[290:1430]] if m[:, :EDGE].sum() + m[:, W - EDGE:].sum() > 40]
    out = [t for t in out if round(t + STEP, 1) in out]      # صورتين ورا بعض، علشان نقلة المشهد ماتتحسبش
    if out: issues.append(f"نص واصل لحرف الكادر عند {out[:4]} ث")
    for t in E:
        s, ws = best(t, looks); res[t] = round(s, 2)
        if s < MIN: issues.append(f"نص مابيتقريش (مفصول أو معكوس أو متغطي): {t} ({s:.0%})"); continue
        if s > .9 and not rtl([h for h in ws if h]): issues.append(f"الاتجاه مش من اليمين: {t}")
    if not res: issues.append("مافيش نص متوقع نقارن بيه")
    return issues, res

def main(out, vids):
    if not shutil.which("tesseract") or "ara" not in subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout: print("الأداة مش راكبة: tesseract-ocr-ara"); return 3
    R, bad = {}, 0
    for v in vids:
        n = re.match(r"\d+", os.path.basename(v))[0]; i, r = check(v); R[n] = dict(ok=not i, issues=i, texts=r); bad += bool(i); print(n, "✗" if i else "✓", list(r.values()), "؛ ".join(i), flush=True)
    json.dump(R, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return 1 if bad else 0
if __name__ == "__main__": sys.exit(main(sys.argv[1], sys.argv[2:]))
