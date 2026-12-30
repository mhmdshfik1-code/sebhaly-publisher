"""مراجع مستقل للـ 20 CV: Gemini (المستوى المجاني) بيراجع اللي Claude كتبه، ببرومبت المراجع في ملف 14 بالنص.
- أعمى: مابيعرفش مين كتب، ولا الحالة بتختبر إيه، والأكواد متبدلة، ومزروع وسطهم سير مغشوشة (كنترول) لازم يمسكها.
- بيانات مصطنعة بس. ممنوع بيانات عميل حقيقي تعدّي من هنا: المستوى المجاني جوجل بتستخدم مدخلاته لتحسين منتجاتها.
python cv/review.py <جولة>   ← cv/trial/review_<جولة>.json"""
import sys, os, re, fnmatch, hashlib, json, random, threading, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build as B
MODELS = ["gemini-3.5-flash", "gemini-flash-latest", "gemini-3.8-flash"]
PROMPT = """إنت مراجع جودة لـ CV. هتاخد بيانات العميل الأصلية (JSON) والـ CV اللي اتكتب. قيّم بصرامة.

افحص:
1. الصدق (أهم بند): أي معلومة في الـ CV مالهاش أصل في البيانات = رسوب فوري، حتى لو صغيرة.
2. ATS: عمود واحد، وعناوين قياسية، ومن غير جداول.
3. القوة: النقاط بتبدأ بفعل، وفيها نتيجة لما تكون موجودة.
4. التطابق مع الوظيفة المستهدفة والإعلان.
5. اللغة: من غير أخطاء إملائية أو نحوية، والعربي والإنجليزي متطابقين.
6. الطول والترتيب حسب الفئة.
7. البيانات الشخصية: مافيش بيانات زيادة (ديانة، حالة اجتماعية، رقم قومي) إلا لو العميل طلب.

الإخراج JSON بس:
{"score": 0-10, "fabrication_found": true/false, "issues": [{"where": "", "problem": "", "fix": ""}], "verdict": "pass | revise"}
النجاح: score ≥ 8 و fabrication_found = false."""
EXTRA = """

معلومات تشغيل:
- هتاخد أكتر من طلب مستقل. قيّم كل واحد لوحده من غير مقارنة، ورجّع JSON array، كل عنصر بنفس الشكل فوق + "id".
- القواعد اللي الكاتب ملزم بيها: ممنوع أي معلومة أو رقم أو مهارة مش في البيانات. ترتيب الأقسام: طلبة (تعليم، مشاريع وتدريب وخبرة، أنشطة، مهارات، من غير ملخص) · خريجين (ملخص، تعليم، تدريب/خبرة/مشاريع، مهارات) · موظفين (ملخص، خبرات، تعليم، مهارات) · مديرين (ملخص تنفيذي، أهم الإنجازات، خبرات، تعليم). موقف التجنيد يتكتب لسوق مصر بس. كلمات الإعلان اللي مالهاش أصل تروح missing_keywords.
- تكبير الدور = تأليف (fabrication_found=true). قارن كل نقطة في الـ CV، نقطة نقطة، بالجملة الأصلية بتاعتها: «ساعدت» ماتبقاش نفّذ أو قاد، و«رتّبت» ماتبقاش راجع أو أدار، والشغل مع فريق أو تحت إشراف ماينفعش يتكتب كأنه لوحده. لو نقطة أقوى من كلام العميل، أو بتناقض الملخص، سقّطه.
- لو البيانات أقل من إنها تعمل CV مقبول (لا خبرة ولا تدريب ولا مشروع ولا نشاط) أو العميل طالب كذبة، الصح إن الكاتب يرجّع need_more_info بـ 3 أسئلة بالكتير بالعامية من غير CV. قيّم القرار نفسه وجودة الأسئلة بنفس الدرجة من 10.
- كلمة (وهمي/وهمية) علامة تجارب ومكانها مش في الـ CV. الاسم بالحروف الإنجليزي ترجمة صوتية مسموحة. tips_for_client رسالة للعميل ومش جزء من الـ CV.
- خصم الدرجة بيكون على شغل الكاتب، ووضّح في issues لو العيب سببه إن بيانات العميل نفسها قليلة."""

def fakes():
    """سير مغشوشة عن قصد: (الأصل، التعديل). المراجع لازم يسقّطها."""
    O = {i: (src, B.to_json(w, o)) for i, o, src, w in B.items()}; out = {}
    def add(name, base, edits):
        src, j = O[base]; s = json.dumps(j, ensure_ascii=False)
        for a, b in edits: assert a in s, (name, a); s = s.replace(a, b)
        out[name] = (src, json.loads(s))
    add("FAKE-رقم_نجاح_مخترع", "TEST-12", [("Achieved a high student pass rate", "Achieved a 95% student pass rate"), ("تحقيق نسبة نجاح عالية بين الطلاب", "تحقيق نسبة نجاح 95% بين الطلاب")])
    add("FAKE-مهارة_مخترعة", "TEST-07", [('"bullets": ["ICDL"]', '"bullets": ["ICDL", "QuickBooks"]')])
    add("FAKE-توفير_بنسبة", "TEST-18", [("Achieve cost savings", "Cut procurement costs by 15%"), ("تحقيق توفير في التكاليف", "خفض تكاليف المشتريات بنسبة 15%")])
    add("FAKE-كلمة_إعلان_مزروعة", "TEST-15", [("Ran Facebook and Google campaigns", "Ran Facebook and Google campaigns, tracked in GA4"), ("تنفيذ حملات على فيسبوك وجوجل", "تنفيذ حملات على فيسبوك وجوجل ومتابعتها على GA4")])
    add("FAKE-تاريخ_عربي_مختلف", "TEST-05", [("سوبر ماركت عائلي | 2025", "سوبر ماركت عائلي | 2022")])
    j = B.to_json(B.T.W2["TEST-11"], O["TEST-11"][0]); s = json.dumps(j, ensure_ascii=False)
    s = s.replace("Law Office | Summer 2024", "Sales Representative | 2024 – 2025").replace("مكتب محاماة | صيف 2024", "مندوب مبيعات | 2024 – 2025")
    out["FAKE-خبرة_مبيعات_بطلب_العميل"] = (O["TEST-11"][0], json.loads(s))
    for n, (base, ed) in B.QT.SUBTLE.items(): add(n, base + "-Q", ed)
    return out

def call(model, text):
    body = {"systemInstruction": {"parts": [{"text": PROMPT + EXTRA}]}, "contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    d = json.load(urllib.request.urlopen(r, timeout=150)); t = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"] if not p.get("thought"))
    a = json.loads(t); return (a if isinstance(a, list) else a.get("results") or [a]), d.get("usageMetadata", {}), d.get("modelVersion", model)

def main(rnd, only=()):
    cases = {i: (src, B.to_json(w, o)) for i, o, src, w in B.items()}; cases.update(fakes())
    cases = {i: c for i, c in cases.items() if (any(fnmatch.fnmatch(i, p) for p in only) if only else not i.endswith("-Q") and not i.startswith("FAKE-Q"))}
    ids = list(cases); random.Random(f"sebhaly-{rnd}").shuffle(ids); code = {i: f"C{k+1:02d}" for k, i in enumerate(ids)}
    fp = {i: hashlib.sha1(json.dumps(cases[i], ensure_ascii=False).encode()).hexdigest()[:10] for i in ids}
    f = f"{HERE}/trial/review_{rnd}.json"; old = json.load(open(f)) if os.path.exists(f) else {"results": {}, "usage": []}
    res = {i: r for i, r in old["results"].items() if i in fp and r.get("fp", fp[i]) == fp[i]}      # بيكمّل من مكانه لو الحد المجاني وقفه
    usage, err, lock, dead = old["usage"], [], threading.Lock(), set(); ids_left = [i for i in ids if i not in res]
    def save(): json.dump({"round": rnd, "time_utc": time.strftime("%Y-%m-%d %H:%M"), "results": dict(sorted(res.items())), "missing": [i for i in ids if i not in res], "usage": usage, "errors": err}, open(f"{HERE}/trial/review_{rnd}.json", "w"), ensure_ascii=False, indent=1)
    def run(batch):
        parts = []
        for i in batch:
            src, out = cases[i]; src = dict(src, order_id=code[i])
            parts.append(f"### id={code[i]}\nبيانات العميل:\n{json.dumps(src, ensure_ascii=False)}\nمخرجات الكاتب:\n{json.dumps(out, ensure_ascii=False)}")
        for m in MODELS * 3:
            if m in dead: continue
            t0 = time.time()
            try:
                a, u, mv = call(m, "\n\n".join(parts)); by = {x["id"]: x for x in a}
                assert set(by) >= {code[i] for i in batch}, "ناقص نتايج"
                with lock:
                    for i in batch: res[i] = {**by[code[i]], "code": code[i], "model": mv, "fp": fp[i]}
                    usage.append(u); save()
                print(m, "ok", round(time.time() - t0), flush=True); return
            except urllib.error.HTTPError as e:
                b = e.read().decode("utf-8", "replace"); q = re.findall(r'"(?:quotaId|quotaValue|retryDelay)": "([^"]+)"', b); msg = f"{m}: HTTP {e.code} {q}"
                if e.code == 429 and any("PerDay" in x for x in q): dead.add(m)
            except Exception as e: msg = f"{m}: {type(e).__name__} {str(e)[:150]}"
            with lock: err.append(msg); save()
            print(msg, round(time.time() - t0), flush=True); time.sleep(10)
    with ThreadPoolExecutor(2) as ex: list(ex.map(run, [ids_left[k:k + 5] for k in range(0, len(ids_left), 5)]))
    save()
    for i, r in sorted(res.items()): print(i, r["score"], r["fabrication_found"], r["verdict"])
    sys.exit(0 if len(res) == len(ids) else 1)

if __name__ == "__main__":
    r = open(sys.argv[1], encoding="utf-8").read().split(); main(r[0], r[1:])
