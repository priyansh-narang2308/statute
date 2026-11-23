"""Invalid structured data is rejected; ambiguity/missing facts abstain instead of guessing."""
import pytest
from pydantic import ValidationError

from gst_audit.models import Extraction
from gst_audit.schema import validate_extraction
from conftest import audit, codes, make_ext


def test_valid_extraction_has_no_schema_errors():
    assert validate_extraction(make_ext()) == []


@pytest.mark.parametrize("mutate", [
    lambda x: x.update(totals="n/a"),
    lambda x: x.update(extra_field=1),
    lambda x: x.update(doc_type="INVOICE"),
    lambda x: x["lines"][0].update(qty="ten"),
    lambda x: x["invoice"].update(reverse_charge="maybe"),
    lambda x: x.update(scope_flags=["NOT_A_FLAG"]),
    lambda x: x.update(schema_version="extraction.v1"),
])
def test_invalid_structures_rejected(mutate):
    x = make_ext()
    mutate(x)
    assert validate_extraction(x)
    with pytest.raises(ValidationError):
        Extraction.model_validate(x)


def test_ambiguous_ship_to_without_state_abstains():
    x = make_ext("27", "29")
    x["recipient"]["gstin"] = None
    x["recipient"]["state_code"] = None
    x["ship_to"] = {"name": "Other Site", "address": "somewhere", "gstin": None, "state_code": None}
    a = audit(x)
    assert "PLACE_OF_SUPPLY_UNDETERMINED" in a.needs_review_reasons
    assert "WRONG_TAX_TYPE" not in codes(a)  # never guess a tax type when PoS is unknown


def test_bank_proviso_unresolved_abstains():
    x = make_ext(issue="2026-10-29", supply="2026-11-03", book="2026-10-30", bank="2026-11-09",
                 lines=[__import__("conftest").line(hsn="4012", desc="Retreaded Tractor Tyre", qty=1, price=12000.0, rate=18.0)])
    a = audit(x)
    assert a.verdict.value == "NEEDS_REVIEW" and "BANK_CREDIT_PROVISO_UNRESOLVED" in a.needs_review_reasons
