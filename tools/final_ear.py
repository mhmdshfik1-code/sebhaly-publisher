"""الودن الأخيرة: بيفرّغ كلام الريل النهائي (بعد المونتاج) على السيرفر بـ faster-whisper ويقارنه بالسكريبت.
طلب محمد 2026-12-30. من غير مفتاح ومن غير رفع لأي خدمة. فحص النطق بودنين (voice/voice.py) زي ما هو، وده بعده.
  pip install faster-whisper
  python3 tools/final_ear.py <out.json> <ريل.mp4> [...]
السكريبت: narrator.lines من <ريل>.mp4.gen.json لو موجود، وإلا آخر تسجيل ناجح في voice/out.
بيوقّع: رقم مختلف · اسم مختلف · جملة ناقصة · كلام زيادة مش في السكريبت. الفرق الإملائي بيعدّي (التفريغ نفسه بيغلط)،
وأي شك بيتسمع تاني جملة جملة، ومايوقعش غير لو السمعتين متفقين. exit: 0 نضيف · 1 فيه مشكلة · 3 الأداة مش راكبة (كمّل بالفحص الحالي)."""
import difflib, glob, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MODEL = os.environ.get("EAR_MODEL", "mobiuslabsgmbh/faster-whisper-large-v3-turbo")
SR = 16000; LINE_MIN = .55; EXTRA = 5      # أقل تشابه للجملة، وأقل حروف لكلمة زيادة

def norm(s):
    s = re.sub(r"[\u064b-\u0652\u0640]", "", s); s = re.sub("[أإآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    s = s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩ذثظط", "0123456789دتضت")); return re.sub(r"[^\w\s]", " ", s).split()
U = {"اتنين": 2, "تلات": 3, "تلاته": 3, "اربع": 4, "اربعه": 4, "خمس": 5, "خمسه": 5, "ست": 6, "سته": 6, "سبع": 7, "سبعه": 7, "تمن": 8, "تمانيه": 8, "تماني": 8, "تسع": 9, "تسعه": 9, "عشر": 10, "عشره": 10,
     "حداشر": 11, "اتناشر": 12, "تلتاشر": 13, "تلاتاشر": 13, "اربعتاشر": 14, "خمستاشر": 15, "ستاشر": 16, "سبعتاشر": 17, "تمنتاشر": 18, "تسعتاشر": 19,
     "عشرين": 20, "تلاتين": 30, "اربعين": 40, "خمسين": 50, "ستين": 60, "سبعين": 70, "تمانين": 80, "تسعين": 90, "ميه": 100, "ميتين": 200,
     "تالت": 3, "رابع": 4, "خامس": 5, "سادس": 6, "سابع": 7, "تامن": 8, "تاسع": 9, "عاشر": 10, "تالته": 3, "رابعه": 4, "خامسه": 5, "سادسه": 6, "سابعه": 7, "تامنه": 8, "تاسعه": 9, "عاشره": 10}
K = {"الف", "الاف", "تلاف", "تالاف"}
def num(w):
    for x in (w, w[1:] if w[:1] in "وبل" else w, w[2:] if w[:2] == "ال" else w, w[3:] if w[:3] in ("وال", "بال") else w):
        if x.isdigit(): return int(x)
        if x in U: return U[x]
def numbers(words):
    """الأرقام بالترتيب، بالكلام أو بالأرقام. «واحد» بره لأنها غالباً «شخص»."""
    out, i = [], 0
    while i < len(words):
        v = num(words[i])
        if v is None: i += 1; continue
        j = i + 1
        if j < len(words) and words[j] in K: v *= 1000; j += 1
        while j < len(words) and words[j][:1] == "و" and num(words[j]) and v < 100 and num(words[j]) % 10 == 0 and v < 10: v += num(words[j]); j += 1
        if v != 1: out.append(v)
        i = j
    return out
NAMES = {"عمر", "نور", "كريم", "زياد", "سيد", "محمود", "سيبهالي"}      # الشخصيات الثابتة. اسم جديد في سكريبت = زوّده هنا
def bare(w): return next((x for x in (w, w[1:] if w[:1] in "وبلف" else w) if x in NAMES), None)
def names(ref, heard):
    """أسماء السكريبت اللي ماتسمعتش (كل مرة اتقالت). فرق حرف في الإملا بيعدّي."""
    left, out = list(heard), []
    for w in ref:
        if not bare(w): continue
        hit = max(left, key=lambda h: difflib.SequenceMatcher(None, w, h).ratio(), default="")
        if difflib.SequenceMatcher(None, w, hit).ratio() >= .66: left.remove(hit)
        else: out.append(bare(w))
    return out
flat = lambda ws: "".join(ws)
def compare(lines, heard):
    """(مشاكل، [تشابه كل جملة]) بين جمل السكريبت والكلام المسموع."""
    S, H = [norm(l) for l in lines], norm(" ".join(heard)); a, b = flat(sum(S, [])), flat(H); issues, sims, p = [], [], 0
    blocks = difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()
    for l, s in zip(lines, S):
        n = len(flat(s)); hit = sum(max(0, min(x.a + x.size, p + n) - max(x.a, p)) for x in blocks); p += n; sims.append(round(hit / n, 2))
        if hit / n < LINE_MIN: issues.append(("جملة ناقصة أو متغيرة", l))
    x, y = numbers(sum(S, [])), numbers(H)
    if x != y: issues.append(("رقم مختلف", f"السكريبت {x} والمسموع {y}"))
    miss = names(sum(S, []), H)
    if miss: issues.append(("اسم مختلف", "، ".join(miss)))
    q = 0
    for w in H:      # كلمة مالهاش أي أثر في السكريبت (زي «ساركاستيك» اللي بتتسرب من تعليمات الـ TTS)
        got = sum(max(0, min(m.b + m.size, q + len(w)) - max(m.b, q)) for m in blocks); q += len(w)
        near = max((difflib.SequenceMatcher(None, w, s).ratio() for s in sum(S, [])), default=0)
        if len(w) >= EXTRA and got / len(w) < .35 and near < .5 and num(w) is None: issues.append(("كلمة زيادة", w))
    return issues, sims

def script(v):
    g = v + ".gen.json"
    if os.path.exists(g): nar = json.load(open(g, encoding="utf-8")).get("narrator") or {}; return nar.get("lines") or ([nar["line"]] if nar.get("line") else []), nar.get("segments") or []
    n, best = re.match(r"\d+", os.path.basename(v))[0], {}
    for r in glob.glob(os.path.join(ROOT, "voice", "out", "*", "report.json")):
        rep = json.load(open(r, encoding="utf-8"))
        for l in rep["lines"]:
            if l["ok"] and rep["time_utc"] > best.get(l["id"], ("",))[0]: best[l["id"]] = (rep["time_utc"], l["script"])
    return [best[i][1] for i in (n, n + "1", n + "2", n + "3", n + "9") if i in best], []

def main(out, vids):
    try:
        import numpy as np
        from faster_whisper import WhisperModel
        M = WhisperModel(MODEL, device="cpu", compute_type="int8")
    except Exception as e: print("الأداة مش راكبة:", type(e).__name__, str(e)[:200]); return 3
    load = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    def hear(a): return [s.text.strip() for s in M.transcribe(a, language="ar", beam_size=5, condition_on_previous_text=False)[0]]
    R, bad = {}, 0
    for v in vids:
        n = re.match(r"\d+", os.path.basename(v))[0]; lines, seg = script(v); a = load(v)
        if not lines: R[n] = dict(ok=None, note="مافيش سكريبت راوي"); print(n, "؟ مافيش سكريبت"); continue
        h1 = hear(a); i1, sims = compare(lines, h1); issues, h2 = i1, None
        if i1:      # تأكيد: كل جملة لوحدها لو توقيتها معروف، وإلا نفس الريل بمخنوق ربع ثانية في الأول
            parts = [a[max(0, int((s - .12) * SR)):int((e + .2) * SR)] for s, e in seg] if len(seg) == len(lines) else [np.concatenate([np.zeros(SR // 4, np.float32), a])]
            h2 = [x for p in parts for x in hear(p)]; i2, s2 = compare(lines, h2); kinds = {k if k != "جملة ناقصة أو متغيرة" else (k, t) for k, t in i2}
            issues = [(k, t) for k, t in i1 if (k if k != "جملة ناقصة أو متغيرة" else (k, t)) in kinds]; sims = [max(x, y) for x, y in zip(sims, s2)]
        R[n] = dict(ok=not issues, issues=[f"{k}: {t}" for k, t in issues], line_match=sims, script=lines, heard=" ".join(h1), heard_again=" ".join(h2) if h2 else None); bad += bool(issues)
        print(n, "✓" if not issues else "✗", sims, "؛ ".join(R[n]["issues"]), "" if not i1 or issues else f"(شك أول سمعة وراح في التانية: {[k for k, _ in i1]})", flush=True)
    json.dump(R, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return 1 if bad else 0
if __name__ == "__main__": sys.exit(main(sys.argv[1], sys.argv[2:]))
