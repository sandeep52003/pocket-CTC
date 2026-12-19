from decimal import Decimal
import pytest
from pocket_ctc.calculator import income_tax, professional_tax, calculate
from pocket_ctc.rules import load_rules

RULES = load_rules()

@pytest.mark.parametrize("income,expected", [
    (0, 0), (400000, 0), (800000, 20000), (1200000, 60000),
    (1600000, 120000), (2000000, 200000), (2400000, 300000),
])
def test_slab_tax_before_rebate_effect(income, expected):
    result = income_tax(income, RULES)
    # Rebate applies through ₹12 lakh; all other cases match slab tax.
    if income <= 1200000:
        assert result["total_tax"] == 0
    else:
        assert result["basic_tax"] == Decimal(expected)

def test_rebate_marginal_relief_near_limit():
    a = income_tax(1200000, RULES)
    b = income_tax(1200100, RULES)
    assert a["total_tax"] == 0
    assert b["total_tax"] <= Decimal("104")

def test_karnataka_professional_tax():
    assert professional_tax(24999, "Karnataka", RULES) == 0
    assert professional_tax(25000, "Karnataka", RULES) == 200

def test_maharashtra_professional_tax():
    assert professional_tax(9000, "Maharashtra", RULES) == 175
    assert professional_tax(12000, "Maharashtra", RULES) == 200

def test_all_states_are_present():
    assert len(RULES["states"]) >= 36
    assert "Karnataka" in RULES["states"]

def test_pf_capped_mode_uses_annualised_wage_ceiling():
    result = calculate({"ctc_lpa": 20, "basic_percent": 50, "state": "Karnataka",
                        "pf_mode": "capped", "include_gratuity": False,
                        "standard_deduction": True}, RULES)
    assert result["employer_pf_annual"] == Decimal("21600")

def test_karnataka_annual_professional_tax_is_zero_below_threshold():
    result = calculate({"ctc_lpa": 2.8, "basic_percent": 40, "state": "Karnataka",
                        "pf_mode": "none", "include_gratuity": False,
                        "standard_deduction": False}, RULES)
    assert result["professional_tax_annual"] == Decimal("0")


def test_karnataka_annual_professional_tax_is_2500():
    result = calculate({"ctc_lpa": 12, "basic_percent": 40, "state": "Karnataka",
                        "pf_mode": "none", "include_gratuity": False,
                        "standard_deduction": True}, RULES)
    assert result["professional_tax_annual"] == Decimal("2500")

def test_maharashtra_annual_professional_tax_is_zero_below_threshold():
    result = calculate({"ctc_lpa": 1.0, "basic_percent": 40, "state": "Maharashtra",
                        "pf_mode": "none", "include_gratuity": False,
                        "standard_deduction": False}, RULES)
    assert result["professional_tax_annual"] == Decimal("0")


def test_high_income_surcharge_is_applied():
    result = income_tax(6000000, RULES)
    assert result["surcharge"] > 0
    assert result["cess"] > 0

def test_calculation_returns_positive_monthly_takehome():
    result = calculate({"ctc_lpa": 12, "basic_percent": 40, "state": "Karnataka",
                        "pf_mode": "basic", "include_gratuity": True,
                        "standard_deduction": True}, RULES)
    assert result["monthly_take_home"] > 0
    assert result["ctc_annual"] == Decimal("1200000")

def test_unknown_state_fails_loudly():
    with pytest.raises(ValueError):
        professional_tax(50000, "Atlantis", RULES)
