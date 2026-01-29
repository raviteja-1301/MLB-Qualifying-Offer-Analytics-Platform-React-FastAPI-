from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class SalaryEntry(BaseModel):
    name: str = Field(min_length=1)
    salary: int = Field(ge=1)
    salary_raw: str
    year: str = ""
    level: str = ""


class SalaryHistogramBin(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(ge=0)
    count: int = Field(ge=0)


class SalaryHistogram(BaseModel):
    bin_count: int = Field(ge=1, le=100)
    min_salary: int = Field(ge=0)
    max_salary: int = Field(ge=0)
    bins: list[SalaryHistogramBin]


class QualifyingOfferResponse(BaseModel):
    source_url: str
    fetched_at: datetime
    entry_count: int = Field(ge=0)
    invalid_count: int = Field(ge=0)
    top_n: int = Field(ge=1)
    offer_sample_size: int = Field(ge=0)
    qualifying_offer: Optional[float]
    highest: Optional[SalaryEntry]
    top_ten: list[SalaryEntry]
    histogram: Optional[SalaryHistogram]


class ErrorResponse(BaseModel):
    detail: str
    code: Literal["FETCH_FAILED", "PARSE_FAILED", "NO_SALARIES"]
