from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator

class SalaryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ctc_lpa: Decimal = Field(gt=0, le=Decimal("1000"), description="Annual CTC in lakh rupees")
    basic_percent: Decimal = Field(default=Decimal("40"), ge=Decimal("10"), le=Decimal("70"))
    state: str = Field(default="Karnataka", min_length=2, max_length=40)
    city: str = Field(default="Bengaluru", min_length=2, max_length=60)
    pf_mode: str = Field(default="basic", pattern="^(basic|capped|none)$")
    include_gratuity: bool = True
    standard_deduction: bool = True
    tax_regime: str = Field(default="new", pattern="^new$")

    @field_validator("ctc_lpa", "basic_percent")
    @classmethod
    def positive_decimal(cls, value):
        return value
