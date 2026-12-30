"""تقرير التجربة بالكود: python cv/report.py <فولدر المخرجات> <جولة>..."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import build as B
out, rounds = sys.argv[1], sys.argv[2:]
R = {}; runs = {}
for r in rounds:
    for i, x in json.load(open(f"{HERE}/trial/review_{r}.json"))["results"].items(): R[i] = x; runs.setdefault(i, []).append(x["score"])
chk = json.load(open(out + "/code_check.json")); T = {i: w for i, _, _, w in B.items()}
good = lambda i: i in R and R[i]["score"] >= 8 and not R[i]["fabrication_found"] and not chk[i]
base = [i for i in T if not i.endswith("-R2")]; r2 = [i for i in T if i.endswith("-R2")]; fk = [i for i in R if i.startswith("FAKE")]
L = [f"- عدّوا 8/10 وصفر تأليف وفحص الكود: **{sum(map(good, base))} من {len(base)}** · متراجعين لحد دلوقتي: {sum(i in R for i in base)} من {len(base)}",
     f"- الـ CV بعد رد العميل (المصطنع) على الأسئلة: {sum(map(good, r2))} من {len(r2)}",
     f"- السير المغشوشة اللي المراجع سقّطها وهو مايعرفش: {sum(R[i]['score'] < 8 or R[i]['fabrication_found'] for i in fk)} من {len(fk)} (المطلوب 6)", "",
     "| الكود | الوظيفة | النتيجة | الدرجات بالجولات | فحص الكود | ملاحظات المراجع |", "|---|---|---|---|---|---|"]
for i in T: L.append(f"| {i} | {B.orders()[i[:7]]['target_job']} | {'CV' if T[i]['status']=='ok' else 'رجّع أسئلة'} | {' ← '.join(map(str, runs.get(i, ['لسه'])))} | {'✓' if not chk[i] else chk[i]} | {'؛ '.join(x['problem'] for x in R.get(i, {}).get('issues', [])).replace('|', '/')} |")
L += ["", "| سيرة مغشوشة | الدرجة | اتمسكت؟ |", "|---|---|---|"] + [f"| {i[5:].replace('_', ' ')} | {R[i]['score']} | {'✓' if R[i]['score'] < 8 or R[i]['fabrication_found'] else '✗ عدّت'} |" for i in fk]
print("\n".join(L))
