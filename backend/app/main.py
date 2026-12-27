import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.routes.chat import router as chat_router


app = FastAPI(
    title="FinBase Customer Support Assistant",
    description="AI-powered customer support using Retrieval-Augmented Generation (RAG)",
    version="1.0.0",
)


# Allow requests from the local React frontend.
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
        "success": True,
        "status": "healthy",
    }
