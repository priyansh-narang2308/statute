"""Typed models for GST-Audit v2 (extraction facts in, audit out).

The pydantic models are the single source of truth; the JSON Schemas in
`docs/schemas/` are generated from them (`python -m gst_audit.schema --write`).
"""
from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

DATE_RE = r"^\d{4}-\d{2}-\d{2}$"
STATE_RE = r"^\d{2}$"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------- extraction.v2
class DocType(str, Enum):
    TAX_INVOICE = "TAX_INVOICE"
    BILL_OF_SUPPLY = "BILL_OF_SUPPLY"
    CREDIT_NOTE = "CREDIT_NOTE"
    DEBIT_NOTE = "DEBIT_NOTE"
    OTHER = "OTHER"


class ScopeFlag(str, Enum):
    SERVICES_PRESENT = "SERVICES_PRESENT"
    EXPORT = "EXPORT"
    IMPORT = "IMPORT"
    SEZ = "SEZ"
    REVERSE_CHARGE_YES = "REVERSE_CHARGE_YES"
    B2C = "B2C"
    MARGIN_SCHEME = "MARGIN_SCHEME"
    CESS_PRESENT = "CESS_PRESENT"
    E_INVOICE_IRN = "E_INVOICE_IRN"


class MissingFact(str, Enum):
    SUPPLIER_GSTIN = "SUPPLIER_GSTIN"
    RECIPIENT_GSTIN = "RECIPIENT_GSTIN"
    INVOICE_NUMBER = "INVOICE_NUMBER"
    ISSUE_DATE = "ISSUE_DATE"
    SUPPLY_DATE = "SUPPLY_DATE"
    PAYMENT_DATE = "PAYMENT_DATE"
    HSN = "HSN"
    TAX_RATE = "TAX_RATE"
    REVERSE_CHARGE_FLAG = "REVERSE_CHARGE_FLAG"
    PLACE_OF_SUPPLY = "PLACE_OF_SUPPLY"


class AmbiguityKind(str, Enum):
    MULTIPLE_CANDIDATES = "MULTIPLE_CANDIDATES"
    ILLEGIBLE = "ILLEGIBLE"
    CONFLICTING_VALUES = "CONFLICTING_VALUES"


class Party(Strict):
    name: Optional[str] = None
    address: Optional[str] = None
    gstin: Optional[str] = None
    state_code: Optional[str] = Field(None, pattern=STATE_RE)


class InvoiceHeader(Strict):
    number: Optional[str] = None
    issue_date: Optional[str] = Field(None, pattern=DATE_RE)
    supply_date: Optional[str] = Field(None, pattern=DATE_RE, description="Date goods were removed/made available, if stated")
    payment_book_date: Optional[str] = Field(None, pattern=DATE_RE, description="Date payment entered in supplier's books, if stated")
    payment_bank_credit_date: Optional[str] = Field(None, pattern=DATE_RE, description="Date payment credited to supplier's bank, if stated")
    declared_place_of_supply_state_code: Optional[str] = Field(None, pattern=STATE_RE)
    reverse_charge: Optional[bool] = Field(None, description="None = the invoice does not state it")


class Movement(Strict):
    goods_movement: Optional[bool] = Field(None, description="True if goods move to the recipient; None if not stated")
    dispatch_state_code: Optional[str] = Field(None, pattern=STATE_RE, description="State goods are dispatched from, if stated")


class Line(Strict):
    description: Optional[str] = None
    hsn: Optional[str] = None
    qty: Optional[float] = None
    unit: Optional[str] = None
    unit_price: Optional[float] = None
    discount: Optional[float] = None
    taxable_value: Optional[float] = None
    cgst_rate: Optional[float] = None
    cgst_amount: Optional[float] = None
    sgst_rate: Optional[float] = None
    sgst_amount: Optional[float] = None
    utgst_rate: Optional[float] = None
    utgst_amount: Optional[float] = None
    igst_rate: Optional[float] = None
    igst_amount: Optional[float] = None


class Charge(Strict):
    label: Optional[str] = None
    amount: Optional[float] = None


class Totals(Strict):
    taxable_total: Optional[float] = None
    cgst_total: Optional[float] = None
    sgst_total: Optional[float] = None
    utgst_total: Optional[float] = None
    igst_total: Optional[float] = None
    round_off: Optional[float] = None
    grand_total: Optional[float] = None
    amount_in_words_value: Optional[float] = None


class Ambiguity(Strict):
    field: str = Field(..., max_length=64)
    kind: AmbiguityKind


class Extraction(Strict):
    schema_version: str = Field("extraction.v2", pattern=r"^extraction\.v2$")
    doc_type: DocType = DocType.TAX_INVOICE
    scope_flags: list[ScopeFlag] = Field(default_factory=list)
    supplier: Party = Field(default_factory=Party)
    recipient: Party = Field(default_factory=Party, description="Bill-to party")
    ship_to: Optional[Party] = Field(None, description="Only if a separate ship-to / delivery party or address is printed")
    movement: Movement = Field(default_factory=Movement)
    invoice: InvoiceHeader = Field(default_factory=InvoiceHeader)
    lines: list[Line] = Field(default_factory=list)
    other_charges: list[Charge] = Field(default_factory=list)
    totals: Totals = Field(default_factory=Totals)
    missing_facts: list[MissingFact] = Field(default_factory=list)
    ambiguities: list[Ambiguity] = Field(default_factory=list)


# ---------------------------------------------------------------- audit_output.v2
class Verdict(str, Enum):
    PASS_CHECKED_SUBSET = "PASS_CHECKED_SUBSET"
    ISSUES_FOUND = "ISSUES_FOUND"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class Severity(str, Enum):
    ERROR = "ERROR"
    WARN = "WARN"
    INFO = "INFO"


class TaxType(str, Enum):
    INTRA_CGST_SGST = "INTRA_CGST_SGST"
    INTRA_CGST_UTGST = "INTRA_CGST_UTGST"
    INTER_IGST = "INTER_IGST"
    UNDETERMINED = "UNDETERMINED"


class Finding(Strict):
    code: str
    severity: Severity
    line_index: Optional[int] = None
    field: str
    expected: Optional[str] = None
    found: Optional[str] = None
    rule_ref: str


class PlaceOfSupply(Strict):
    state_code: Optional[str] = None
    basis: str
    declared: Optional[str] = None


class TimeOfSupply(Strict):
    rule_applied: str
    rate_version_dates: list[str] = Field(default_factory=list)


class Audit(Strict):
    schema_version: str = "audit_output.v2"
    engine_version: str
    rules_version: str
    verdict: Verdict
    tax_type: TaxType = TaxType.UNDETERMINED
    place_of_supply: Optional[PlaceOfSupply] = None
    time_of_supply: Optional[TimeOfSupply] = None
    findings: list[Finding] = Field(default_factory=list)
    needs_review_reasons: list[str] = Field(default_factory=list)
    out_of_scope_reasons: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    unassessed_particulars: list[str] = Field(default_factory=list)
