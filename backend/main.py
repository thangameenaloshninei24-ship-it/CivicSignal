from fastapi import FastAPI
from backend.routes.issues import router as issues_router

app = FastAPI(
    title="CivicSignal API",
    description="An AI-powered community issue reporting platform",
    version="1.0.0"
)

app.include_router(issues_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to CivicSignal!",
        "status": "API is running",
        "project": "CivicSignal"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }