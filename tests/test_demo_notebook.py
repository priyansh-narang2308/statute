"""Test suite verifying integrity and syntax of interactive demo notebooks."""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_demo_notebooks_exist_and_valid():
    notebook_paths = [
        ROOT / "notebooks" / "statute_interactive_audit_demo.ipynb",
        ROOT / "kaggle" / "statute_interactive_audit_demo.ipynb",
    ]
    for p in notebook_paths:
        assert p.exists(), f"Notebook {p} does not exist"
        data = json.loads(p.read_text(encoding="utf-8"))
        assert data.get("nbformat") == 4
        assert "cells" in data
        assert len(data["cells"]) >= 10

        # Validate syntax of each code cell
        for i, cell in enumerate(data["cells"]):
            if cell.get("cell_type") == "code":
                source = "".join(cell.get("source", []))
                assert len(source.strip()) > 0, f"Empty code cell {i} in {p}"
                clean_lines = [
                    line for line in source.splitlines()
                    if not line.strip().startswith("!")
                ]
                clean_source = "\n".join(clean_lines)
                try:
                    ast.parse(clean_source)
                except SyntaxError as e:
                    raise AssertionError(f"SyntaxError in {p} cell {i}: {e}")


def test_kaggle_metadata_valid():
    meta_path = ROOT / "kaggle" / "demo-kernel-metadata.json"
    assert meta_path.exists()
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["id"] == "priyanshnarang/statute-gst-audit-interactive-demo"
    assert meta["code_file"] == "statute_interactive_audit_demo.ipynb"
    assert meta["enable_gpu"] is True
