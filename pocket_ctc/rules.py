from pathlib import Path
from decimal import Decimal
import yaml

DEFAULT_RULES = Path(__file__).resolve().parent.parent / "config" / "rules.yaml"

def load_rules(path=None):
    rules_path = Path(path) if path else DEFAULT_RULES
    with rules_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict) or "tax" not in data or "states" not in data:
        raise ValueError("Rules file must contain 'tax' and 'states' sections")
    return data

def D(value):
    return Decimal(str(value))
