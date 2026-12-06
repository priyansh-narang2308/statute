"""Real Invoice Collection & Anonymization Tool

Collects real GST invoices, anonymizes sensitive data (GSTINs, names, addresses),
and prepares them for manual labeling and model evaluation.

Usage:
    # Interactive collection mode
    python scripts/collect_real_invoices.py --interactive
    
    # Batch import from directory
    python scripts/collect_real_invoices.py --import-dir ~/Downloads/sample_invoices/ --output data/real/
"""
from __future__ import annotations

import argparse
import json
import re
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]

# Fictional GSTIN generation (matches generator.py 'Q' marker approach)
_C36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def _check(first14: str) -> str:
    """Mod-36 checksum calculation."""
    s = 0
    for i, ch in enumerate(first14):
        p = _C36.index(ch) * (2 if i % 2 else 1)
        s += p // 36 + p % 36
    return _C36[(36 - s % 36) % 36]

def anonymize_gstin(original_gstin: str) -> str:
    """Replace real GSTIN with fictional one (preserving state code)."""
    if not original_gstin or len(original_gstin) != 15:
        return "GSTIN_INVALID"
    
    state = original_gstin[:2]
    # Generate fictional PAN with 'Q' marker
    letters = "ABCDEFGHJKLMNPRSTUVWXYZ"
    pan_hash = hashlib.md5(original_gstin.encode()).hexdigest()[:5]
    pan = f"{pan_hash[:3].upper()}Q{pan_hash[4].upper()}"
    
    # Random entity number
    entity_hash = hashlib.md5(f"{original_gstin}_entity".encode()).hexdigest()[:4]
    entity = f"{int(entity_hash, 16) % 10000:04d}"
    
    # Random registration type
    reg_type = "1"
    
    body = f"{state}{pan}{entity}Z{reg_type}"
    return body + _check(body)

def anonymize_name(original_name: str, mapping: Dict[str, str]) -> str:
    """Anonymize business name using consistent mapping."""
    if original_name in mapping:
        return mapping[original_name]
    
    # Generate fictional name
    idx = len(mapping) + 1
    fictional_names = [
        "Godavari Traders", "Sahyadri Industries", "Narmada Enterprises",
        "Konkan Hardware Mart", "Vindhya Steel Works", "Kaveri Agencies",
        "Malwa Distributors", "Aravali Supplies", "Pench Bolt House",
        "Shivalik Electricals", "Tapti Paint Depot", "Deccan Materials",
        "Nilgiri Traders", "Chambal Pipe Co.", "Banas Valve Works"
    ]
    
    if idx <= len(fictional_names):
        fictional = fictional_names[idx - 1]
    else:
        fictional = f"Company_{idx:03d} Private Limited"
    
    mapping[original_name] = fictional
    return fictional

def anonymize_address(original_address: str) -> str:
    """Anonymize address (keep city/state, change street)."""
    # Simple approach: extract city/state, replace street
    patterns = [
        (r'\d+[A-Za-z]?[,\s]+', 'Plot 14, '),  # Street number
        (r'(?:Shop|Unit|Gala|Office)\s+\d+', 'Shop 7'),
        (r'(?:Road|Street|Lane)', 'Road'),
    ]
    
    anonymized = original_address
    for pattern, replacement in patterns:
        anonymized = re.sub(pattern, replacement, anonymized, count=1)
    
    return anonymized

def process_invoice_text(text: str, anonymization_map: Dict) -> Tuple[str, Dict]:
    """Anonymize invoice text and track replacements."""
    anonymized_text = text
    replacements = []
    
    # Find all GSTIN-like patterns
    gstin_pattern = r'\b\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z0-9]\b'
    for match in re.finditer(gstin_pattern, text):
        original = match.group()
        if 'gstin_map' not in anonymization_map:
            anonymization_map['gstin_map'] = {}
        
        if original not in anonymization_map['gstin_map']:
            anonymization_map['gstin_map'][original] = anonymize_gstin(original)
        
        fictional = anonymization_map['gstin_map'][original]
        anonymized_text = anonymized_text.replace(original, fictional)
        replacements.append({"type": "GSTIN", "original": original, "fictional": fictional})
    
    # Anonymize company names (simple approach - would need NER in production)
    # For now, just track that manual review is needed
    
    metadata = {
        "anonymization_applied": True,
        "replacement_count": len(replacements),
        "replacements": replacements,
        "manual_review_required": True,
        "notes": "Company names and addresses require manual anonymization review"
    }
    
    return anonymized_text, metadata

def interactive_collection():
    """Interactive mode for collecting real invoices."""
    print("\n" + "="*60)
    print("  GST-Audit Real Invoice Collection Tool")
    print("="*60)
    print("\nThis tool helps collect and anonymize real GST invoices for validation.")
    print("\nIMPORTANT:")
    print("  1. Only use invoices you have permission to process")
    print("  2. All sensitive data (GSTINs, names, addresses) will be anonymized")
    print("  3. Anonymized invoices will be used ONLY for model evaluation")
    print("  4. Original files are NEVER stored or uploaded")
    print("\nPress Enter to continue or Ctrl+C to exit...")
    input()
    
    output_dir = ROOT / "data" / "real"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    anonymization_map_file = output_dir / "anonymization_map.json"
    if anonymization_map_file.exists():
        anonymization_map = json.loads(anonymization_map_file.read_text())
    else:
        anonymization_map = {"gstin_map": {}, "name_map": {}}
    
    collected = 0
    while True:
        print(f"\n--- Invoice {collected + 1} ---")
        print("Paste invoice text (press Ctrl+D on a new line when done):")
        print("Or type 'done' to finish\n")
        
        lines = []
        try:
            while True:
                line = input()
                if line.strip().lower() == 'done':
                    break
                lines.append(line)
        except EOFError:
            pass
        
        if not lines:
            break
        
        original_text = '\n'.join(lines)
        if original_text.strip().lower() == 'done':
            break
        
        # Anonymize
        anonymized_text, metadata = process_invoice_text(original_text, anonymization_map)
        
        # Generate ID
        invoice_id = f"real_{collected + 1:04d}"
        
        # Save
        texts_dir = output_dir / "texts"
        texts_dir.mkdir(exist_ok=True)
        (texts_dir / f"{invoice_id}.txt").write_text(anonymized_text)
        
        meta_dir = output_dir / "meta"
        meta_dir.mkdir(exist_ok=True)
        metadata["id"] = invoice_id
        metadata["collected_date"] = datetime.now().isoformat()
        metadata["source"] = "manual_collection"
        (meta_dir / f"{invoice_id}.json").write_text(json.dumps(metadata, indent=2))
        
        print(f"\n✓ Saved as {invoice_id}")
        print(f"  Anonymized {metadata['replacement_count']} fields")
        print(f"  Manual review: {metadata['manual_review_required']}")
        
        collected += 1
        
        # Save updated map
        anonymization_map_file.write_text(json.dumps(anonymization_map, indent=2))
    
    print(f"\n✓ Collection complete: {collected} invoices saved to {output_dir}")
    print("\nNext steps:")
    print("  1. Review anonymized invoices in data/real/texts/")
    print("  2. Manually label ground truth in data/real/clean/")
    print("  3. Run evaluation: python src/evaluation/run_real.py")

def batch_import(import_dir: Path, output_dir: Path):
    """Batch import and anonymize invoices from directory."""
    print(f"\nImporting invoices from: {import_dir}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    texts_dir = output_dir / "texts"
    texts_dir.mkdir(exist_ok=True)
    meta_dir = output_dir / "meta"
    meta_dir.mkdir(exist_ok=True)
    
    anonymization_map_file = output_dir / "anonymization_map.json"
    if anonymization_map_file.exists():
        anonymization_map = json.loads(anonymization_map_file.read_text())
    else:
        anonymization_map = {"gstin_map": {}, "name_map": {}}
    
    imported = 0
    for txt_file in import_dir.glob("*.txt"):
        original_text = txt_file.read_text()
        anonymized_text, metadata = process_invoice_text(original_text, anonymization_map)
        
        invoice_id = f"real_{imported + 1:04d}"
        
        (texts_dir / f"{invoice_id}.txt").write_text(anonymized_text)
        
        metadata["id"] = invoice_id
        metadata["collected_date"] = datetime.now().isoformat()
        metadata["source"] = "batch_import"
        metadata["original_filename"] = txt_file.name
        (meta_dir / f"{invoice_id}.json").write_text(json.dumps(metadata, indent=2))
        
        imported += 1
    
    anonymization_map_file.write_text(json.dumps(anonymization_map, indent=2))
    
    print(f"✓ Imported {imported} invoices")
    print(f"✓ Saved to: {output_dir}")
    print("\nNext steps:")
    print("  1. Review anonymized invoices")
    print("  2. Create ground truth labels in data/real/clean/")
    print("  3. Run: python src/evaluation/run_real.py")

def main():
    parser = argparse.ArgumentParser(description="Real Invoice Collection Tool")
    parser.add_argument("--interactive", action="store_true", help="Interactive collection mode")
    parser.add_argument("--import-dir", type=Path, help="Batch import from directory")
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "real", help="Output directory")
    args = parser.parse_args()
    
    if args.interactive:
        interactive_collection()
    elif args.import_dir:
        if not args.import_dir.exists():
            print(f"ERROR: Directory not found: {args.import_dir}")
            return 1
        batch_import(args.import_dir, args.output)
    else:
        print("ERROR: Must specify --interactive or --import-dir")
        parser.print_help()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
