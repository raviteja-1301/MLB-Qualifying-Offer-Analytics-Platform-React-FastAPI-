from __future__ import annotations

import httpx
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import FRONTEND_ORIGINS
from .models import ErrorResponse, QualifyingOfferResponse
from .salary_logic import fetch_and_compute

app = FastAPI(title="Qualifying Offer API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS or ["*"],
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    "/api/qualifying-offer",
    response_model=QualifyingOfferResponse,
    responses={
        502: {"model": ErrorResponse},
    },
)
async def qualifying_offer(
    top_n: int = Query(125, ge=1, le=500),
    bin_count: int = Query(10, ge=1, le=50),
) -> QualifyingOfferResponse:
    try:
        return await fetch_and_compute(top_n=top_n, bin_count=bin_count)
    except httpx.HTTPError as exc:
        message = str(exc) or exc.__class__.__name__
        return JSONResponse(
            status_code=502,
            content=ErrorResponse(detail=message, code="FETCH_FAILED").model_dump(),
        )
    except ValueError as exc:
        message = str(exc) or exc.__class__.__name__
        code = "NO_SALARIES" if "No valid salaries" in message else "PARSE_FAILED"
        return JSONResponse(
            status_code=502,
            content=ErrorResponse(detail=message, code=code).model_dump(),
        )
    except Exception as exc:  # noqa: BLE001
        message = str(exc) or exc.__class__.__name__
        return JSONResponse(
            status_code=502,
            content=ErrorResponse(detail=message, code="PARSE_FAILED").model_dump(),
        )
