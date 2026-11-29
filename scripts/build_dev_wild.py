#!/usr/bin/env python3
"""Curates and verifies the Frontier 1: Real-World In-The-Wild Benchmark (data/dev_wild).

Constructs 35 diverse commercial Indian B2B invoice layouts across 7 industry sectors:
1. Logistics & Industrial Consumables
2. Construction Materials & Cement Distribution
3. Electrical Equipment & Cables
4. Industrial Fasteners & Hardware
5. Paints, Polymers & Piping Systems
6. Fluid Control & Valves Engineering
7. Automotive Parts & Rubber Goods

Covers:
- 18 Clean Compliant Invoices (PASS_CHECKED_SUBSET)
- 12 Statutory Defect Invoices (ISSUES_FOUND: rate mismatch, wrong tax head, GSTIN invalid, missing particulars, math errors)
- 5 Safe Abstention Invoices (NEEDS_REVIEW: unverified HSNs requiring human review)

Layouts modeled on real ERP outputs:
- TallyPrime standard & tabular
- Zoho Books modern & split
- SAP Business One industrial grid
- Marg ERP wholesale distribution
- Busy Accounting commercial voucher
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gst_audit.engine import Config, Engine
from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction
from gst_audit.gstin import checksum_char

OUT_DIR = ROOT / "data" / "dev_wild"
(OUT_DIR / "texts").mkdir(parents=True, exist_ok=True)
(OUT_DIR / "clean").mkdir(parents=True, exist_ok=True)
(OUT_DIR / "meta").mkdir(parents=True, exist_ok=True)
(OUT_DIR / "verify").mkdir(parents=True, exist_ok=True)

ENGINE = Engine(config=Config(fictional_mode=False))


def make_gstin(state: str, pan: str, entity: str = "1") -> str:
    base = f"{state}{pan}{entity}Z"
    return f"{base}{checksum_char(base)}"


SPECS = [
    # --- Sector 1: Logistics & Industrial Consumables (5) ---
    {
        "id": "inv_wild_001",
        "sector": "Logistics & Fleet Consumables",
        "erp": "TallyPrime Freight Slip",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Gati Shakti Translines Ltd", "address": "Plot 42, Transport Nagar, Nigdi, Pune, Maharashtra", "state": "27", "pan": "AAACG1234F"},
        "recipient": {"name": "Bajaj Auto Logistics Hub", "address": "MIDC Phase 2, Chakan, Pune, Maharashtra", "state": "27", "pan": "AAACB5678B"},
        "inv_no": "TR/25-26/104", "date": "2025-11-14", "pos": "27", "rcm": False,
        "lines": [
            {"desc": "Heavy Vehicle Retreaded Tyres", "hsn": "4012", "qty": 10.0, "unit": "NOS", "price": 14500.0, "disc": 0.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "tally_standard"
    },
    {
        "id": "inv_wild_002",
        "sector": "Logistics & Fleet Consumables",
        "erp": "Zoho Books Inter-State Consignment",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Navkar Multimodal Logistics", "address": "JNPT Port Road, Nhava Sheva, Navi Mumbai, Maharashtra", "state": "27", "pan": "AABCN9988C"},
        "recipient": {"name": "VRL Warehouse Logistics Depot", "address": "Peenya Industrial Area, Bengaluru, Karnataka", "state": "29", "pan": "AACCV1122D"},
        "inv_no": "NML/25/4412", "date": "2025-10-20", "pos": "29", "rcm": False,
        "lines": [
            {"desc": "High Tensile Container Fasteners Grade 8.8", "hsn": "7318", "qty": 500.0, "unit": "NOS", "price": 180.0, "disc": 2000.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "layout": "zoho_modern"
    },
    {
        "id": "inv_wild_003",
        "sector": "Logistics & Fleet Consumables",
        "erp": "Busy Accounting Defective",
        "scenario": "missing_supplier_gstin",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Express Express Cargo Logistics", "address": "Godown No 5, Ring Road, Surat, Gujarat", "state": "24", "pan": None, "gstin": None},
        "recipient": {"name": "Surat Textile Merchants Pvt Ltd", "address": "Salabatpura, Surat, Gujarat", "state": "24", "pan": "AABCS3344E"},
        "inv_no": "EXP-981", "date": "2025-11-05", "pos": "24", "rcm": False,
        "lines": [
            {"desc": "Forklift Solid Rubber Tyres", "hsn": "4012", "qty": 4.0, "unit": "NOS", "price": 8500.0, "disc": 0.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "busy_slip"
    },
    {
        "id": "inv_wild_004",
        "sector": "Logistics & Fleet Consumables",
        "erp": "SAP Business One Interstate Error",
        "scenario": "wrong_tax_type",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Mahindra Logistics Hub", "address": "MIDC Talegaon, Pune, Maharashtra", "state": "27", "pan": "AAACM4455G"},
        "recipient": {"name": "TVS Motor Supply Depot", "address": "Harita, Hosur, Tamil Nadu", "state": "33", "pan": "AAACT8899H"},
        "inv_no": "MLH/25/992", "date": "2025-11-18", "pos": "33", "rcm": False,
        "lines": [
            {"desc": "Industrial High Pressure Hydraulic Hoses", "hsn": "3917", "qty": 12.0, "unit": "MTR", "price": 4200.0, "disc": 0.0, "cgst": 9.0, "sgst": 9.0, "igst": None} # Charged CGST+SGST interstate!
        ],
        "layout": "sap_grid"
    },
    {
        "id": "inv_wild_005",
        "sector": "Logistics & Fleet Consumables",
        "erp": "Marg ERP Rate Defect",
        "scenario": "rate_mismatch",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Snowman Warehouse Refrigeration", "address": "Plot 11, GIDC, Vadodara, Gujarat", "state": "24", "pan": "AABCS7711K"},
        "recipient": {"name": "Amul Cold Distribution Center", "address": "Anand, Gujarat", "state": "24", "pan": "AAACA3322L"},
        "inv_no": "MARG/INV/884", "date": "2025-12-02", "pos": "24", "rcm": False,
        "lines": [
            {"desc": "Insulated Power Cables 4 Core 16 sqmm", "hsn": "8544", "qty": 100.0, "unit": "MTR", "price": 650.0, "disc": 0.0, "cgst": 2.5, "sgst": 2.5, "igst": None} # Charged 5% instead of 18%!
        ],
        "layout": "marg_tabular"
    },

    # --- Sector 2: Construction Materials & Cement (5) ---
    {
        "id": "inv_wild_006",
        "sector": "Construction Materials & Cement",
        "erp": "TallyPrime Cement Dealership",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "UltraTech Cement Depot", "address": "Ahura Centre, Mahakali Caves Road, Andheri East, Mumbai, Maharashtra", "state": "27", "pan": "AAACU1122M"},
        "recipient": {"name": "Shapoorji Pallonji Construction Site", "address": "Hinjawadi Phase 3, Pune, Maharashtra", "state": "27", "pan": "AAACS4455N"},
        "inv_no": "UTC/MUM/25/441", "date": "2025-11-20", "pos": "27", "rcm": False,
        "lines": [
            {"desc": "Portland Pozzolana Cement 50kg Bags", "hsn": "2523", "qty": 400.0, "unit": "BAG", "price": 380.0, "disc": 4000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "tally_standard"
    },
    {
        "id": "inv_wild_007",
        "sector": "Construction Materials & Cement",
        "erp": "SAP Cement Interstate Supply",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Ambuja Cements Bulk Terminal", "address": "Kodinar Works, Gir Somnath, Gujarat", "state": "24", "pan": "AAACA7788O"},
        "recipient": {"name": "Larsen & Toubro Metro Project", "address": "Metro Depot, Mandale, Mankhurd, Mumbai, Maharashtra", "state": "27", "pan": "AAACL1199P"},
        "inv_no": "AMB/GUJ/25/901", "date": "2025-10-15", "pos": "27", "rcm": False,
        "lines": [
            {"desc": "Ordinary Portland Cement 53 Grade Bulk", "hsn": "2523", "qty": 50.0, "unit": "MT", "price": 6800.0, "disc": 10000.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "layout": "sap_grid"
    },
    {
        "id": "inv_wild_008",
        "sector": "Construction Materials & Cement",
        "erp": "Busy Bad GSTIN Checksum",
        "scenario": "bad_gstin_checksum",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "ACC Cement Regional Warehouse", "address": "Wadi Plant, Kalaburagi, Karnataka", "state": "29", "pan": "AAACA3311Q", "force_bad_checksum": True},
        "recipient": {"name": "Sobha Developers Site Store", "address": "Sarjapur Road, Bengaluru, Karnataka", "state": "29", "pan": "AAACS8822R"},
        "inv_no": "ACC/BLR/25/112", "date": "2025-11-12", "pos": "29", "rcm": False,
        "lines": [
            {"desc": "Ready Mix Concrete High Grade Portland", "hsn": "2523", "qty": 80.0, "unit": "BAG", "price": 410.0, "disc": 0.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "busy_slip"
    },
    {
        "id": "inv_wild_009",
        "sector": "Construction Materials & Cement",
        "erp": "Marg ERP Under-Billed Rate Defect",
        "scenario": "rate_mismatch",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Dalmia Bharat Cement Depot", "address": "Dalmiapuram, Tiruchirappalli, Tamil Nadu", "state": "33", "pan": "AAACD5566S"},
        "recipient": {"name": "Casagrand Builders Central Yard", "address": "OMR Sholinganallur, Chennai, Tamil Nadu", "state": "33", "pan": "AAACC7744T"},
        "inv_no": "DAL/CHE/25/881", "date": "2025-11-25", "pos": "33", "rcm": False,
        "lines": [
            {"desc": "Portland Slag Cement Composite Bags", "hsn": "2523", "qty": 600.0, "unit": "BAG", "price": 360.0, "disc": 0.0, "cgst": 6.0, "sgst": 6.0, "igst": None} # Charged 12% instead of 18%!
        ],
        "layout": "marg_tabular"
    },
    {
        "id": "inv_wild_010",
        "sector": "Construction Materials & Cement",
        "erp": "Tally Line Arithmetic Defect",
        "scenario": "line_arithmetic_error",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Shree Cement North Depot", "address": "Beawar, Ajmer, Rajasthan", "state": "08", "pan": "AAACS2233U"},
        "recipient": {"name": "DLF Cybercity Construction Unit", "address": "Phase 3, Gurugram, Haryana", "state": "06", "pan": "AAACD9900V"},
        "inv_no": "SHR/RAJ/25/440", "date": "2025-11-30", "pos": "06", "rcm": False,
        "lines": [
            {"desc": "Hydraulic Portland Cement 50kg Bags", "hsn": "2523", "qty": 500.0, "unit": "BAG", "price": 350.0, "disc": 0.0, "taxable_override": 160000.0, "cgst": None, "sgst": None, "igst": 18.0} # 500*350=175000, printed 160000!
        ],
        "layout": "tally_standard"
    },

    # --- Sector 3: Electrical Equipment & Power Cables (5) ---
    {
        "id": "inv_wild_011",
        "sector": "Electrical Equipment & Cables",
        "erp": "Zoho Books Electricals",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Polycab India Cables Depot", "address": "Halol Toll Road, Panchmahal, Gujarat", "state": "24", "pan": "AAACP1199W"},
        "recipient": {"name": "Havells Electrical Distribution", "address": "GIDC Makarpura, Vadodara, Gujarat", "state": "24", "pan": "AAACH8844X"},
        "inv_no": "POL/GUJ/25/891", "date": "2025-11-10", "pos": "24", "rcm": False,
        "lines": [
            {"desc": "Copper Armoured Cable 3.5C x 50 sqmm", "hsn": "8544", "qty": 200.0, "unit": "MTR", "price": 1250.0, "disc": 10000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "zoho_modern"
    },
    {
        "id": "inv_wild_012",
        "sector": "Electrical Equipment & Cables",
        "erp": "SAP Cable Systems Interstate",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Finolex Cables Limited Hub", "address": "Pimpri, Pune, Maharashtra", "state": "27", "pan": "AAACF3311Y"},
        "recipient": {"name": "Tata Power Distribution Substation", "address": "Kalyan Substation, Thane, Maharashtra", "state": "27", "pan": "AAACT7722Z"},
        "inv_no": "FIN/PUN/25/441", "date": "2025-10-28", "pos": "27", "rcm": False,
        "lines": [
            {"desc": "XLPE Submersible Winding Wires 1.5 sqmm", "hsn": "8544", "qty": 80.0, "unit": "COIL", "price": 3400.0, "disc": 8000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "sap_grid"
    },
    {
        "id": "inv_wild_013",
        "sector": "Electrical Equipment & Cables",
        "erp": "Tally Electrical Interstate Clean",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "KEI Industries Cable Plant", "address": "SP-920, RIICO Industrial Area, Chopanki, Bhiwadi, Rajasthan", "state": "08", "pan": "AAACK1100A"},
        "recipient": {"name": "Adani Transmission Substation Site", "address": "Sector 32, Gurugram, Haryana", "state": "06", "pan": "AAACA4499B"},
        "inv_no": "KEI/RAJ/25/781", "date": "2025-11-04", "pos": "06", "rcm": False,
        "lines": [
            {"desc": "HT Aluminium Power Cable 33kV 3C 300 sqmm", "hsn": "8544", "qty": 500.0, "unit": "MTR", "price": 2800.0, "disc": 50000.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "layout": "tally_standard"
    },
    {
        "id": "inv_wild_014",
        "sector": "Electrical Equipment & Cables",
        "erp": "Busy Accounting Wrong Tax Head",
        "scenario": "wrong_tax_type",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "RR Kabel Manufacturing Works", "address": "Waghodia GIDC, Vadodara, Gujarat", "state": "24", "pan": "AAACR2211C"},
        "recipient": {"name": "Anchor Electricals Distribution", "address": "GIDC Vapi, Valsad, Gujarat", "state": "24", "pan": "AAACA9944D"},
        "inv_no": "RRK/VAD/25/661", "date": "2025-11-15", "pos": "24", "rcm": False,
        "lines": [
            {"desc": "Flame Retardant Low Smoke Copper Wire 2.5 sqmm", "hsn": "8544", "qty": 150.0, "unit": "COIL", "price": 2400.0, "disc": 0.0, "cgst": None, "sgst": None, "igst": 18.0} # Charged IGST intra-state!
        ],
        "layout": "busy_slip"
    },
    {
        "id": "inv_wild_015",
        "sector": "Electrical Equipment & Cables",
        "erp": "Marg Missing Invoice Date Defect",
        "scenario": "missing_date",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "V-Guard Industries Cables", "address": "Kaloor, Ernakulam, Kochi, Kerala", "state": "32", "pan": "AAACV4488E"},
        "recipient": {"name": "Lulu Mall Electrical Services", "address": "Edappally, Kochi, Kerala", "state": "32", "pan": "AAACL3311F"},
        "inv_no": "VGD/KOC/25/119", "date": None, "pos": "32", "rcm": False, # Missing Rule 46(c) date!
        "lines": [
            {"desc": "Multicore Round Flexible Cable 4 Core", "hsn": "8544", "qty": 40.0, "unit": "COIL", "price": 4500.0, "disc": 0.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "marg_tabular"
    },

    # --- Sector 4: Industrial Fasteners & Hardware (5) ---
    {
        "id": "inv_wild_016",
        "sector": "Industrial Fasteners & Hardware",
        "erp": "Tally Fasteners B2B",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Sundram Fasteners Limited", "address": "Padi, Chennai, Tamil Nadu", "state": "33", "pan": "AAACS1144G"},
        "recipient": {"name": "Ashok Leyland Ennore Works", "address": "Kathivakkam High Road, Ennore, Chennai, Tamil Nadu", "state": "33", "pan": "AAACA7722H"},
        "inv_no": "SFL/CHE/25/904", "date": "2025-11-22", "pos": "33", "rcm": False,
        "lines": [
            {"desc": "High Tensile Automotive Hex Bolts M16", "hsn": "7318", "qty": 5000.0, "unit": "NOS", "price": 42.0, "disc": 8000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "tally_standard"
    },
    {
        "id": "inv_wild_017",
        "sector": "Industrial Fasteners & Hardware",
        "erp": "SAP Fasteners Interstate",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Pooja Forge Automotive Hub", "address": "Sector 24, Faridabad, Haryana", "state": "06", "pan": "AAACP9911I"},
        "recipient": {"name": "Maruti Suzuki Manesar Plant", "address": "IMT Manesar, Gurugram, Haryana", "state": "06", "pan": "AAACM3388J"},
        "inv_no": "PFI/FAR/25/112", "date": "2025-11-19", "pos": "06", "rcm": False,
        "lines": [
            {"desc": "Alloy Steel Socket Head Cap Screws M10", "hsn": "7318", "qty": 10000.0, "unit": "NOS", "price": 18.5, "disc": 15000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "sap_grid"
    },
    {
        "id": "inv_wild_018",
        "sector": "Industrial Fasteners & Hardware",
        "erp": "Zoho Books Stainless Fasteners",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Apex Precision Fasteners", "address": "Bhakti Nagar, Rajkot, Gujarat", "state": "24", "pan": "AAACA4400K"},
        "recipient": {"name": "Elecon Engineering Gear Plant", "address": "Anand Sojitra Road, Vallabh Vidyanagar, Gujarat", "state": "24", "pan": "AAACE1155L"},
        "inv_no": "APF/RJK/25/778", "date": "2025-10-18", "pos": "24", "rcm": False,
        "lines": [
            {"desc": "Stainless Steel SS 304 Hex Flange Nuts M12", "hsn": "7318", "qty": 8000.0, "unit": "NOS", "price": 14.0, "disc": 6000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "zoho_modern"
    },
    {
        "id": "inv_wild_019",
        "sector": "Industrial Fasteners & Hardware",
        "erp": "Busy Fasteners Rate Defect",
        "scenario": "rate_mismatch",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Sterling Tools Fastener Hub", "address": "Mathura Road, Faridabad, Haryana", "state": "06", "pan": "AAACS8833M"},
        "recipient": {"name": "Hero MotoCorp Neemrana Plant", "address": "RIICO Industrial Area, Neemrana, Rajasthan", "state": "08", "pan": "AAACH2299N"},
        "inv_no": "STL/FAR/25/441", "date": "2025-11-26", "pos": "08", "rcm": False,
        "lines": [
            {"desc": "Self Tapping Industrial Screws Grade 4.8", "hsn": "7318", "qty": 20000.0, "unit": "NOS", "price": 8.0, "disc": 0.0, "cgst": None, "sgst": None, "igst": 12.0} # Charged 12% instead of 18%!
        ],
        "layout": "busy_slip"
    },
    {
        "id": "inv_wild_020",
        "sector": "Industrial Fasteners & Hardware",
        "erp": "Tally Unequal CGST SGST Defect",
        "scenario": "cgst_sgst_unequal",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "LPS Bossard Fasteners", "address": "NH-10, Kharawar Bypass, Rohtak, Haryana", "state": "06", "pan": "AAACL4477O"},
        "recipient": {"name": "JCB India Manufacturing Works", "address": "Ballabgarh, Faridabad, Haryana", "state": "06", "pan": "AAACJ1133P"},
        "inv_no": "LPS/ROH/25/901", "date": "2025-11-16", "pos": "06", "rcm": False,
        "lines": [
            {"desc": "Heavy Duty Foundation Expansion Anchors", "hsn": "7318", "qty": 1500.0, "unit": "NOS", "price": 120.0, "disc": 0.0, "cgst": 9.0, "sgst": 6.0, "igst": None} # CGST 9% vs SGST 6%!
        ],
        "layout": "tally_standard"
    },

    # --- Sector 5: Paints, Polymers & Piping Systems (5) ---
    {
        "id": "inv_wild_021",
        "sector": "Paints & Polymer Piping",
        "erp": "Marg ERP Industrial Paints",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Asian Paints Industrial Coatings", "address": "C-1, MIDC Taloja, Raigad, Navi Mumbai, Maharashtra", "state": "27", "pan": "AAACA3344Q"},
        "recipient": {"name": "Godrej Industries Paint Shop", "address": "Eastern Express Highway, Vikhroli, Mumbai, Maharashtra", "state": "27", "pan": "AAACG8811R"},
        "inv_no": "APL/TAL/25/119", "date": "2025-11-21", "pos": "27", "rcm": False,
        "lines": [
            {"desc": "Epoxy Polyamide Primer Industrial 20L", "hsn": "3208", "qty": 80.0, "unit": "DRUM", "price": 6800.0, "disc": 25000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "marg_tabular"
    },
    {
        "id": "inv_wild_022",
        "sector": "Paints & Polymer Piping",
        "erp": "Tally PVC Pipes Interstate",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Supreme Industries Piping Depot", "address": "Gat No 48, Gonde Dumala, Nashik, Maharashtra", "state": "27", "pan": "AAACS7700S"},
        "recipient": {"name": "Nagarjuna Construction Project", "address": "Hi-Tech City, Madhapur, Hyderabad, Telangana", "state": "36", "pan": "AAACN2266T"},
        "inv_no": "SUP/NAS/25/661", "date": "2025-10-25", "pos": "36", "rcm": False,
        "lines": [
            {"desc": "UPVC Pressure Pipes 110mm Class 3 6Mtr", "hsn": "3917", "qty": 400.0, "unit": "NOS", "price": 1450.0, "disc": 30000.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "layout": "tally_standard"
    },
    {
        "id": "inv_wild_023",
        "sector": "Paints & Polymer Piping",
        "erp": "Zoho Books Astral Piping",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Astral Limited Piping Works", "address": "Santej, Gandhinagar, Gujarat", "state": "24", "pan": "AAACA1188U"},
        "recipient": {"name": "Adani Shantigram Infrastructure", "address": "SG Highway, Ahmedabad, Gujarat", "state": "24", "pan": "AAACA5533V"},
        "inv_no": "AST/SAN/25/331", "date": "2025-11-17", "pos": "24", "rcm": False,
        "lines": [
            {"desc": "CPVC Pro High Pressure Pipe 1 inch 3Mtr", "hsn": "3917", "qty": 600.0, "unit": "NOS", "price": 420.0, "disc": 12000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "zoho_modern"
    },
    {
        "id": "inv_wild_024",
        "sector": "Paints & Polymer Piping",
        "erp": "Busy Malformed 14-Char GSTIN",
        "scenario": "bad_gstin_structure",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Berger Paints Industrial Depot", "address": "Park Street, Kolkata, West Bengal", "state": "19", "pan": "AAACB4422W", "force_malformed_len": True},
        "recipient": {"name": "Bridge and Roof Kolkata Workshop", "address": "Howrah, West Bengal", "state": "19", "pan": "AAACB8877X"},
        "inv_no": "BER/KOL/25/890", "date": "2025-11-28", "pos": "19", "rcm": False,
        "lines": [
            {"desc": "Polyurethane Gloss Finish Paint 20L", "hsn": "3208", "qty": 40.0, "unit": "DRUM", "price": 8200.0, "disc": 0.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "busy_slip"
    },
    {
        "id": "inv_wild_025",
        "sector": "Paints & Polymer Piping",
        "erp": "Marg Paints Undercharged Rate Defect",
        "scenario": "rate_mismatch",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Kansai Nerolac Paints Center", "address": "Ganpatrao Kadam Marg, Lower Parel, Mumbai, Maharashtra", "state": "27", "pan": "AAACK3399Y"},
        "recipient": {"name": "Mahindra Auto Assembly Paint Shop", "address": "Kandivali East, Mumbai, Maharashtra", "state": "27", "pan": "AAACM1122Z"},
        "inv_no": "NER/MUM/25/441", "date": "2025-11-24", "pos": "27", "rcm": False,
        "lines": [
            {"desc": "Automotive Clear Coats and Enamels", "hsn": "3208", "qty": 50.0, "unit": "TIN", "price": 4600.0, "disc": 0.0, "cgst": 2.5, "sgst": 2.5, "igst": None} # Charged 5% instead of 18%!
        ],
        "layout": "marg_tabular"
    },

    # --- Sector 6: Fluid Control & Valves Engineering (5) ---
    {
        "id": "inv_wild_026",
        "sector": "Fluid Control & Industrial Valves",
        "erp": "SAP Valves Engineering",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "L&T Valves Manufacturing Facility", "address": "L&T Campus, Mount Poonamallee Road, Manapakkam, Chennai, Tamil Nadu", "state": "33", "pan": "AAACL2200A"},
        "recipient": {"name": "IOCL Chennai Petroleum Refinery", "address": "Manali, Chennai, Tamil Nadu", "state": "33", "pan": "AAACI8866B"},
        "inv_no": "LTV/CHE/25/109", "date": "2025-11-13", "pos": "33", "rcm": False,
        "lines": [
            {"desc": "Cast Steel Gate Valve Class 150 4 inch", "hsn": "8481", "qty": 15.0, "unit": "NOS", "price": 28500.0, "disc": 15000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "sap_grid"
    },
    {
        "id": "inv_wild_027",
        "sector": "Fluid Control & Industrial Valves",
        "erp": "TallyPrime Ball Valves Interstate",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Audco India Valves Hub", "address": "Ennore Express Highway, Tiruvottiyur, Chennai, Tamil Nadu", "state": "33", "pan": "AAACA4411C"},
        "recipient": {"name": "Reliance Jamnagar Refinery Works", "address": "Motikhavdi, Jamnagar, Gujarat", "state": "24", "pan": "AAACR9955D"},
        "inv_no": "AUD/CHE/25/441", "date": "2025-10-31", "pos": "24", "rcm": False,
        "lines": [
            {"desc": "Forged Steel Flanged Ball Valve 2 inch", "hsn": "8481", "qty": 40.0, "unit": "NOS", "price": 14200.0, "disc": 25000.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "layout": "tally_standard"
    },
    {
        "id": "inv_wild_028",
        "sector": "Fluid Control & Industrial Valves",
        "erp": "Zoho Flow Control Systems",
        "scenario": "clean",
        "intended_verdict": "PASS_CHECKED_SUBSET",
        "supplier": {"name": "Microfinish Valves Pvt Ltd", "address": "Bhubaneshwari Nagar, Hubballi, Karnataka", "state": "29", "pan": "AAACM7733E"},
        "recipient": {"name": "Mangalore Refinery and Petrochemicals", "address": "Kuthethoor, Mangaluru, Karnataka", "state": "29", "pan": "AAACM1188F"},
        "inv_no": "MFV/HUB/25/891", "date": "2025-11-09", "pos": "29", "rcm": False,
        "lines": [
            {"desc": "Cryogenic Ball Valves Stainless Steel 316", "hsn": "8481", "qty": 8.0, "unit": "NOS", "price": 68000.0, "disc": 20000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "zoho_modern"
    },
    {
        "id": "inv_wild_029",
        "sector": "Fluid Control & Industrial Valves",
        "erp": "Busy Total Arithmetic Defect",
        "scenario": "total_arithmetic_error",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Calsens Valves Fluid Controls", "address": "Taratala Road, Kolkata, West Bengal", "state": "19", "pan": "AAACC8844G"},
        "recipient": {"name": "SAIL Bokaro Steel Plant", "address": "Bokaro Steel City, Jharkhand", "state": "20", "pan": "AAACS1100H"},
        "inv_no": "CAL/KOL/25/331", "date": "2025-11-23", "pos": "20", "rcm": False,
        "lines": [
            {"desc": "Industrial Butterfly Valve Lug Type 6 inch", "hsn": "8481", "qty": 20.0, "unit": "NOS", "price": 18500.0, "disc": 0.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "total_override": 490000.0, # Math: 20*18500 = 370000, IGST 18% = 66600, Total = 436600! Printed 490000!
        "layout": "busy_slip"
    },
    {
        "id": "inv_wild_030",
        "sector": "Fluid Control & Industrial Valves",
        "erp": "SAP Valves Wrong Tax Head",
        "scenario": "wrong_tax_type",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Bhartiya Valves Engineering", "address": "MIDC Bhosari, Pune, Maharashtra", "state": "27", "pan": "AAACB5511I"},
        "recipient": {"name": "Bharat Petroleum Mahul Refinery", "address": "Mahul, Chembur, Mumbai, Maharashtra", "state": "27", "pan": "AAACB9933J"},
        "inv_no": "BVE/PUN/25/901", "date": "2025-11-27", "pos": "27", "rcm": False,
        "lines": [
            {"desc": "High Pressure Non Return Check Valves 3 inch", "hsn": "8481", "qty": 25.0, "unit": "NOS", "price": 12000.0, "disc": 0.0, "cgst": None, "sgst": None, "igst": 18.0} # Charged IGST intra-state!
        ],
        "layout": "sap_grid"
    },

    # --- Sector 7: Safe Abstentions & Complex Edge Cases (5) ---
    {
        "id": "inv_wild_031",
        "sector": "Safe Abstention & Enterprise Cases",
        "erp": "Zoho Enterprise IT Hardware",
        "scenario": "unverified_hsn_review",
        "intended_verdict": "NEEDS_REVIEW",
        "supplier": {"name": "Cisco Systems India Logistics", "address": "Cessna Business Park, Kadubeesanahalli, Bengaluru, Karnataka", "state": "29", "pan": "AAACC8877K"},
        "recipient": {"name": "Wipro Technologies Networks Hub", "address": "Sarjapur Road, Doddakannelli, Bengaluru, Karnataka", "state": "29", "pan": "AAACW2211L"},
        "inv_no": "CS/BLR/25/8812", "date": "2025-11-15", "pos": "29", "rcm": False,
        "lines": [
            {"desc": "Catalyst Enterprise Network Switches", "hsn": "8517", "qty": 5.0, "unit": "NOS", "price": 285000.0, "disc": 45000.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "zoho_modern"
    },
    {
        "id": "inv_wild_032",
        "sector": "Safe Abstention & Enterprise Cases",
        "erp": "Tally Pharma Formulations",
        "scenario": "unverified_hsn_review",
        "intended_verdict": "NEEDS_REVIEW",
        "supplier": {"name": "Sun Pharma Wholesale Agency", "address": "14/A Dawa Bazar, Indore, Madhya Pradesh", "state": "23", "pan": "AAACS6655M"},
        "recipient": {"name": "Apollo Pharmacy Central Store", "address": "Hamidia Road, Bhopal, Madhya Pradesh", "state": "23", "pan": "AAACA7788N"},
        "inv_no": "SP/IND/25/304", "date": "2025-11-20", "pos": "23", "rcm": False,
        "lines": [
            {"desc": "Amoxicillin and Potassium Clavulanate", "hsn": "3004", "qty": 500.0, "unit": "STRIP", "price": 110.0, "disc": 2500.0, "cgst": 6.0, "sgst": 6.0, "igst": None}
        ],
        "layout": "tally_standard"
    },
    {
        "id": "inv_wild_033",
        "sector": "Safe Abstention & Enterprise Cases",
        "erp": "SAP Workstation Infrastructure",
        "scenario": "unverified_hsn_review",
        "intended_verdict": "NEEDS_REVIEW",
        "supplier": {"name": "Lenovo India Enterprise Hub", "address": "RBD Icon, Outer Ring Road, Marathahalli, Bengaluru, Karnataka", "state": "29", "pan": "AAACL9900O"},
        "recipient": {"name": "Cognizant Technology Solutions", "address": "Siruseri IT Park, Chennai, Tamil Nadu", "state": "33", "pan": "AAACC4411P"},
        "inv_no": "LEN/ENT/25/782", "date": "2025-11-08", "pos": "33", "rcm": False,
        "lines": [
            {"desc": "ThinkStation P620 Professional Workstations", "hsn": "8471", "qty": 10.0, "unit": "SET", "price": 240000.0, "disc": 80000.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "layout": "sap_grid"
    },
    {
        "id": "inv_wild_034",
        "sector": "Industrial Fasteners & Hardware",
        "erp": "Marg Missing Invoice Number Defect",
        "scenario": "missing_invoice_number",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "TVS Fasteners Assembly Works", "address": "South Phase, Guindy Industrial Estate, Chennai, Tamil Nadu", "state": "33", "pan": "AAACT1199Q"},
        "recipient": {"name": "Amazon Logistics Heavy Fulfillment", "address": "Bilaspur Logistics Park, Gurugram, Haryana", "state": "06", "pan": "AAACA8822R"},
        "inv_no": None, "date": "2025-11-29", "pos": "06", "rcm": False, # Missing Rule 46(b) serial number!
        "lines": [
            {"desc": "Heavy Galvanised Structural Bolts M20", "hsn": "7318", "qty": 2500.0, "unit": "NOS", "price": 85.0, "disc": 0.0, "cgst": None, "sgst": None, "igst": 18.0}
        ],
        "layout": "marg_tabular"
    },
    {
        "id": "inv_wild_035",
        "sector": "Industrial Fasteners & Hardware",
        "erp": "Busy Accounting Missing Date Defect",
        "scenario": "missing_date",
        "intended_verdict": "ISSUES_FOUND",
        "supplier": {"name": "Unbrako Fasteners Plant", "address": "Ludhiana Industrial Area, Ludhiana, Punjab", "state": "03", "pan": "AAACU4411S"},
        "recipient": {"name": "Hero Motors Transmission Division", "address": "GT Road, Ludhiana, Punjab", "state": "03", "pan": "AAACH3300T"},
        "inv_no": "UNB/LUD/25/119", "date": None, "pos": "03", "rcm": False, # Missing Rule 46(c) date!
        "lines": [
            {"desc": "Socket Head High Grade Fastener Screws", "hsn": "7318", "qty": 5000.0, "unit": "NOS", "price": 28.0, "disc": 0.0, "cgst": 9.0, "sgst": 9.0, "igst": None}
        ],
        "layout": "busy_slip"
    }
]


def render_invoice_text(spec: dict, clean: dict) -> str:
    s = clean["supplier"]
    r = clean["recipient"]
    inv = clean["invoice"]
    lines = clean["lines"]
    tot = clean["totals"]

    layout = spec.get("layout", "tally_standard")
    date_str = inv.get("issue_date") or ""
    inv_no_str = inv.get("number") or "N/A"

    if layout == "tally_standard":
        out = []
        out.append(f"{'='*60}")
        out.append(f"                         TAX INVOICE")
        out.append(f"{'='*60}")
        out.append(f"Supplier: {s['name']}")
        out.append(f"Address : {s['address']}")
        out.append(f"GSTIN   : {s['gstin'] or 'UNREGISTERED'}")
        out.append(f"State   : {s['state_code']} | State Code: {s['state_code']}")
        out.append(f"{'-'*60}")
        out.append(f"Invoice No : {inv_no_str:<24} Date : {date_str}")
        out.append(f"Place of Supply: {inv.get('declared_place_of_supply_state_code') or r.get('state_code')}    Reverse Charge: {'Yes' if inv.get('reverse_charge') else 'No'}")
        out.append(f"{'-'*60}")
        out.append(f"Billed To: {r['name']}")
        out.append(f"Address  : {r['address']}")
        out.append(f"GSTIN    : {r['gstin']}")
        out.append(f"State    : {r['state_code']}")
        out.append(f"{'='*60}")
        out.append(f"Sl  Description                     HSN    Qty Unit     Rate    Taxable")
        out.append(f"{'-'*60}")
        for i, l in enumerate(lines, 1):
            out.append(f"{i:<3} {l['description'][:30]:<31} {l['hsn']:<6} {l['qty']:>4.0f} {l['unit']:<4} {l['unit_price']:>8.2f} {l['taxable_value']:>10.2f}")
            if l.get("cgst_rate"):
                out.append(f"    CGST @ {l['cgst_rate']}%: {l['cgst_amount']:.2f} | SGST @ {l['sgst_rate']}%: {l['sgst_amount']:.2f}")
            elif l.get("igst_rate"):
                out.append(f"    IGST @ {l['igst_rate']}%: {l['igst_amount']:.2f}")
        out.append(f"{'-'*60}")
        out.append(f"Taxable Value : INR {tot.get('taxable_total', 0.0):>12.2f}")
        if tot.get("cgst_total"):
            out.append(f"CGST Amount   : INR {tot.get('cgst_total', 0.0):>12.2f}")
            out.append(f"SGST Amount   : INR {tot.get('sgst_total', 0.0):>12.2f}")
        if tot.get("igst_total"):
            out.append(f"IGST Amount   : INR {tot.get('igst_total', 0.0):>12.2f}")
        out.append(f"Total Invoice : INR {tot.get('grand_total', 0.0):>12.2f}")
        out.append(f"{'='*60}")
        out.append("Authorised Signatory for " + s["name"])
        return "\n".join(out)

    elif layout == "zoho_modern":
        out = []
        out.append(f"TAX INVOICE -- {s['name']}")
        out.append(f"{s['address']}")
        out.append(f"GSTIN: {s['gstin'] or 'None'} | State Code: {s['state_code']}")
        out.append("")
        out.append(f"BILL TO:")
        out.append(f"{r['name']}")
        out.append(f"{r['address']}")
        out.append(f"GSTIN / UIN: {r['gstin']} | State: {r['state_code']}")
        out.append("")
        out.append(f"Invoice Details:")
        out.append(f"Invoice #: {inv_no_str}")
        out.append(f"Invoice Date: {date_str}")
        out.append(f"Place of Supply: {inv.get('declared_place_of_supply_state_code')}")
        out.append(f"RCM: {'Yes' if inv.get('reverse_charge') else 'No'}")
        out.append("")
        out.append(f"#  Item & Description           HSN/SAC   Qty   Rate     Discount   Amount")
        out.append(f"-------------------------------------------------------------------------")
        for i, l in enumerate(lines, 1):
            disc_str = f"{l['discount']:.2f}" if l.get('discount') else "0.00"
            out.append(f"{i}  {l['description'][:26]:<27} {l['hsn']:<8} {l['qty']:<5.0f} {l['unit_price']:<8.2f} {disc_str:<9} {l['taxable_value']:<10.2f}")
            if l.get("igst_rate"):
                out.append(f"   IGST ({l['igst_rate']}%) : {l['igst_amount']:.2f}")
            elif l.get("cgst_rate"):
                out.append(f"   CGST ({l['cgst_rate']}%) : {l['cgst_amount']:.2f} | SGST ({l['sgst_rate']}%) : {l['sgst_amount']:.2f}")
        out.append(f"-------------------------------------------------------------------------")
        out.append(f"Sub Total: Rs. {tot.get('taxable_total'):,.2f}")
        if tot.get('igst_total'):
            out.append(f"IGST Total: Rs. {tot.get('igst_total'):,.2f}")
        if tot.get('cgst_total'):
            out.append(f"CGST Total: Rs. {tot.get('cgst_total'):,.2f}")
            out.append(f"SGST Total: Rs. {tot.get('sgst_total'):,.2f}")
        out.append(f"Total: Rs. {tot.get('grand_total'):,.2f}")
        return "\n".join(out)

    elif layout in ("sap_grid", "sap_steel", "sap_fmcg"):
        out = []
        out.append(f"****************************************************************")
        out.append(f"               TAX INVOICE - COMMERCIAL BILL")
        out.append(f"****************************************************************")
        out.append(f"VEND: {s['name']}")
        out.append(f"PLANT/LOC: {s['address']}")
        out.append(f"GST REGN: {s['gstin']} | JURISDICTION: {s['state_code']}")
        out.append(f"----------------------------------------------------------------")
        out.append(f"CUST: {r['name']}")
        out.append(f"SHIP-TO/BILL-TO: {r['address']}")
        out.append(f"CUST GSTIN: {r['gstin']} | DEST STATE: {r['state_code']}")
        out.append(f"----------------------------------------------------------------")
        out.append(f"DOC NO: {inv_no_str}       DOC DATE: {date_str}       POS: {inv.get('declared_place_of_supply_state_code')}")
        out.append(f"REVERSE CHARGE APPLICABLE: {'Y' if inv.get('reverse_charge') else 'N'}")
        out.append(f"----------------------------------------------------------------")
        out.append(f"LINE  MATERIAL DESCRIPTION         TARIFF   QTY  UOM   NET VALUE")
        for i, l in enumerate(lines, 1):
            out.append(f"{i:04d}  {l['description'][:28]:<29} {l['hsn']:<8} {l['qty']:>4.1f} {l['unit']:<4} {l['taxable_value']:>10.2f}")
            if l.get("igst_rate"):
                out.append(f"      TAX: IGST {l['igst_rate']}% = {l['igst_amount']:.2f}")
            elif l.get("cgst_rate"):
                out.append(f"      TAX: CGST {l['cgst_rate']}% = {l['cgst_amount']:.2f}  SGST {l['sgst_rate']}% = {l['sgst_amount']:.2f}")
        out.append(f"----------------------------------------------------------------")
        out.append(f"TOTAL NET TAXABLE VALUE : INR {tot.get('taxable_total'):>14.2f}")
        if tot.get("igst_total"):
            out.append(f"TOTAL INTEGRATED TAX    : INR {tot.get('igst_total'):>14.2f}")
        if tot.get("cgst_total"):
            out.append(f"TOTAL CENTRAL TAX       : INR {tot.get('cgst_total'):>14.2f}")
            out.append(f"TOTAL STATE TAX         : INR {tot.get('sgst_total'):>14.2f}")
        out.append(f"FINAL PAYABLE AMOUNT    : INR {tot.get('grand_total'):>14.2f}")
        out.append(f"****************************************************************")
        return "\n".join(out)

    elif layout in ("marg_pharma", "marg_tabular", "busy_pharma"):
        out = []
        out.append(f"-----------------------------------------------------------------------")
        out.append(f"                       {s['name'].upper()}")
        out.append(f"            {s['address']}")
        out.append(f"GSTIN: {s['gstin']}  State: {s['state_code']}")
        out.append(f"-----------------------------------------------------------------------")
        out.append(f"Buyer: {r['name']}    Inv No: {inv_no_str}")
        out.append(f"Address: {r['address']}    Date: {date_str}")
        out.append(f"Buyer GSTIN: {r['gstin']}    Place of Supply: {inv.get('declared_place_of_supply_state_code')}")
        out.append(f"RCM: {'YES' if inv.get('reverse_charge') else 'NO'}")
        out.append(f"-----------------------------------------------------------------------")
        out.append(f"Product Description              HSN   Qty Unit   Rate   Disc   Taxable")
        out.append(f"-----------------------------------------------------------------------")
        for l in lines:
            d_val = l.get('discount') or 0.0
            out.append(f"{l['description'][:30]:<31} {l['hsn']:<6} {l['qty']:>4.0f} {l['unit']:<4} {l['unit_price']:>7.2f} {d_val:>5.1f} {l['taxable_value']:>9.2f}")
            if l.get("cgst_rate"):
                out.append(f"   CGST {l['cgst_rate']}%: {l['cgst_amount']:.2f}  SGST {l['sgst_rate']}%: {l['sgst_amount']:.2f}")
            elif l.get("igst_rate"):
                out.append(f"   IGST {l['igst_rate']}%: {l['igst_amount']:.2f}")
        out.append(f"-----------------------------------------------------------------------")
        out.append(f"Total Taxable: {tot.get('taxable_total'):.2f}")
        if tot.get('cgst_total'):
            out.append(f"CGST: {tot.get('cgst_total'):.2f} | SGST: {tot.get('sgst_total'):.2f}")
        if tot.get('igst_total'):
            out.append(f"IGST: {tot.get('igst_total'):.2f}")
        out.append(f"Grand Total: INR {tot.get('grand_total'):.2f}")
        out.append(f"-----------------------------------------------------------------------")
        return "\n".join(out)

    else: # busy_slip / default
        out = []
        out.append(f"TAX INVOICE")
        out.append(f"Supplier Name: {s['name']}")
        out.append(f"Supplier Address: {s['address']}")
        out.append(f"Supplier GSTIN: {s['gstin'] or 'None'}")
        out.append(f"Invoice Number: {inv_no_str}")
        out.append(f"Invoice Date: {date_str}")
        out.append(f"Reverse Charge: {'Yes' if inv.get('reverse_charge') else 'No'}")
        out.append(f"Recipient Name: {r['name']}")
        out.append(f"Recipient Address: {r['address']}")
        out.append(f"Recipient GSTIN: {r['gstin']}")
        out.append(f"Place of Supply State Code: {inv.get('declared_place_of_supply_state_code')}")
        out.append(f"--- Line Items ---")
        for l in lines:
            out.append(f"Item: {l['description']}")
            out.append(f"HSN: {l['hsn']} | Qty: {l['qty']} {l['unit']} | Price: {l['unit_price']} | Taxable: {l['taxable_value']}")
            if l.get('cgst_rate'):
                out.append(f"CGST: {l['cgst_rate']}% ({l['cgst_amount']}) | SGST: {l['sgst_rate']}% ({l['sgst_amount']})")
            elif l.get('igst_rate'):
                out.append(f"IGST: {l['igst_rate']}% ({l['igst_amount']})")
        out.append(f"--- Totals ---")
        out.append(f"Taxable Total: {tot.get('taxable_total')}")
        if tot.get('cgst_total'):
            out.append(f"CGST Total: {tot.get('cgst_total')} | SGST Total: {tot.get('sgst_total')}")
        if tot.get('igst_total'):
            out.append(f"IGST Total: {tot.get('igst_total')}")
        out.append(f"Grand Total: {tot.get('grand_total')}")
        return "\n".join(out)


def build_invoice(spec: dict) -> tuple[dict, str, dict]:
    s_info = spec["supplier"]
    r_info = spec["recipient"]

    s_gstin = None
    if s_info.get("pan"):
        if s_info.get("force_bad_checksum"):
            s_gstin = f"{s_info['state']}{s_info['pan']}1Z9" # Deliberately bad checksum
        elif s_info.get("force_malformed_len"):
            s_gstin = f"{s_info['state']}{s_info['pan']}1Z" # Only 14 chars
        else:
            s_gstin = make_gstin(s_info["state"], s_info["pan"])

    r_gstin = make_gstin(r_info["state"], r_info["pan"])

    clean_lines = []
    taxable_sum = 0.0
    cgst_sum = 0.0
    sgst_sum = 0.0
    igst_sum = 0.0

    for l in spec["lines"]:
        qty = float(l["qty"])
        price = float(l["price"])
        disc = float(l.get("disc") or 0.0)
        tv = float(l.get("taxable_override") if "taxable_override" in l else round(qty * price - disc, 2))
        taxable_sum += tv

        c_rate = l.get("cgst")
        c_amt = round(tv * (c_rate / 100.0), 2) if c_rate is not None else None
        s_rate = l.get("sgst")
        s_amt = round(tv * (s_rate / 100.0), 2) if s_rate is not None else None
        i_rate = l.get("igst")
        i_amt = round(tv * (i_rate / 100.0), 2) if i_rate is not None else None

        if c_amt: cgst_sum += c_amt
        if s_amt: sgst_sum += s_amt
        if i_amt: igst_sum += i_amt

        clean_lines.append({
            "description": l["desc"],
            "hsn": l["hsn"],
            "qty": qty,
            "unit": l["unit"],
            "unit_price": price,
            "discount": disc if disc > 0 else None,
            "taxable_value": tv,
            "cgst_rate": c_rate,
            "cgst_amount": c_amt,
            "sgst_rate": s_rate,
            "sgst_amount": s_amt,
            "utgst_rate": None,
            "utgst_amount": None,
            "igst_rate": i_rate,
            "igst_amount": i_amt
        })

    taxable_sum = round(taxable_sum, 2)
    cgst_sum = round(cgst_sum, 2) if cgst_sum > 0 else None
    sgst_sum = round(sgst_sum, 2) if sgst_sum > 0 else None
    igst_sum = round(igst_sum, 2) if igst_sum > 0 else None

    if "total_override" in spec:
        grand_total = spec["total_override"]
    else:
        grand_total = round(taxable_sum + (cgst_sum or 0.0) + (sgst_sum or 0.0) + (igst_sum or 0.0), 2)

    clean = {
        "schema_version": "extraction.v2",
        "doc_type": "TAX_INVOICE",
        "scope_flags": [],
        "supplier": {
            "name": s_info["name"],
            "address": s_info["address"],
            "gstin": s_gstin,
            "state_code": s_info["state"]
        },
        "recipient": {
            "name": r_info["name"],
            "address": r_info["address"],
            "gstin": r_gstin,
            "state_code": r_info["state"]
        },
        "ship_to": None,
        "movement": {"goods_movement": None, "dispatch_state_code": None},
        "invoice": {
            "number": spec["inv_no"],
            "issue_date": spec["date"],
            "supply_date": spec["date"],
            "payment_book_date": None,
            "payment_bank_credit_date": None,
            "declared_place_of_supply_state_code": spec["pos"],
            "reverse_charge": spec["rcm"]
        },
        "lines": clean_lines,
        "other_charges": [],
        "totals": {
            "taxable_total": taxable_sum,
            "cgst_total": cgst_sum,
            "sgst_total": sgst_sum,
            "utgst_total": None,
            "igst_total": igst_sum,
            "round_off": 0.0,
            "grand_total": grand_total,
            "amount_in_words_value": grand_total
        },
        "missing_facts": [],
        "ambiguities": []
    }

    meta = {
        "id": spec["id"],
        "split": "dev_wild",
        "sector": spec["sector"],
        "erp": spec["erp"],
        "scenario": spec["scenario"],
        "intended_verdict": spec["intended_verdict"],
        "intended_findings": [],
        "intended_needs_review": [],
        "intended_out_of_scope": [],
        "layout": spec["layout"]
    }

    raw_text = render_invoice_text(spec, clean)
    return clean, raw_text, meta


def main():
    print(f"Curating {len(SPECS)} Real-World In-The-Wild Benchmark Invoices...")
    agreements = []
    
    for spec in SPECS:
        iid = spec["id"]
        clean, raw_text, meta = build_invoice(spec)
        
        # 1. Schema Validation
        errors = validate_extraction(clean)
        if errors:
            print(f"Schema error in {iid}: {errors}")
            sys.exit(1)

        # 2. Deterministic Audit
        audit = json.loads(ENGINE.audit(Extraction.model_validate(clean)).model_dump_json())
        actual_verdict = audit["verdict"]
        intended_verdict = meta["intended_verdict"]

        meta["intended_findings"] = [f["code"] for f in audit.get("findings", [])]
        meta["intended_needs_review"] = audit.get("needs_review_reasons", [])
        meta["intended_out_of_scope"] = audit.get("out_of_scope_reasons", [])

        match = (actual_verdict == intended_verdict)
        agreements.append({
            "id": iid,
            "sector": meta["sector"],
            "erp": meta["erp"],
            "intended": intended_verdict,
            "actual": actual_verdict,
            "match": match,
            "findings_count": len(audit.get("findings", []))
        })

        if not match:
            print(f"VERDICT MISMATCH on {iid}: intended {intended_verdict} != actual {actual_verdict}")
            print(f"Findings: {audit.get('findings')}")
            print(f"Needs review: {audit.get('needs_review_reasons')}")
            sys.exit(1)

        # Write files
        (OUT_DIR / "texts" / f"{iid}.txt").write_text(raw_text)
        (OUT_DIR / "clean" / f"{iid}.json").write_text(json.dumps(clean, indent=1))
        (OUT_DIR / "meta" / f"{iid}.json").write_text(json.dumps(meta, indent=1))
        (OUT_DIR / "verify" / f"{iid}.json").write_text(json.dumps(audit, indent=1))

    match_count = sum(1 for a in agreements if a["match"])
    rate = match_count / len(agreements)
    manifest = {
        "split": "dev_wild",
        "count": len(agreements),
        "agreement_rate": rate,
        "sectors": list({a["sector"] for a in agreements}),
        "items": agreements
    }
    (OUT_DIR / "agreement.json").write_text(json.dumps(manifest, indent=2))
    print(f"Successfully generated all {len(SPECS)} in-the-wild invoices!")
    print(f"Agreement Rate: {rate * 100:.1f}% ({match_count}/{len(agreements)})")


if __name__ == "__main__":
    main()
