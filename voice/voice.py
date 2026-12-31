"""صوت سيبهالي: راوي واحد (Gemini TTS) للسطر الساخر + فحص نطق بودنين.
python -m voice.voice voice/scripts/<name>.txt   (المفتاح من GEMINI_API_KEY، مايتكتبش في أي ملف)

الملف: سطر لكل جملة بالشكل  id|النص بالتشكيل   (السطور اللي بتبدأ بـ # تعليقات)
الطريقة:
 1) طلب TTS واحد للملف كله (الحد المجاني ~10 طلبات/يوم/موديل).
 2) الودن الأولى: Gemini flash يكتب اللي سامعه «من غير ما يشوف السكريبت».
 3) المقارنة كلمة بكلمة: أي كلمة اتغيرت = السطر يقع (مش نسبة حروف، علشان «بعدّل» ≠ «بعض»).
 4) الودن التانية: Whisper small (موديل مستقل) يقطّع السطور لملفات wav ويدّي نسبة تطابق للمعلومية.
المخرجات في voice/out/<name>/: full.mp3 و lines/<id>.wav و report.json و report.md
"""
import os, sys, re, json, base64, subprocess, difflib, urllib.request, urllib.error, time, functools

API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
TTS_MODEL = "gemini-3.8-flash-tts"      # موديل واحد. حصته خلصت = نستنى، مافيش نزول لـ lite ولا لأي صوت تاني (قاعدة محمد 2026-12-31)
EAR_MODELS = ["gemini-3.5-flash", "gemini-3.8-flash", "gemini-flash-latest"]
VOICE = "Charon"      # الراوي الواحد، ثابت ومايتغيرش من بره (قرار محمد 2026-12-18 و2026-12-31)
STYLE_TAG = "[sarcastic]"  # Charon مابيقراش التاج بصوت عالي (Puck قراه، فممنوع)
WHISPER = os.environ.get("WHISPER_DIR", "/tmp/asr/sherpa-onnx-whisper-small/")


def call(model, body, timeout=120):
    key = os.environ["GEMINI_API_KEY"]
    req = urllib.request.Request(API.format(model), json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": key})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def read_script(path):
    rows = []
    for l in open(path, encoding="utf-8"):
        l = l.strip()
        if not l or l.startswith("#"): continue
        i, t = l.split("|", 1); rows.append((i.strip(), t.strip()))
    return rows


MARK = re.compile("[\u064b-\u0652\u0670]")
HUNDRED = re.compile("^[وب]?(?:ال)?مَيّ?َ?[ةه]$")      # «مَيَّة» = اللي بنشربها. الرقم 100 = «مِيَّة»
COUNT = {"جنيه", "في", "واحد", "واحده", "الف", "خمسين", "عشرين", "تلاتين", "اربعين", "ستين", "سبعين", "تمانين", "تسعين"}

# كلمات ليها قراية واحدة، ومن غير تشكيل في الريلز اللي محمد اعتمد صوتها 2026-12-29. تشكيلها ماحسّنش النطق (تجربة 2026-12-31)
PLAIN = set("أنا إيميل إيه الباقي الجار الجروب الجيران الخاص العيد اللوجو اللي اليوم تاني حاجات خاص دول راح راحوا ساعات شاي على عليه فوق فيديو فين فيه فيها قال قالوا كام كان كيس ماشي ماما مين نور هات هاتوا والجار وانت ودي وساب وفاضي وفي ولا يوم".split())


def lint(rows):
    """قبل ما نصرف طلب تسجيل: نص متشكّل، وأرقام حروف، ومن غير إنجليزي. بيرجّع قايمة المشاكل."""
    bad = []
    for i, t in rows:
        if re.search(r"[0-9٠-٩%٪]", t): bad.append(f"{i}: رقم مكتوب بالأرقام، اكتبه حروف")
        if re.search("[A-Za-z]", t): bad.append(f"{i}: كلمة إنجليزي، اكتبها زي ما بتتنطق")
        W = re.findall(r"[\u0621-\u0652\u0670]+", t)
        no = [w for w in W if len(MARK.sub("", w)) > 2 and not MARK.search(w) and w not in PLAIN]
        if no: bad.append(f"{i}: من غير تشكيل: {'، '.join(no)}")
        for k, w in enumerate(W):
            u = w.replace("\u064e\u0651", "\u0651\u064e")
            near = {re.sub("^[وب]", "", x) for x in words(" ".join(W[max(0, k - 1):k] + W[k + 1:k + 2]))} | set(words(" ".join(W[max(0, k - 1):k] + W[k + 1:k + 2])))
            if HUNDRED.match(u) and near & COUNT: bad.append(f"{i}: «{w}» معناها مياه، والرقم 100 يتكتب «مِيَّة»")
    return bad


def sound(wav):
    """مستوى السطر وأطول سكتة جواه. الحدود من 144 سطر متسجل: المتوسط −25.2 لـ −14.3 dB، وأطول سكتة 0.97 ث."""
    s = subprocess.run(["ffmpeg", "-i", wav, "-af", "volumedetect,silencedetect=n=-40dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = float(re.search(r"mean_volume: (\S+)", s)[1]); gap = max([float(x) for x in re.findall(r"silence_duration: (\S+)", s)] + [0])
    return {"mean_db": mean, "longest_pause_s": round(gap, 2), "sound_ok": mean >= -28 and gap <= 1.2}


def tts(rows, out_mp3):
    text = STYLE_TAG + " " + "\n\n".join(t for _, t in rows)
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    try: p = call(TTS_MODEL, body)["candidates"][0]["content"]["parts"][0]["inlineData"]
    except Exception as e:  # noqa
        why = f"{e.code} {e.read().decode()[:200]}" if isinstance(e, urllib.error.HTTPError) else f"{type(e).__name__} {str(e)[:200]}"
        raise SystemExit(f"التسجيل ماتمّش ({why}).\nالقاعدة: نستنى ونعيد بعدين، أو نستخدم تسجيل ناجح موجود في voice/out. مافيش صوت بديل.")
    raw = base64.b64decode(p["data"])
    if "wav" in p["mimeType"]: inp = ["-f", "wav", "-i", "-"]
    else:
        rate = re.search(r"rate=(\d+)", p["mimeType"]); inp = ["-f", "s16le", "-ar", rate.group(1) if rate else "24000", "-ac", "1", "-i", "-"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-ac", "1", "-b:a", "128k", out_mp3], input=raw, check=True)
    return TTS_MODEL


EAR_PROMPT = ("Transcribe this Egyptian Arabic audio EXACTLY as heard, word by word, in Arabic script, one spoken phrase per line. "
              "Write colloquial Egyptian spelling as pronounced (if qaf is a glottal stop, still write the intended word). "
              "Write numbers as Arabic words exactly as spoken. Do not correct, guess, or add anything. Output only the lines.")


def ear(mp3):
    a = base64.b64encode(open(mp3, "rb").read()).decode()
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mp3", "data": a}}, {"text": EAR_PROMPT}]}],
            "generationConfig": {"temperature": 0}}
    for wait in (5, 20, 40):      # الودن ساعات بترد 503/429 لثواني: 3 لفات قبل ما نستسلم، والسبب بيتطبع
        for m in EAR_MODELS:
            try:
                d = call(m, body); return m, d["candidates"][0]["content"]["parts"][-1]["text"].strip().splitlines()
            except Exception as e:  # noqa
                print("الودن", m, str(e)[:120]); time.sleep(wait)
    return None, []


def words(s):
    s = re.sub(r"[\u064B-\u0652\u0640]", "", s)
    s = re.sub("[إأآٱ]", "ا", s).replace("ة", "ه").replace("ى", "ي")
    s = re.sub(r"[^\w\s]", " ", s)
    return s.split()


def soft(w):  # فروق إملا مقبولة في العامية: حروف المد/الهمزة جوه الكلمة بس. آخر حرف بيفضل (معاه ≠ معها)
    w = w.replace("ط", "ت").replace("ذ", "ز").replace("ث", "ت")  # نطق مصري عادي (خمسطاشر = خمستاشر)
    return re.sub("[اءئؤ]", "", w[:-1]) + w[-1:] if len(w) > 2 else w  # الواو والياء بيفضلوا (افتكروهوش جمع ≠ افتكرهوش)


def compare(script_line, heard_line):
    a, b = words(script_line), words(heard_line)
    sa, sb = [soft(x) for x in a], [soft(x) for x in b]
    sm = difflib.SequenceMatcher(None, sa, sb); bad = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal": bad.append({"script": " ".join(a[i1:i2]), "heard": " ".join(b[j1:j2])})
    # «ده في» ممكن تتسمع «دفي»: لو نفس الحروف بالظبط من غير مسافات = مش غلط معنى
    if bad and len(a) != len(b) and soft("".join(a)) == soft("".join(b)): bad = []  # «ده في» اتسمعت «دفي» بس
    return bad


def realign(rows, heard):
    """الودن ساعات بتقسم الجملة الطويلة على سطرين: نقسم نفس الكلام المسموع على سطور السكريبت (من غير ما نغيّر ولا كلمة)، والمقارنة بعدها بنفس الشدة."""
    W = " ".join(heard).split(); n, H = len(rows), len(W); S = [[soft(w) for w in words(t)] for _, t in rows]
    hw = [soft("".join(words(w))) if words(w) else "" for w in W]
    if H < n: return heard
    best = {(0, 0): (0.0, [])}
    for i in range(n):
        for j in range(i + 1, H - (n - i - 1) + 1):
            c = [(best[(i, k)][0] + 2 * sum(b.size for b in difflib.SequenceMatcher(None, S[i], hw[k:j], autojunk=False).get_matching_blocks()) - abs(len(S[i]) - (j - k)) * .1, k)
                 for k in range(max(i, j - len(S[i]) - 4), j) if (i, k) in best]
            if c: v, k = max(c); best[(i + 1, j)] = (v, best[(i, k)][1] + [" ".join(W[k:j])])
    return best[(n, H)][1] if (n, H) in best else heard


def whisper_split(mp3, rows, outdir):
    import numpy as np, sherpa_onnx
    lines = [t for _, t in rows]; n = len(lines)
    R = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=WHISPER + "small-encoder.int8.onnx", decoder=WHISPER + "small-decoder.int8.onnx",
                                                    tokens=WHISPER + "small-tokens.txt", language="ar", task="transcribe", num_threads=4)
    pcm = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    dur = len(pcm) / 16000
    log = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-35dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    cuts = [0.0] + [(s + e) / 2 for s, e in zip(st, en) if s > 0.05 and e < dur - 0.05] + [dur]; C = len(cuts) - 1

    def norm(s): return soft("".join(words(s)))

    @functools.lru_cache(None)
    def txt(i, j):
        s = R.create_stream(); s.set_option("max_tokens_per_second", "20")
        s.accept_waveform(16000, np.concatenate([pcm[int(cuts[i] * 16000):int(cuts[j] * 16000)], np.zeros(16000, np.float32)])); R.decode_stream(s)
        return s.result.text

    def sim(t, l): return difflib.SequenceMatcher(None, norm(t), norm(l)).ratio()
    pace = sum(len(norm(l)) for l in lines) / dur      # حروف/ث في التسجيل كله
    def odd(li, a, e): return abs(np.log(max(.05, cuts[e] - cuts[a]) * pace / max(1, len(norm(lines[li])))))      # القطعة أقصر/أطول من كلامها = قطع غلط (Whisper لوحده غلط في 513 و514)

    @functools.lru_cache(None)
    def dp(li, ci):
        if li == n: return (0.0, ()) if ci == C else (-1e9, ())
        best = (-1e9, ())
        for cj in range(ci + 1, min(C - (n - li - 1), ci + 4) + 1):
            if odd(li, ci, cj) > 1.1: continue      # مستحيل بالطول: مانضيّعش عليها وقت Whisper
            r = dp(li + 1, cj)
            if r[0] < -1e8: continue
            v = sim(txt(ci, cj), lines[li]) - .5 * odd(li, ci, cj) + r[0]
            if v > best[0]: best = (v, (cj,) + r[1])
        return best
    if C < n or dp(0, 0)[0] < -1e8: return [{"error": f"السكتات {C} مش راكبة على السطور {n}"}] * n
    b = [0] + list(dp(0, 0)[1]); res = []
    os.makedirs(outdir, exist_ok=True)
    for k, (id_, line) in enumerate(rows):
        a, e = cuts[b[k]], cuts[b[k + 1]]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ss", f"{a:.3f}", "-to", f"{e:.3f}", "-af",
                        "silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse",
                        "-ar", "24000", "-ac", "1", f"{outdir}/{id_}.wav"], check=True)
        res.append({"start": round(a, 2), "end": round(e, 2), "whisper": txt(b[k], b[k + 1]), "whisper_pct": round(sim(txt(b[k], b[k + 1]), line) * 100), "cut_ok": bool(odd(k, b[k], b[k + 1]) < .5 and sim(txt(b[k], b[k + 1]), line) >= .55)})
    return res


def main(path):
    name = os.path.splitext(os.path.basename(path))[0]; out = f"voice/out/{name}"; os.makedirs(out, exist_ok=True)
    rows = read_script(path); mp3 = f"{out}/full.mp3"
    rep = {"script": path, "voice": VOICE, "time_utc": time.strftime("%Y-%m-%d %H:%M"), "lines": []}
    if not os.environ.get("GEMINI_API_KEY"):
        rep["error"] = "GEMINI_API_KEY مش موجود"; json.dump(rep, open(f"{out}/report.json", "w"), ensure_ascii=False, indent=1); sys.exit(1)
    bad = lint(rows)
    if bad: raise SystemExit("السكريبت مايتسجلش قبل ما يتصلّح:\n" + "\n".join(bad))
    old = json.load(open(f"{out}/report.json")) if os.path.exists(f"{out}/report.json") and os.path.exists(mp3) else {}
    if old.get("tts_model") and not old.get("ear_model") and [(l["id"], l["script"]) for l in old["lines"]] == [tuple(x) for x in rows]:
        rep["tts_model"] = old["tts_model"]; print("نفس التسجيل، بنعيد السمع بس")      # مايضيّعش طلب تسجيل من الحد اليومي
    else: rep["tts_model"] = tts(rows, mp3)
    rep["ear_model"], heard = ear(mp3)
    heard = [h.strip() for h in heard if h.strip()]
    if heard and len(heard) != len(rows): heard = realign(rows, heard)
    try: wh = whisper_split(mp3, rows, f"{out}/lines")
    except Exception as e: wh = [{"error": str(e)[:200]}] * len(rows)  # noqa
    ok_all = len(heard) == len(rows)
    for k, (id_, t) in enumerate(rows):
        h = heard[k] if k < len(heard) else ""
        bad = compare(t, h) if ok_all else [{"script": t, "heard": "عدد السطور المسموعة مختلف: " + " / ".join(heard)}]
        w = f"{out}/lines/{id_}.wav"; snd = sound(w) if wh[k].get("cut_ok") and os.path.exists(w) else {}
        rep["lines"].append({"id": id_, "script": t, "heard": h, "word_errors": bad, "ok": not bad and wh[k].get("cut_ok", False) and snd.get("sound_ok", False), **wh[k], **snd})
    rep["pass"] = all(l["ok"] for l in rep["lines"])
    json.dump(rep, open(f"{out}/report.json", "w"), ensure_ascii=False, indent=1)
    md = [f"# فحص صوت {name} — {'ناجح' if rep['pass'] else 'فيه سطور واقعة'}", f"الراوي {VOICE} · TTS {rep['tts_model']} · الودن {rep['ear_model']}", "",
          "| id | السكريبت | Gemini سمع | Whisper سمع | النتيجة |", "|---|---|---|---|---|"]
    for l in rep["lines"]:
        md.append(f"| {l['id']} | {l['script']} | {l['heard']} | {l.get('whisper','')} ({l.get('whisper_pct','')}٪) | {'✓' if l['ok'] else '✗ ' + '؛ '.join(e['script'] + '←' + e['heard'] for e in l['word_errors']) + ('' if l.get('sound_ok', True) else f" المستوى {l['mean_db']} dB وأطول سكتة {l['longest_pause_s']} ث")} |")
    open(f"{out}/report.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md)); sys.exit(0 if rep["pass"] else 2)


if __name__ == "__main__":
    main(sys.argv[1])
