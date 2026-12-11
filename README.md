# Pocket CTC 2.0 🇮🇳

A Pan-India CTC-to-monthly-in-hand salary estimator built with **Python, FastAPI, HTML, CSS, JavaScript, YAML, Decimal and Chart.js**.

## Features

- Prominent city selection across major Indian employment hubs.
- All 28 states and 8 Union Territories represented in the state selector.
- Responsive desktop and mobile dashboard.
- CTC in LPA, basic-salary percentage and PF configuration.
- Employer PF and gratuity treatment inside CTC.
- New-regime slab tax engine with Section 87A rebate, marginal relief, surcharge, surcharge marginal relief and 4% cess.
- State-specific professional-tax configuration.
- Annual and monthly salary breakdowns.
- Interactive doughnut and bar charts.
- FastAPI JSON API, validation and health endpoint.
- Decimal arithmetic, YAML-driven rules and pytest tests.

## Important accuracy note

This is an **estimation tool**, not payroll or tax-return software. The tax rules file is explicitly configured for FY 2026–27 using the new-regime slab schedule and rebate structure represented in the project configuration. Verify the applicable Finance Act, CBDT notifications and payroll circulars before relying on a result. Tax treatment may depend on the assessment year, salary components, perquisites, deductions, exemptions, residency and other income.

Professional tax is not levied in every state/UT. In this release, the encoded monthly schedules are provided for Karnataka and Maharashtra, with a ₹2,500 annual estimate at the configured threshold. Other states/UTs are selectable but default to **₹0** until their current statutory schedules are verified and added. Do not interpret a zero default as a legal conclusion that no professional tax applies.

The default PF model is a simplified salary-structure estimate. It uses 12% of the selected PF wage base; capped mode applies the configured ₹15,000 monthly wage ceiling (annualised to ₹1,80,000). Actual EPF applicability, wage definition, employer policy and contribution ceiling can differ. Gratuity is estimated at 4.81% of basic when enabled. The calculator does not model every allowance, bonus, variable-pay, exemption or employer benefit.

## Quick start (Windows)

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
uvicorn pocket_ctc.api:app --reload
```

Open http://127.0.0.1:8000

## macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn pocket_ctc.api:app --reload
```

## API

### `GET /api/metadata`

Returns financial year, supported states/UTs and configured cities.

### `POST /api/calculate`

Example request:

```json
{
  "ctc_lpa": 12,
  "basic_percent": 40,
  "state": "Karnataka",
  "city": "Bengaluru",
  "pf_mode": "basic",
  "include_gratuity": true,
  "standard_deduction": true,
  "tax_regime": "new"
}
```

### `GET /health`

Returns application health and version.

## Run tests

```bash
pytest -q
```

## Project structure

```text
pocket-ctc-2.0/
├── config/
│   └── rules.yaml
├── pocket_ctc/
│   ├── __init__.py
│   ├── api.py
│   ├── calculator.py
│   ├── models.py
│   └── rules.py
├── static/
│   ├── app.js
│   ├── index.html
│   └── style.css
├── tests/
│   └── test_calculator.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## License

MIT — add or replace the license before public distribution if you need a different licensing model.
