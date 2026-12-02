"""Generator A and Verifier B must be independent; hidden data must be gitignored."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def imports(pkg):
    out = set()
    for p in (ROOT / "src" / pkg).rglob("*.py"):
        for n in ast.walk(ast.parse(p.read_text())):
            if isinstance(n, ast.Import):
                out |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                out.add(n.module.split(".")[0])
    return out


def test_verifier_does_not_import_generator():
    assert "gen" not in imports("verify")


def test_generator_does_not_import_engine_or_verifier():
    assert not ({"gst_audit", "verify", "evaluation"} & imports("gen"))


def test_verifier_never_reads_meta():
    src = (ROOT / "src" / "verify" / "verify.py").read_text()
    code = "\n".join(l for l in src.splitlines() if not l.strip().startswith(("#", "*")) and '"""' not in l)
    assert '"meta"' not in code and "'meta'" not in code


def test_hidden_split_is_gitignored():
    assert "data/hidden/" in (ROOT / ".gitignore").read_text().split()


def test_llm_client_restricted_to_cached_models():
    from evaluation.llm import ALLOWED_MODELS
    assert ALLOWED_MODELS == {"qwen3.5:2b", "gemma4:e2b", "gst-audit-a4:latest", "gst-audit-a4"}


def test_no_hidden_split_outputs_are_tracked():
    """Per-item outputs on the hidden split must never be committed (they expose its invoices)."""
    import subprocess
    tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=ROOT).stdout.splitlines()
    leaked = [p for p in tracked if p.startswith(("data/hidden/", "results/")) and "hidden" in p and "/raw/" in p]
    assert not leaked, leaked[:5]
