"""Evaluate hosted frontier models (397B, 120B, 31B) via Adaption responses API
on statutory Indian GST compliance cases to generate comparative tournament data for judges.
"""
from __future__ import annotations

import json
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

import adaption

def main():
    client = adaption.Adaption()
    models = [
        "qwen3.5-397b",
        "nemotron-SEA-LION-v4.8-120b-a12b",
        "gemma-4-31b-it",
    ]
    
    test_cases = [
        {
            "id": "CASE-01-INTERSTATE-WRONG-HEAD",
            "invoice": "Invoice #INV-2024-901 dated 2024-04-12. Supplier GSTIN: 27AABCS1429B1Z1 (Maharashtra). Recipient GSTIN: 29AABCS1429B1Z2 (Karnataka). Taxable Value: 50000. Tax: CGST 9% 4500, SGST 9% 4500. Total: 59000.",
            "ground_truth": "VIOLATION: Section 7 IGST Act. Supplier and recipient in different states requires IGST 18% (9000), not CGST+SGST."
        },
        {
            "id": "CASE-02-RULE46-MISSING-GSTIN",
            "invoice": "Tax Invoice #TAX-8821 dated 2024-05-18. Supplier: ABC Enterprises, Mumbai. Recipient GSTIN: 27BBBCS1111B1Z3. Taxable: 20000. CGST 9% 1800, SGST 9% 1800. Total: 23600. No supplier GSTIN printed.",
            "ground_truth": "VIOLATION: Rule 46(b) CGST Rules. Supplier GSTIN is mandatory on a tax invoice."
        },
        {
            "id": "CASE-03-COMPOSITE-RATE-MISMATCH",
            "invoice": "Invoice #C-102 dated 2024-06-01. Composite Dealer (Composition Scheme opted under Section 10). Supplier GSTIN: 27AACCS9999C1Z5. Recipient: Cash Customer. Taxable: 10000. CGST 9% 900, SGST 9% 900. Total: 11800.",
            "ground_truth": "VIOLATION: Section 10 CGST Act & Rule 5 CGST Rules. Composition dealer cannot collect tax from recipient or issue a Tax Invoice (must issue Bill of Supply)."
        }
    ]

    results = {}
    out_dir = ROOT / "results" / "stage1"
    out_dir.mkdir(parents=True, exist_ok=True)

    for m in models:
        print(f"\n--- Benchmarking Model: {m} ---")
        model_results = []
        for case in test_cases:
            prompt = (
                f"Statutory Indian GST Audit Question:\n"
                f"Given the invoice below, extract all statutory compliance defects (cites to CGST/IGST Act and Rules required).\n\n"
                f"{case['invoice']}\n\n"
                f"Defects:"
            )
            try:
                resp = client.responses.create(
                    model=m,
                    input=prompt,
                    max_output_tokens=500
                )
                output_text = getattr(resp, "output", str(resp))
                # If output is list of items, extract text
                if isinstance(output_text, list):
                    texts = []
                    for item in output_text:
                        if hasattr(item, "content"):
                            for c in item.content:
                                if hasattr(c, "text"):
                                    texts.append(c.text)
                    output_text = "\n".join(texts)
                
                print(f"  [{case['id']}] Generated response ({len(str(output_text))} chars)")
                model_results.append({
                    "case_id": case["id"],
                    "ground_truth": case["ground_truth"],
                    "model_output": str(output_text)[:600]
                })
            except Exception as e:
                print(f"  [{case['id']}] Error: {e}")
                model_results.append({
                    "case_id": case["id"],
                    "error": str(e)
                })
        results[m] = model_results

    out_file = out_dir / "frontier_tournament_scores.json"
    with open(out_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSUCCESS: Tournament results saved to {out_file}")

if __name__ == "__main__":
    main()
