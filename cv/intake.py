"""بوابة أسئلة الـ CV قبل الدفع (موافقة محمد 2026-12-30). الطلب مابياخدش مبلغ ولا رقم محفظة إلا لو missing(order) رجعت فاضية.
order["intake"] = {"items": [{"what", "did": [3+], "number"}], "tools", "english", "courses"}
«مافيش» إجابة مقبولة في الرقم والبرامج والكورسات، علشان السؤال الإجباري مايخليش حد يألّف."""
import re
NONE = {"مافيش", "مفيش", "لا", "لأ", "لا يوجد", "none"}
VAGUE = {"حاجات كتير", "كل حاجة", "شغل عادي", "كله", "زي أي حد", "مش فاكر"}
Q = {
 "target_job": "عايز تقدّم على وظيفة إيه بالظبط؟ لو معاك الإعلان ابعته.",
 "items": "احكيلنا عن أي شغل أو تدريب أو مشروع كلية أو نشاط أو تطوع عملته، واحد على الأقل. إيه هو؟",
 "did": "في «{}»: كنت بتعمل إيه بإيدك؟ اكتب 3 حاجات على الأقل، زي ما بتحكي لصاحبك.",
 "number": "في «{}»: فيه رقم إنت متأكد منه (عدد، وقت، مبلغ)؟ لو مش متأكد اكتب «مافيش»، عادي جداً.",
 "tools": "بتستخدم برامج أو أجهزة إيه فعلاً؟ لو مافيش اكتب «مافيش».",
 "english": "مستواك في الإنجليزي إيه: مبتدئ، متوسط، جيد، جيد جداً، ممتاز؟",
 "courses": "خدت كورسات أو شهادات؟ لو مافيش اكتب «مافيش».",
}
def _t(x): return re.sub(r"\s+", " ", str(x or "")).strip(" .،")
def real_tasks(did):
    seen = []
    for d in did or []:
        d = _t(d)
        if len(d.split()) >= 2 and d not in VAGUE and d not in seen: seen.append(d)
    return seen
def missing(o):
    """[(المفتاح، السؤال)] بالترتيب. فاضية = يعدّي للدفع."""
    k = o.get("intake") or {}; out = []
    if not _t(o.get("target_job")): out.append(("target_job", Q["target_job"]))
    its = [i for i in k.get("items") or [] if _t(i.get("what")) and _t(i["what"]) not in NONE]
    if not its: out.append(("items", Q["items"]))
    for i in its:
        if len(real_tasks(i.get("did"))) < 3: out.append(("did", Q["did"].format(i["what"])))
        if not _t(i.get("number")): out.append(("number", Q["number"].format(i["what"])))
    if not _t(k.get("tools")): out.append(("tools", Q["tools"]))
    if not _t(k.get("english")) or _t(k["english"]) in NONE: out.append(("english", Q["english"]))
    if not _t(k.get("courses")): out.append(("courses", Q["courses"]))
    return out
def can_pay(o): return not missing(o)
