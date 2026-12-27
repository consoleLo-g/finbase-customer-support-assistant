
import os
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routes.chat import router as chat_router
from backend.app.services.indexing_service import (
    index_finbase_documents,
    indexing_status,
)


async def run_indexing():
    indexing_status["status"] = "indexing"
    indexing_status["message"] = "FinBase documents are being indexed."

    try:
        await asyncio.to_thread(index_finbase_documents)

        indexing_status["status"] = "ready"
        indexing_status["message"] = "FinBase documents are ready."

    except Exception as error:
        indexing_status["status"] = "failed"
        indexing_status["message"] = str(error)

        print(f"Document indexing failed: {error}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    indexing_task = asyncio.create_task(run_indexing())

    yield

    if not indexing_task.done():
        indexing_task.cancel()


app = FastAPI(
    title="FinBase Customer Support Assistant",
    description="AI-powered customer support using Retrieval-Augmented Generation (RAG)",
    version="1.0.0",
    lifespan=lifespan,
)


frontend_url = os.getenv("FRONTEND_URL", "")

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    *[
        origin.strip()
        for origin in frontend_url.split(",")
        if origin.strip()
    ],
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/")
def root():
    return {
        "success": True,
        "message": "FinBase Customer Support Assistant API is running",
    }


@app.get("/health")
def health():
    return {
        "success": indexing_status["status"] == "ready",
        "status": indexing_status["status"],
        "message": indexing_status["message"],
    }
