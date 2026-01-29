from __future__ import annotations

import os

DATA_URL = "https://questionnaire-148920.appspot.com/swe/data.html"

# Comma-separated list of frontend origins for CORS (dev default is Vite).
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

HTTP_TIMEOUT_S = float(os.getenv("HTTP_TIMEOUT_S", "15"))
