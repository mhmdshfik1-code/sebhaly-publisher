"""قالب v4 (ملاحظة محمد 2026-12-27: «النصوص سريعة زيادة والصوت مش شغال في الريل بالكامل»).
نفس رسومات make_daily_reels.py وweek2.py، والفرق:
 - الراوي بيحكي الريل من أوله لآخره، ومدة كل مشهد = كلامه (مش 11 ث ثابتة).
 - الكابشن = نفس كلام الراوي، نص الجملة بيظهر كامل مرة واحدة ويفضل ثابت لحد آخر المشهد (مش كلمة بكلمة).
 - الكاميرا من غير هزّة. المؤثر البطل بين الجمل، واللي تحت الكلام واطي.
python3 daily_reels/v4.py <out_dir> <أرقام>
السطور في voice/scripts/v4_*.txt: رقم الريل + 1 موقف، 2 ضربة، 3 تكملة، 9 نهاية. الهوك هو السطر القديم برقم الريل نفسه."""
import glob, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import make_daily_reels as M, week2, cv_v4, week3
from make_daily_reels import *
import make_umbrella_reels_voice as W
K = U.K; MEM = "../ميمز/"; VS = .12; GAP = .28
path = lambda n: MEM + n[2:] if n.startswith("م:") else n
ALIAS = {803: 8032}      # الهوك اللي عدّى الفحص برقم تاني، فضربة 803 سطرها 8033

# الشات: كل رسالة بتظهر مع أنهي جزء من الكلام (رقم الجملة، 0 أول الجملة أو 1 بعد الفاصلة)
CHAT_CUES = {705: [None, (1, 1), (2, 0), (2, 1)], 514: [None, (1, 0), (1, 1), (2, 0)], 708: [None, (1, 1), (2, 0), (2, 1)], 802: [None, (1, 1), (2, 0), (2, 1)], **week3.CUES}

def voice_line(i):
    """آخر تسجيل ناجح للسطر من voice/out (اللي وقع في فحص النطق مايدخلش أبداً)."""
    hit = None
    for r in glob.glob(os.path.join(ROOT, "voice", "out", "*", "report.json")):
        rep = json.load(open(r, encoding="utf-8"))
        if rep.get("voice") != "Charon": continue      # الراوي الثابت بس (محمد 2026-12-31)
        for l in rep["lines"]:
            w = os.path.join(os.path.dirname(r), "lines", f"{i}.wav")
            if l["id"] == str(i) and l["ok"] and os.path.exists(w) and (hit is None or rep["time_utc"] > hit[2]): hit = (w, l["script"], rep["time_utc"])
    if not hit: raise SystemExit(f"السطر {i} مالوش تسجيل ناجح")
    return hit[:2]

need = lambda s: max(1.0, .3 * len(s.split()) + .1) + .08      # أقل وقت علشان النص يتقري (نفس حد الفحص)
SHOW = {"عمر": "عُمَر", "روح": "روّح", "ردت": "ردّت", "غير": "غيّر", "نزل": "نزّل", "صور": "صوّر", "يكبر": "يكبّر", "يصغره": "يصغّره", "تلون": "تلوّن", "لونت": "لوّنت", "كمل": "كمّل", "أجازة": "إجازة", "جدا": "جداً", "عُمَر شغل السخان": "عُمَر شغّل السخّان", "خلصته": "خلّصته"}      # كلمات بتتقري غلط من غير الشدّة
def clean(s):      # الكابشن من غير تشكيل، واسم عُمَر بس بتشكيله
    s = re.sub(r"[\u064b-\u0652]", "", s)
    for a, b in SHOW.items(): s = re.sub(rf"(?<!\w)(و?){a}(?!\w)", rf"\g<1>{b}", s)
    return s.strip(" .،")

class Line:
    def __init__(self, i):
        wav, self.script = voice_line(i); self.name = f"v4_{i}"; mp3 = os.path.join(K.rk.LIB, "راوي", self.name + ".mp3")
        trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", trim + ",silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-40dB,loudnorm=I=-15:TP=-2:LRA=7,aresample=44100", "-ac", "2", "-b:a", "192k", mp3], check=True)
        self.dur = W.dur(mp3); self.parts = [clean(p) for p in re.split("[،؟] ", self.script) if clean(p)]
        if "؟ " in self.script: self.parts[0] += "؟"
        if self.script.rstrip().endswith("؟") and not self.parts[-1].endswith("؟"): self.parts[-1] += "؟"
        if len(self.parts) > 2: self.parts = [self.parts[0], "، ".join(self.parts[1:])]
        if len(self.parts) == 2 and len("".join(self.parts)) < 26: self.parts = ["، ".join(self.parts)]      # جملة قصيرة: مرة واحدة
        self.cut = 0.0
        if len(self.parts) == 2:      # لحظة الجزء التاني = أقرب سكتة لمكانه المتوقع
            exp = self.dur * len(self.parts[0]) / sum(map(len, self.parts))
            log = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-32dB:d=0.08", "-f", "null", "-"], capture_output=True, text=True).stderr
            ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]; near = [e for e in ends if abs(e - exp) < .7]
            self.cut = min(near, key=lambda e: abs(e - exp)) if near else exp
            self.cut = max(self.cut, need(self.parts[0]))      # الجزء الأول يتقري الأول

def fit(d, s, z, w=730): return min(z, z * w / max(1, d.textlength(s, font=F(z), direction="rtl", language="ar")))
def still_cap(d, t, L, at):
    """سطرين ثابتين: الأول من أول المشهد، والتاني مع كلامه، والاتنين يفضلوا لآخر المشهد."""
    one = len(L.parts) == 1
    txt(d, (CX, 1262 if one else 1212), L.parts[0], fit(d, L.parts[0], 70), WHITE, INK, sw=8)
    if not one and t >= at + L.cut - .05: txt(d, (CX, 1305), L.parts[1], fit(d, L.parts[1], 70), YEL, INK, sw=8)

def calm_cam(t, dur, hits):      # زوم بطيء جداً من غير هزّة: النص يتقري
    z = 1 + .012 * (t / dur); return z, CX - CX / z, 860 - 860 / z

def make_v4(n, OUT):
    chat = n in M.CHATS; S = M.CHATS[n] if chat else R[n]
    H, E = Line(ALIAS.get(n, n)), Line(n * 10 + 9); body = [Line(n * 10 + 1), Line(8033 if n == 803 else n * 10 + 2)]
    if chat: body.append(Line(n * 10 + 3))
    K.VIOL.clear(); K.TEXTS.clear(); K.CUES.clear(); K._cam = calm_cam
    voice, sfx, reads = [], [], []      # (السطر، يبدأ إمتى) · (المؤثر، ثانية، dB، بطل؟) · (نص، ظاهر كام ثانية)
    d0 = max(VS + H.dur + .45, need(" ".join(S["hook"]))); hero_pad = .6
    voice.append((H, VS))
    if chat:
        t = d0; starts = []
        for L in body: starts.append(t); voice.append((L, t)); t += max(L.dur + GAP, need(L.parts[0]) if len(L.parts) == 1 else L.cut + need(L.parts[1]))
        t += hero_pad - GAP; cues = [0 if c is None else starts[c[0] - 1] + (body[c[0] - 1].cut if c[1] else 0) for c in CHAT_CUES[n]]
        total = t; e0 = t; end_len = max(2.5, .18 + E.dur + .5, .7 + need(S["end"][-1][2])); TOTAL = total + end_len
        heroes = [(nm, at, db, c) for nm, at, db, c in S["sfx"]]
        near = lambda at: S["punch"][0] == at and body[-1].dur + starts[-1] + .05 or cues[[m[0] for m in S["msgs"]].index(at)]
        cardsfx = [(nm, near(at), db, c) for nm, at, db, c in heroes]
        def scene(im, d, t):
            bg(im, S["bg"]); progress(d, t / TOTAL)
            for i, l in enumerate(S["hook"]): txt(d, (CX, 401 + i * 105), l, fit(d, l, 84, 640), YEL if i else WHITE, INK, sw=10)
            card(d, (150, 590, 840, 1250), fill=(28, 34, 52), r=44); d.rounded_rectangle((150, 590, 840, 680), 44, fill=(44, 52, 78)); txt(d, (CX, 635), S["who"], 40, WHITE, INK, sw=0)
            for i, (_, m, me) in enumerate(S["msgs"]):
                c = cues[i]; k = 1.0 if c == 0 else pop(t, c)
                if i and not me and c - .8 <= t < c: pill(d, 225, 760 + i * 125, "." * (1 + int(t * 4) % 3), 44, INK, CHAT, rtl=False)
                if k <= .02: continue
                if callable(m): m(d, 178, 760 + i * 125, k); continue      # رسالة مرسومة (week3.py)
                if m is M.THUMB: d.rounded_rectangle((178, 700 + i * 125, 178 + 130 * k, 820 + i * 125), 30, fill=CHAT); M.thumb(d, 178 + 65 * k, 762 + i * 125, 1.15 * k); continue
                hw = d.textlength(m, font=F(46), direction="rtl", language="ar") / 2 + 24
                pill(d, 812 - hw if me else 178 + hw, 760 + i * 125, m, 46, INK, ME if me else CHAT, k=k, pad=24)
            cur = [(L, s) for L, s in zip(body, starts) if t >= s - .05]
            if cur:
                L, s = cur[-1]; p = L.parts[1] if len(L.parts) > 1 and t >= s + L.cut - .05 else L.parts[0]
                pill(d, CX, 1318, p, fit(d, p, 52, 690), INK, YEL, pad=20)
            for nm, at, db, c in cardsfx:
                if at - .02 <= t <= at + .9: pill(d, CX, 1212, f"صوت: {c}", 26, INK, YEL, k=pop(t, at, .15), pad=14)
        SC = [(scene, total, [])]
        for L, s, nx in zip(body, starts, starts[1:] + [total]):
            if len(L.parts) > 1: reads += [(L.parts[0], L.cut), (L.parts[1], nx - s - L.cut)]
            else: reads.append((L.parts[0], nx - s))
        sfx += [(path(nm), at, db) for nm, at, db, _ in cardsfx] + [(MEM + "بلوب", c, -16) for c in cues[1:] if not any(abs(c - x[1]) < .2 for x in cardsfx)]
    else:
        D = [d0] + [max(.15 + L.dur + hero_pad, .15 + L.cut + need(L.parts[-1])) for L in body]
        end_len = max(2.5, .18 + E.dur + .5, .7 + need(S["end"][-1][2]))
        short = max(0, 10.4 - sum(D) - end_len) / 2; D[1] += short; D[2] += short      # الحد الأدنى للمدة 10 ث
        T0 = [0, D[0], D[0] + D[1]]; total = e0 = sum(D); TOTAL = total + end_len
        voice += [(L, T0[i + 1] + .15) for i, L in enumerate(body)]
        cardsfx = []; old = [3.0, 2.9, 2.9]
        for nm, (si, at), db, c in S["sfx"]:
            if si == 0: at = VS + H.dur + .05
            elif db >= -7: at = .15 + body[si - 1].dur + .05      # البطل بعد الجملة، مش فوقها
            else: at = at * D[si] / old[si]
            cardsfx.append((nm, si, at, db, c))
        def mk(si):
            f = D[si] / old[si] if si else 1.0
            def fn(im, d, t):
                bg(im, S["bg"][si]); progress(d, (T0[si] + t) / TOTAL)
                if si: tag2(d, S["tag"])
                S[f"v{si}"](im, d, t / f)
                if si: still_cap(d, t, body[si - 1], .15)
                else: hook2(d, 1.0, *S["hook"])
                for nm, s_, at, db, c in cardsfx:
                    if c and s_ == si and at - .02 <= t <= at + .9: pill(d, CX, 1172 if si == 0 else 464, f"صوت: {c}", 24, INK, YEL, k=pop(t, at, .15), pad=14)
            return fn
        SC = [(mk(i), D[i], []) for i in range(3)]
        for i, L in enumerate(body):
            reads.append((L.parts[0], D[i + 1]))
            if len(L.parts) > 1: reads.append((L.parts[1], D[i + 1] - .15 - L.cut))
        sfx += [(path(nm), T0[si] + at, db) for nm, si, at, db, _ in cardsfx]
    voice.append((E, e0 + max(.18, min(.6, end_len - E.dur - 1.0)))); SC.append((lambda im, d, t: (bg(im, ORGB), end_card(d, t, S["end"])), end_len, []))
    reads += [(" ".join(S["hook"]), d0), (S["end"][-1][2], end_len - .7)]
    busy = [(s, s + L.dur) for L, s in voice]
    def mix(starts):
        out = [(MEM + "ووش_سريع", 0.0, -14), ("كليك", .45, -13), (MEM + "بلوب", .75, -15)] + [(nm, t, min(db, -19) if any(a - .02 < t < b for a, b in busy) else db) for nm, t, db in sfx]
        K.CUES.clear()      # مافيش بلوب زيادة تحت الكلام
        return out + [("../راوي/" + L.name, s, 0) for L, s in voice]
    hero_t = [t for nm, t, db in sfx if db >= -7]
    ex = {"v4": True, "umbrella": S["cat"], "reel": n, "form": "chat" if chat else "scenes", "hook": " ".join(S["hook"]), "cta": S["end"][-1][2],
          "narrator": {"voice": "Gemini Charon", "line": H.script, "lines": [L.script for L, _ in voice], "start": VS, "end": round(busy[-1][1], 2), "segments": [[round(a, 2), round(b, 2)] for a, b in busy]},
          "reading": [[s, round(x, 2)] for s, x in reads]}
    W._render(OUT, SC, mix, hero_t, os.path.abspath(__file__), None, ex)
    print(n, "كلام", round(sum(b - a for a, b in busy), 1), "من", round(TOTAL, 1), "ث", [(s, round(x, 1)) for s, x in reads])

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for x in sys.argv[2:]: make_v4(int(x), os.path.join(sys.argv[1], f"{x}.mp4"))
