from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import api_router
from app.core.config import settings
from app.core.exceptions import AppException, app_exception_handler, http_exception_handler
from app.core.logging import configure_logging, logger


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    logger.info("Starting application")
    yield
    logger.info("Shutting down application")


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health/live")
async def live() -> JSONResponse:
    return JSONResponse({"status": "ok"})


app.include_router(api_router, prefix=settings.api_v1_prefix)
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, http_exception_handler)
