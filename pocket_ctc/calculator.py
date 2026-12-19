from decimal import Decimal, ROUND_HALF_UP
from .rules import load_rules, D

ZERO = Decimal("0")
RUPEE = Decimal("1")

def money(value):
    return Decimal(value).quantize(RUPEE, rounding=ROUND_HALF_UP)

def _slab_tax(income, slabs):
    tax = ZERO
    lower = ZERO
    for slab in slabs:
        upper = None if slab.get("up_to") is None else D(slab["up_to"])
        rate = D(slab["rate"])
        taxable = max(ZERO, income - lower) if upper is None else max(ZERO, min(income, upper) - lower)
        tax += taxable * rate
        if upper is None or income <= upper:
            break
        lower = upper
    return tax

def _surcharge_and_relief(tax, income, config):
    bands = config.get("surcharge", [])
    chosen = None
    for band in bands:
        threshold = D(band["threshold"])
        if income > threshold:
            chosen = band
    if not chosen:
        return tax, ZERO
    threshold = D(chosen["threshold"])
    rate = D(chosen["rate"])
    surcharge = tax * rate
    # Marginal relief caps tax + surcharge at tax at threshold + excess income.
    base_at_threshold = _slab_tax(threshold, config["slabs"])
    prev_rate = ZERO
    for band in bands:
        if D(band["threshold"]) < threshold:
            prev_rate = D(band["rate"])
    base_at_threshold *= (Decimal("1") + prev_rate)
    excess_cap = base_at_threshold + (income - threshold)
    raw_total = tax + surcharge
    if raw_total > excess_cap:
        surcharge = max(ZERO, excess_cap - tax)
    return tax, surcharge

def income_tax(taxable_income, rules=None):
    rules = rules or load_rules()
    cfg = rules["tax"]
    income = max(ZERO, D(taxable_income))
    tax = _slab_tax(income, cfg["slabs"])
    rebate_limit = D(cfg["rebate"]["income_limit"])
    rebate_max = D(cfg["rebate"]["maximum"])
    if income <= rebate_limit:
        tax = max(ZERO, tax - min(tax, rebate_max))
    elif cfg["rebate"].get("marginal_relief", True):
        tax = min(tax, max(ZERO, income - rebate_limit))
    tax, surcharge = _surcharge_and_relief(tax, income, cfg)
    cess = (tax + surcharge) * D(cfg["cess_rate"])
    return {
        "basic_tax": money(tax),
        "surcharge": money(surcharge),
        "cess": money(cess),
        "total_tax": money(tax + surcharge + cess),
    }

def professional_tax(monthly_gross, state, rules=None):
    rules = rules or load_rules()
    state_key = state.strip().casefold()
    state_data = next((v for k, v in rules["states"].items() if k.casefold() == state_key), None)
    if state_data is None:
        raise ValueError(f"Unsupported state/UT: {state}")
    amount = ZERO
    for band in state_data.get("professional_tax", []):
        minimum = D(band.get("monthly_from", 0))
        maximum = None if band.get("monthly_to") is None else D(band["monthly_to"])
        if monthly_gross >= minimum and (maximum is None or monthly_gross <= maximum):
            amount = D(band["monthly_amount"])
    return money(amount)

def calculate(payload, rules=None):
    rules = rules or load_rules()
    ctc = D(payload.ctc_lpa if hasattr(payload, "ctc_lpa") else payload["ctc_lpa"]) * D("100000")
    basic_pct = D(payload.basic_percent if hasattr(payload, "basic_percent") else payload.get("basic_percent", 40)) / D("100")
    state = payload.state if hasattr(payload, "state") else payload.get("state", "Karnataka")
    pf_mode = payload.pf_mode if hasattr(payload, "pf_mode") else payload.get("pf_mode", "basic")
    include_gratuity = payload.include_gratuity if hasattr(payload, "include_gratuity") else payload.get("include_gratuity", True)
    use_standard = payload.standard_deduction if hasattr(payload, "standard_deduction") else payload.get("standard_deduction", True)
    basic = ctc * basic_pct
    pf_base = min(basic, D(rules["salary"]["pf_wage_cap"]) * D("12")) if pf_mode == "capped" else basic
    employer_pf = pf_base * D(rules["salary"]["pf_rate"]) if pf_mode != "none" else ZERO
    employee_pf = employer_pf
    gratuity = basic * D(rules["salary"]["gratuity_rate"]) if include_gratuity else ZERO
    gross_annual = max(ZERO, ctc - employer_pf - gratuity)
    standard = D(rules["tax"]["standard_deduction"]) if use_standard else ZERO
    taxable = max(ZERO, gross_annual - standard)
    tax = income_tax(taxable, rules)
    monthly_gross = gross_annual / D("12")
    pt_monthly = professional_tax(monthly_gross, state, rules)
    state_cfg = next((v for k, v in rules["states"].items() if k.casefold() == str(state).casefold()), {})
    annual_threshold = state_cfg.get("annual_threshold_monthly")
    annual_pt = D(state_cfg.get("annual_amount", pt_monthly * D("12")))
    if annual_threshold is not None and monthly_gross < D(annual_threshold):
        annual_pt = ZERO
    else:
        annual_pt = max(ZERO, annual_pt)
    pt_monthly = annual_pt / D("12")
    annual_take_home = gross_annual - employee_pf - annual_pt - tax["total_tax"]
    monthly_take_home = annual_take_home / D("12")
    return {
        "currency": "INR",
        "ctc_annual": money(ctc),
        "basic_annual": money(basic),
        "gross_salary_annual": money(gross_annual),
        "employer_pf_annual": money(employer_pf),
        "employee_pf_annual": money(employee_pf),
        "gratuity_annual": money(gratuity),
        "standard_deduction": money(standard),
        "taxable_income": money(taxable),
        "income_tax": tax,
        "professional_tax_monthly": money(pt_monthly),
        "professional_tax_annual": money(annual_pt),
        "annual_take_home": money(annual_take_home),
        "monthly_take_home": money(monthly_take_home),
        "monthly_gross": money(monthly_gross),
        "monthly_employee_pf": money(employee_pf / D("12")),
        "monthly_income_tax": money(tax["total_tax"] / D("12")),
        "monthly_deductions": money((employee_pf + annual_pt + tax["total_tax"]) / D("12")),
        "assumptions": {
            "tax_regime": "new",
            "financial_year": rules["tax"]["financial_year"],
            "pf_mode": pf_mode,
            "basic_percent": str(D(payload.basic_percent if hasattr(payload, "basic_percent") else payload.get("basic_percent", 40))),
            "professional_tax_state": state,
        },
    }
