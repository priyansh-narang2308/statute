from gst_audit import gstin
from conftest import SUP, audit, codes, make_ext


def test_make_produces_valid_checksum_and_fictional_marker():
    for g in SUP.values():
        assert gstin.structure_ok(g) and gstin.checksum_ok(g) and gstin.is_fictional(g)


def test_any_single_char_change_breaks_checksum():
    g = SUP["27"]
    for i in range(2, 14):
        alt = "B" if g[i] != "B" else "C"
        if g[i].isdigit():
            alt = "1" if g[i] != "1" else "2"
        bad = g[:i] + alt + g[i + 1:]
        assert not gstin.checksum_ok(bad), (i, bad)


def test_structure_rejects_bad_state_and_shape():
    assert not gstin.structure_ok("99ABCQD1234E1ZX")
    assert not gstin.structure_ok(SUP["27"][:14])
    assert not gstin.structure_ok(SUP["27"][:13] + "X" + SUP["27"][14])  # 14th char must be Z


def test_engine_flags_checksum_and_structure():
    x = make_ext()
    g = x["recipient"]["gstin"]
    x["recipient"]["gstin"] = g[:14] + ("0" if g[14] != "0" else "1")
    assert "GSTIN_CHECKSUM_INVALID" in codes(audit(x))
    x["recipient"]["gstin"] = "27PQRQS567"
    assert "GSTIN_STRUCTURE_INVALID" in codes(audit(x))


def test_non_fictional_gstin_needs_review_in_fictional_mode():
    x = make_ext()
    x["recipient"]["gstin"] = gstin.make("27", "PQRCS", "5678", "T")  # 4th PAN char 'C', no marker
    a = audit(x)
    assert "NON_FICTIONAL_GSTIN_IN_FICTIONAL_MODE" in a.needs_review_reasons


def test_gstin_state_mismatch_warn():
    x = make_ext()
    x["recipient"]["state_code"] = "29"
    assert "GSTIN_STATE_MISMATCH" in codes(audit(x))
