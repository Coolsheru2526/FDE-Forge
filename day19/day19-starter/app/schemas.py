"""The output contract for every answer the model gives. Given: do not edit.

Pydantic checks the model's JSON for us. If a field is missing or has
the wrong type, GroundedAnswer.model_validate_json(text) raises ValidationError.
In C terms: this is a struct, plus a parser that refuses bad input.
"""
from pydantic import BaseModel, Field

REFUSAL = "I can't answer that from the store documents."


class GroundedAnswer(BaseModel):
    answer: str = Field(description="Short answer. After each fact, its source label, like [promo_rules.md > Daily Promo]")
    citations: list[str] = Field(description="Every source label used, e.g. ['promo_rules.md > Daily Promo']")
    refused: bool = Field(description="True if the 3 paragraphs cannot answer the question")
    quotes: list[str] = Field(default=[], description="Optional. Exact sentences copied from the paragraphs (quote-first prompts)")
