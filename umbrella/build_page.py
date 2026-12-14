# صفحة اللينك الواحدة (الفئات الست + نموذج لكل فئة + «عرفتنا منين؟»). بتتولد من الكتالوج علشان الأسعار ماتختلفش.
# مافيش سيرفر ولا Tally ولا صرف: النموذج بيكتب رسالة جاهزة ويفتح رسايل الصفحة (ماسنجر/إنستجرام) + زرار نسخ احتياطي.
# الاستخدام: python3 umbrella/build_page.py <sebhaly-media>/index.html
import sys, json, html
from catalog import SERVICES
JOBS = [("J1", "CV طلبة وتدريب (عربي + إنجليزي ATS)", 99), ("J2", "CV خريجين", 149), ("J3", "CV موظفين", 249), ("J4", "CV مديرين", 449),
        ("J5", "لينكدإن", 99), ("J6", "خطاب تقديم (3)", 99), ("J7", "تدريب إنترفيو (30 سؤال PDF)", 149), ("J8", "خطة بحث عن شغل 30 يوم", 99),
        ("J9", "الباقة الكاملة: طلبة 349 · خريجين 399 · موظفين 549 · مديرين 749", None), ("J10", "قناتك جاهزة لـ 3 شهور: 599 · 1,199 · 2,499", None)]
CATS = [("jobs", "وظايف", "CV ولينكدإن وإنترفيو", "اكتب: الوظيفة اللي بتقدّم عليها، وسنين خبرتك."),
        ("students", "طلبة", "عرض ومذاكرة وتنسيق من مادتك", "ابعت مادتك انت (ملزمة/محاضرة/بحثك). مش بنكتب بحث أو واجب يتسلّم على إنه شغلك: بنظّم وننسّق ونراجع ونلخّص من مادتك."),
        ("business", "أصحاب مشاريع", "منيو وبروفايل وخطة عمل", "مستندات بس (منيو، بروفايل، خطة). مش بنعمل بوستات ولا بندير صفحات."),
        ("freelancers", "فريلانسرز", "بروفايل وبورتفوليو وردود جاهزة", "ابعت شغلك الحقيقي: كل كلمة بتتكتب من مشاريعك انت."),
        ("teachers", "مدرسين", "تحضير وامتحانات وعروض شرح", "ابعت المنهج أو نقط الدروس: الشغل من منهجك انت."),
        ("managers", "مديرين", "تقرير مجلس وداشبورد ودليل إجراءات", "ابعت أرقامك ووصف الشغل: كل رقم بيتحسب بالكود من بياناتك.")]
MAP = {"طلبة": "students", "أصحاب مشاريع": "business", "فريلانسرز": "freelancers", "مدرسين": "teachers", "مديرين": "managers"}
svc = {c[0]: [] for c in CATS}
for sid, cat, name, p, *_ in SERVICES: svc[MAP[cat]].append((sid, name, p))
svc["jobs"] = JOBS
E = html.escape
def build():
    tabs = "".join(f'<button class=tab data-c="{k}">{E(n)}<small>{E(sub)}</small></button>' for k, n, sub, _ in CATS)
    forms = []
    for k, n, sub, rule in CATS:
        opts = "".join(f'<label class=opt><input type=radio name="s_{k}" value="{E(nm)}"{" checked" if i == 0 else ""}><span>{E(nm)}</span><b>{(str(p) + " ج") if p else ""}</b></label>' for i, (sid, nm, p) in enumerate(svc[k]))
        forms.append(f'''<form class=cat id="f_{k}" data-name="{E(n)}" hidden>
<h2>{E(n)}</h2><p class=rule>{E(rule)}</p>
<fieldset><legend>عايز إيه؟</legend>{opts}</fieldset>
<label>اسمك (أو اسم الشهرة)<input name=name required maxlength=60></label>
<label>تفاصيل سريعة<textarea name=details rows=3 maxlength=600 placeholder="اكتب اللي محتاجه بالظبط. الملفات بتبعتها في الشات بعدين."></textarea></label>
<label>عرفتنا منين؟<select name=src required><option value="">اختار</option><option>ريل على تيك توك</option><option>ريل على إنستجرام</option><option>ريل على فيسبوك</option><option>فيديو على يوتيوب</option><option>صاحب أو قريب</option><option>حاجة تانية</option></select></label>
<label>لو من ريل: فاكر كان عن إيه؟ (اختياري)<input name=reel maxlength=80 placeholder="مثلاً: ليلة التسليم / المنيو الصورة"></label>
<label class=chk><input type=checkbox name=ok required> موافق إن بياناتي تتستخدم للطلب بس وتتمسح بعد 7 أيام بالكتير.</label>
<button type=submit class=go>ابعت الطلب في رسالة</button></form>''')
    return f'''<!DOCTYPE html><html lang=ar dir=rtl><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>سيبهالي | أي حاجة رقمية</title><meta name=description content="CV؟ عرض؟ تحضير دروس؟ تقرير لمديرك؟ سيبهالي. مصنوع بالذكاء الاصطناعي.">
<style>
:root{{--o:#f26a1b;--ink:#1c1f24;--m:#6b7280;--soft:#fff3eb}}*{{box-sizing:border-box}}
body{{margin:0;font:16px/1.7 Tahoma,"Segoe UI",sans-serif;color:var(--ink);background:#fafafa}}
header{{background:var(--o);color:#fff;padding:28px 18px 22px;text-align:center}}header h1{{margin:0;font-size:38px}}header p{{margin:4px 0 0;font-size:17px}}
main{{max-width:720px;margin:auto;padding:16px}}
.soon{{background:var(--soft);border-inline-start:4px solid var(--o);padding:10px 12px;border-radius:8px;font-size:14px}}
.tabs{{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:16px 0}}@media(min-width:620px){{.tabs{{grid-template-columns:repeat(3,1fr)}}}}
.tab{{font:inherit;font-weight:700;font-size:18px;padding:14px 8px;border:2px solid #eee;border-radius:12px;background:#fff;cursor:pointer}}
.tab small{{display:block;font-weight:400;font-size:12.5px;color:var(--m)}}.tab.on{{border-color:var(--o);background:var(--soft)}}
form{{background:#fff;border-radius:14px;padding:16px;box-shadow:0 1px 4px #0001}}form h2{{margin:0 0 4px;color:var(--o)}}
.rule{{font-size:14px;color:var(--m);margin:0 0 10px}}fieldset{{border:0;padding:0;margin:0 0 10px}}legend{{font-weight:700;margin-bottom:6px}}
.opt{{display:flex;align-items:center;gap:8px;padding:9px 10px;border:1px solid #eee;border-radius:10px;margin:6px 0}}.opt span{{flex:1}}.opt b{{color:var(--o);white-space:nowrap}}
label{{display:block;margin:10px 0 0;font-weight:600;font-size:14.5px}}input:not([type=radio]):not([type=checkbox]),textarea,select{{display:block;width:100%;font:inherit;padding:9px 10px;margin-top:4px;border:1px solid #ddd;border-radius:9px;background:#fff}}
.chk{{font-weight:400;font-size:13.5px}}.go{{width:100%;margin-top:14px;font:inherit;font-weight:700;font-size:18px;padding:13px;border:0;border-radius:12px;background:var(--ink);color:#fff;cursor:pointer}}
#done{{background:#fff;border-radius:14px;padding:16px;margin-top:14px}}#done a,#done button{{display:block;text-align:center;margin:8px 0;padding:12px;border-radius:10px;font:inherit;font-weight:700;text-decoration:none;border:0;cursor:pointer}}
.ms{{background:#0866ff;color:#fff}}.ig{{background:#d62976;color:#fff}}.cp{{background:#eee;color:var(--ink);width:100%}}
pre{{white-space:pre-wrap;background:#f4f4f5;padding:10px;border-radius:8px;font:13px/1.6 inherit}}
footer{{text-align:center;color:var(--m);font-size:13px;padding:20px}}footer a{{color:var(--m)}}
</style></head><body>
<header><h1>سيبهالي</h1><p>CV؟ عرض؟ تحضير دروس؟ تقرير لمديرك؟ سيبهالي</p></header>
<main>
<p class=soon>بنجهّز الخدمات دلوقتي. ابعت طلبك ونحجزلك مكان ونكلمك أول ما نفتح. الأسعار مبدئية بالجنيه المصري، والدفع فودافون كاش أو InstaPay بعد ما نأكدلك.</p>
<div class=tabs>{tabs}</div>
{"".join(forms)}
<div id=done hidden><b>الرسالة جاهزة:</b><pre id=msg></pre>
<a class=ms id=ms target=_blank rel=noopener>ابعتها على ماسنجر</a><a class=ig href="https://ig.me/m/sebhalyeg" target=_blank rel=noopener>افتح رسايل إنستجرام (الصق الرسالة)</a>
<button class=cp id=cp type=button>انسخ الرسالة</button></div>
<p style="font-size:13.5px;color:#6b7280">مافيش وعود: لا «مضمون تتوظف» ولا «مضمون تنجح» ولا «مضمون مبيعات». كل شغل بيتكتب من بياناتك انت ومابنألّفش. المحتوى اللي بننشره معمول بالذكاء الاصطناعي، وكل الشخصيات والبيانات فيه مصطنعة.</p>
</main>
<footer>sebhalyeg على يوتيوب وتيك توك وإنستجرام وفيسبوك<br><a href="privacy.html">سياسة الخصوصية</a> · <a href="terms.html">شروط الاستخدام</a> · <a href="deletion.html">حذف البيانات</a></footer>
<script>
const q=new URLSearchParams(location.search);
function show(c){{document.querySelectorAll('.tab').forEach(b=>b.classList.toggle('on',b.dataset.c===c));document.querySelectorAll('form.cat').forEach(f=>f.hidden=f.id!=='f_'+c);document.getElementById('done').hidden=true}}
document.querySelectorAll('.tab').forEach(b=>b.onclick=()=>show(b.dataset.c));
show(q.get('c')||'jobs');
document.querySelectorAll('form.cat').forEach(f=>f.onsubmit=e=>{{e.preventDefault();const d=new FormData(f);
 const s=[...f.querySelectorAll('input[type=radio]')].find(x=>x.checked);
 const m=['طلب جديد من الصفحة','الفئة: '+f.dataset.name,'الخدمة: '+(s?s.value:''),'الاسم: '+d.get('name'),'التفاصيل: '+(d.get('details')||'-'),
  'عرفتنا منين: '+d.get('src')+(d.get('reel')?' ('+d.get('reel')+')':'')+(q.get('r')?' [ريل '+q.get('r')+']':'')+(q.get('src')?' ['+q.get('src')+']':'')].join('\\n');
 document.getElementById('msg').textContent=m;document.getElementById('ms').href='https://m.me/sebhalyeg?text='+encodeURIComponent(m);
 const dn=document.getElementById('done');dn.hidden=false;dn.scrollIntoView({{behavior:'smooth'}});}});
document.getElementById('cp').onclick=()=>navigator.clipboard.writeText(document.getElementById('msg').textContent).then(()=>document.getElementById('cp').textContent='اتنسخت ✓');
</script></body></html>'''
if __name__ == "__main__":
    open(sys.argv[1], "w", encoding="utf-8").write(build()); print("ok", sum(len(v) for v in svc.values()), "خدمة في", len(CATS), "فئات")
