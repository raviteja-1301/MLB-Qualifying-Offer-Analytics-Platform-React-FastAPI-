from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

import httpx
from bs4 import BeautifulSoup

from .config import DATA_URL, HTTP_TIMEOUT_S
from .models import (
    QualifyingOfferResponse,
    SalaryEntry,
    SalaryHistogram,
    SalaryHistogramBin,
)


_NON_DIGIT_RE = re.compile(r"[^0-9]")


def parse_salary(raw_value: Optional[str]) -> Optional[int]:
    if not raw_value:
        return None
    normalized = _NON_DIGIT_RE.sub("", str(raw_value))
    if not normalized.strip():
        return None
    try:
        value = int(normalized)
    except ValueError:
        return None
    if value <= 0:
        return None
    return value


@dataclass(frozen=True)
class ParsedSalaries:
    entries: list[SalaryEntry]
    invalid_count: int


def parse_salary_html(html: str) -> ParsedSalaries:
    soup = BeautifulSoup(html, "lxml")
    table = soup.select_one("#salaries-table")
    if not table:
        raise ValueError("Missing #salaries-table in HTML")

    rows = table.select("tbody tr")
    parsed: list[SalaryEntry] = []
    invalid = 0

    for row in rows:
        name_tag = row.select_one(".player-name")
        salary_tag = row.select_one(".player-salary")
        year_tag = row.select_one(".player-year")
        level_tag = row.select_one(".player-level")

        name = name_tag.get_text(strip=True) if name_tag else ""
        if not name:
            name = "Unknown player"

        salary_raw = salary_tag.get_text(strip=True) if salary_tag else ""
        salary = parse_salary(salary_raw)
        year = year_tag.get_text(strip=True) if year_tag else ""
        level = level_tag.get_text(strip=True) if level_tag else ""

        if salary is None:
            invalid += 1
            continue

        parsed.append(
            SalaryEntry(
                name=name,
                salary=salary,
                salary_raw=salary_raw,
                year=year,
                level=level,
            )
        )

    return ParsedSalaries(entries=parsed, invalid_count=invalid)


def compute_histogram(salaries: list[int], bin_count: int) -> Optional[SalaryHistogram]:
    if not salaries:
        return None

    min_salary = min(salaries)
    max_salary = max(salaries)
    if bin_count <= 0:
        raise ValueError("bin_count must be > 0")

    if min_salary == max_salary:
        return SalaryHistogram(
            bin_count=1,
            min_salary=min_salary,
            max_salary=max_salary,
            bins=[SalaryHistogramBin(start=min_salary, end=max_salary, count=len(salaries))],
        )

    # Use a stable binning strategy that matches the frontend intent.
    range_salary = max_salary - min_salary
    bins = [0 for _ in range(bin_count)]

    for value in salaries:
        idx = min(
            bin_count - 1,
            int(math.floor(((value - min_salary) / range_salary) * bin_count)),
        )
        bins[idx] += 1

    bin_size = range_salary / bin_count
    rendered_bins: list[SalaryHistogramBin] = []
    for idx, count in enumerate(bins):
        start = int(round(min_salary + idx * bin_size))
        end = max_salary if idx == bin_count - 1 else int(round(min_salary + (idx + 1) * bin_size))
        rendered_bins.append(SalaryHistogramBin(start=start, end=end, count=count))

    return SalaryHistogram(
        bin_count=bin_count,
        min_salary=min_salary,
        max_salary=max_salary,
        bins=rendered_bins,
    )


def compute_qualifying_offer(
    entries: list[SalaryEntry], top_n: int
) -> tuple[Optional[float], int]:
    if not entries:
        return None, 0
    sorted_entries = sorted(entries, key=lambda e: e.salary, reverse=True)
    top_entries = sorted_entries[:top_n]
    if not top_entries:
        return None, 0
    total = sum(e.salary for e in top_entries)
    return total / len(top_entries), len(top_entries)


async def fetch_and_compute(*, top_n: int = 125, bin_count: int = 10) -> QualifyingOfferResponse:
    timeout = httpx.Timeout(HTTP_TIMEOUT_S)
    async with httpx.AsyncClient(timeout=timeout, headers={"User-Agent": "qualifying-offer-api/1.0"}) as client:
        response = await client.get(DATA_URL)
        response.raise_for_status()
        html = response.text

    parsed = parse_salary_html(html)
    if not parsed.entries:
        raise ValueError("No valid salaries parsed")

    offer, sample_size = compute_qualifying_offer(parsed.entries, top_n=top_n)
    sorted_entries = sorted(parsed.entries, key=lambda e: e.salary, reverse=True)
    salaries = [e.salary for e in sorted_entries]

    return QualifyingOfferResponse(
        source_url=DATA_URL,
        fetched_at=datetime.now(timezone.utc),
        entry_count=len(parsed.entries),
        invalid_count=parsed.invalid_count,
        top_n=top_n,
        offer_sample_size=sample_size,
        qualifying_offer=offer,
        highest=sorted_entries[0] if sorted_entries else None,
        top_ten=sorted_entries[:10],
        histogram=compute_histogram(salaries, bin_count=bin_count),
    )
