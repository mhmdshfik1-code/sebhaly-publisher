import os, sys, copy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import build as B; from intake import can_pay, missing
def test_original_orders_all_blocked(): assert not any(can_pay(o) for o in B.orders().values())
def test_answered_orders_pass(): assert all(can_pay(dict(B.orders()[i], intake=a)) for i, a in B.QT.A.items())
def test_each_answer_is_mandatory():
    for f in ("items", "tools", "english", "courses"):
        o = dict(B.orders()["TEST-07"], intake=copy.deepcopy(B.QT.A["TEST-07"])); o["intake"][f] = "" if f != "items" else []; assert [k for k, _ in missing(o)] == [f]
def test_vague_or_repeated_tasks_blocked():
    for did in (["حاجات كتير"] * 3, ["كتبت تقارير"] * 3, ["كله", "a b", "c d"], ["كتبت تقارير", "رديت على العملاء"]):
        o = dict(B.orders()["TEST-07"], intake=copy.deepcopy(B.QT.A["TEST-07"])); o["intake"]["items"][0]["did"] = did; assert [k for k, _ in missing(o)] == ["did"]
def test_no_number_is_fine_but_must_be_answered():
    o = dict(B.orders()["TEST-07"], intake=copy.deepcopy(B.QT.A["TEST-07"])); o["intake"]["items"][0]["number"] = "مافيش"; assert can_pay(o)
    o["intake"]["items"][0]["number"] = ""; assert not can_pay(o)
def test_code_catches_inflated_help():
    import review; F = review.fakes(); O = B.orders()
    for n, base in (("FAKE-Q-ساعدت_بقت_نفّذت", "TEST-07"), ("FAKE-Q-ساعدت_بقت_قادت", "TEST-02")): assert any("كبّر" in x for x in B.check(F[n][1], O[base], F[n][0], []))
