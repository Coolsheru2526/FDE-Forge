"""Day 10: the shapes of every request and response of the store API.

Pydantic checks each request before our code runs, and each response before it leaves.
FastAPI also uses these classes to draw the Swagger page at /docs.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.validate_input import MAX_QUESTION_CHARS


class HealthOut(BaseModel):
    """Given. The reply of GET /health."""
    status: str = Field(examples=["ok"])
    stores: int = Field(description="Number of stores in the data", examples=[62])
    rows: int = Field(description="Open store-days in the data", examples=[48115])


class StoreKpisOut(BaseModel):
    """Given. The reply of GET /store/{store_id}/kpis."""
    store: int = Field(examples=[1])
    start: str = Field(description="First day, YYYY-MM-DD", examples=["2015-01-01"])
    end: str = Field(description="Last day, YYYY-MM-DD", examples=["2015-07-31"])
    sales_per_day: int = Field(description="Average sales per open day, EUR", examples=[4527])
    customers_per_day: int = Field(examples=[531])
    sales_per_customer: float = Field(description="EUR", examples=[8.52])
    store_days: int = Field(description="Open days in the dates asked", examples=[175])
    change_vs_last_year: float | None = Field(
        description="% change in sales per day, last month asked vs same month a year before. null if no data",
        examples=[-1.1])


# ---------- Challenge B ----------

class AskIn(BaseModel):
    """B1. The body of POST /ask.

    Fields:
      question  text, required
      store_id  whole number, optional (default None)
    Give each field a description and an example, so Swagger shows them.

    Challenge 2 (V1) adds these rules:
      - question: strip spaces at both ends, then 3 to MAX_QUESTION_CHARS characters,
        and no control characters (any character with ord() below 32). Same rules as Day 7 QuestionIn.
      - store_id: if given, 1 to 1115.
      - Any field not listed here (for example a misspelt "qustion") is an error, not ignored.
    """
    model_config = ConfigDict(extra="forbid")

    question: str = Field(description="The manager's question, in plain words",
                          examples=["Can I put on a promotion on a bank holiday?"])
    store_id: int | None = Field(default=None, ge=1, le=1115,
                                 description="Optional. The manager's store", examples=[1])

    @field_validator("question")
    @classmethod
    def check_question(cls, value: str) -> str:
        value = value.strip()
        if not 3 <= len(value) <= MAX_QUESTION_CHARS:
            raise ValueError(f"question must be 3 to {MAX_QUESTION_CHARS} characters")
        if any(ord(ch) < 32 for ch in value):
            raise ValueError("question has control characters")
        return value


class AskOut(BaseModel):
    """B1. The reply of POST /ask.

    Fields:
      answer    text: the answer, or the refusal or offline note
      refused   true or false
      sources   list of text: the source labels, empty when refused
    Give each field a description and an example, so Swagger shows them.
    """
    answer: str = Field(description="The answer, with a source label after each fact",
                        examples=["No, not unless the regional manager approves it in writing "
                                  "[promo_rules.md > Holidays and promotions]."])
    refused: bool = Field(description="True if the store documents cannot answer it", examples=[False])
    sources: list[str] = Field(description="Source labels used. Empty when refused",
                               examples=[["promo_rules.md > Holidays and promotions"]])


# ---------- Day 11: written by the mobile team last night ----------

class StoreDay(BaseModel):
    """One open day of one store."""
    date: str = Field(description="YYYY-MM-DD", examples=["2015-07-01"])
    sales: int = Field(description="EUR", examples=[5263])
    customers: int = Field(examples=[555])
    promo: int = Field(description="1 if a daily promo ran that day, else 0", examples=[1])


class StoreDaysOut(BaseModel):
    """The reply of GET /store/{store_id}/days."""
    store: int = Field(examples=[1])
    start: str = Field(description="First day, YYYY-MM-DD", examples=["2015-07-01"])
    end: str = Field(description="Last day, YYYY-MM-DD", examples=["2015-07-07"])
    promo: int | None = Field(description="The promo filter asked for, or null for all days", examples=[None])
    count: int = Field(description="Number of days in the list", examples=[6])
    days: list[StoreDay] = Field(description="Open days only, oldest first. Closed days are not listed.")


# ---------- Day 12: integration ----------

class AskTraceOut(BaseModel):
    """Given. The reply of POST /ask/trace: the answer, and what happened on the way."""
    answer: str = Field(description="The answer, or the refusal", examples=["I can't answer that from the store documents."])
    refused: bool = Field(description="True if the API refused", examples=[True])
    sources: list[str] = Field(description="Source labels used. Empty when refused", examples=[[]])
    top_score: float = Field(description="Search score of the best paragraph, 0 to 1", examples=[0.187])
    paragraphs: list[str] = Field(description="Labels of the 3 paragraphs search found",
                                  examples=[["promo_rules.md > Promo2"]])
    model_called: bool = Field(description="False if the gate refused before the model, or replay had no reply",
                               examples=[False])


class PartOut(BaseModel):
    """Given. One part of the flow."""
    ok: bool = Field(examples=[True])
    detail: str = Field(examples=["40 paragraphs"])


class PartsOut(BaseModel):
    """Given. The reply of GET /health/parts."""
    status: str = Field(description="ok if every part is ok, else degraded", examples=["ok"])
    parts: dict[str, PartOut] = Field(description="data, search, prompt, model, keys")
