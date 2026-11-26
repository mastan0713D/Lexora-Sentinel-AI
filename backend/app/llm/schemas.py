from pydantic import BaseModel, Field
from typing import Literal


class ContractClauseAnalysis(BaseModel):
    category: Literal[
        "payment",
        "termination",
        "renewal",
        "confidentiality",
        "liability",
        "governing_law",
        "dispute_resolution",
        "notice_period",
        "service_level_agreement",
        "other",
    ]

    responsible_party: str | None = None
    beneficiary: str | None = None

    amount: float | None = None
    currency: str | None = None

    period: str | None = None
    triggering_event: str | None = None

    explanation: str = Field(
        description="Short explanation based only on the supplied clause."
    )

    uncertainty: bool = True
