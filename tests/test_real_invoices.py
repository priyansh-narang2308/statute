import importlib.util
from pathlib import Path

from gst_audit.gstin import checksum_ok

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("anon", ROOT / "scripts" / "anonymise_invoice.py")
anon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(anon)


def _valid():
    from gst_audit.gstin import make
    return make("27", "ABCDE", "1234", "F")


def test_valid_gstin_stays_valid_and_keeps_state():
    g = _valid()
    f = anon.fake_gstin(g)
    assert f != g and f[:2] == "27" and checksum_ok(f) and f[12] == g[12]


def test_invalid_gstin_stays_invalid():
    g = _valid()
    bad = g[:14] + ("A" if g[14] != "A" else "B")
    assert not checksum_ok(bad)
    assert not checksum_ok(anon.fake_gstin(bad))


def test_mapping_is_consistent_and_pii_masked():
    g = _valid()
    t = f"Seller GSTIN {g}\nBuyer GSTIN {g}\nPAN ABCDE1234F phone 9876543210 mail a.b@x.co.in IFSC HDFC0001234\nA/c No: 50100012345678\nTotal 1,180.00 IGST 18%"
    out = anon.anonymise(t)
    assert out.count(anon.fake_gstin(g)) == 2 and g not in out
    for s in ("ABCDE1234F", "9876543210", "a.b@x.co.in", "HDFC0001234", "50100012345678"):
        assert s not in out
    assert "1,180.00" in out and "18%" in out


def test_real_data_is_gitignored():
    import subprocess
    r = subprocess.run(["git", "check-ignore", "-q", "data/real/texts/x.txt"], cwd=ROOT)
    assert r.returncode == 0
