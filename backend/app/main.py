import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(
    title="ReportLink API",
    description="Intelligent Campus Facility Reporting System",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)


@app.get("/api/health", tags=["Health"])
def health_check():
    return JSONResponse(
        status_code=503,
        content={
            "status": "unhealthy",
            "version": os.getenv("APP_VERSION", "development"),
            "database": "not_configured",
        },
    )
