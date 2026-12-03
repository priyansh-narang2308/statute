import random

from gen.generator import Gen
from gen.render import inr
from gen.render_ood import render_ood


def test_every_unseen_layout_keeps_the_audited_facts():
    g = Gen(7171, "ood_layouts")
    g.renderer = lambda f, r, hidden: ("x", "")  # we only need facts here
    seen = set()
    for k in range(400):
        _, facts, _ = g.make(k)
        for seed in range(40):
            tid, text = render_ood(facts, random.Random(seed))
            lay = tid[:2]
            if lay in seen:
                continue
            seen.add(lay)
            assert facts["supplier"]["name"] in text
            for p in ("supplier", "recipient"):
                if facts[p].get("gstin"):
                    assert facts[p]["gstin"] in text
            if facts["invoice"]["number"]:
                assert facts["invoice"]["number"] in text
            gt = facts["totals"]["grand_total"]
            assert inr(gt, True) in text or inr(gt, False) in text
            for ln in facts["lines"]:
                if ln["hsn"]:
                    assert ln["hsn"] in text
        if len(seen) == 8:
            break
    assert len(seen) == 8


def test_unseen_layout_ids_never_collide_with_training_templates():
    _, facts, _ = Gen(1, "ood_layouts").make(0)
    for s in range(30):
        tid, _ = render_ood(facts, random.Random(s))
        assert tid.startswith("O") and tid[0] not in "ETHSR"
