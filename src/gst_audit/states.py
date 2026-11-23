"""GST state/UT codes (first two digits of GSTIN).

Source: GST state code list as used in GSTIN and e-invoice schema (GSTN). Secondary-verified;
UT classification from the Constitution (UTs with/without legislature) - see docs/RULE_SOURCES.md.
UTGST applies only in UTs *without* legislature (UTGST Act s.1(2)); Delhi, Puducherry and
Jammu & Kashmir levy SGST.
"""

STATES: dict[str, str] = {
    "01": "Jammu and Kashmir", "02": "Himachal Pradesh", "03": "Punjab", "04": "Chandigarh",
    "05": "Uttarakhand", "06": "Haryana", "07": "Delhi", "08": "Rajasthan", "09": "Uttar Pradesh",
    "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh", "13": "Nagaland", "14": "Manipur",
    "15": "Mizoram", "16": "Tripura", "17": "Meghalaya", "18": "Assam", "19": "West Bengal",
    "20": "Jharkhand", "21": "Odisha", "22": "Chhattisgarh", "23": "Madhya Pradesh", "24": "Gujarat",
    "26": "Dadra and Nagar Haveli and Daman and Diu", "27": "Maharashtra", "29": "Karnataka",
    "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu", "34": "Puducherry",
    "35": "Andaman and Nicobar Islands", "36": "Telangana", "37": "Andhra Pradesh", "38": "Ladakh",
}

# UTs without legislature -> UTGST instead of SGST
UTGST_CODES = {"04", "26", "31", "35", "38"}

NAME_TO_CODE = {v.lower(): k for k, v in STATES.items()}


def is_valid_state(code: str | None) -> bool:
    return code in STATES


def uses_utgst(code: str) -> bool:
    return code in UTGST_CODES
