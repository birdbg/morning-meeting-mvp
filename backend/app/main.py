
from fastapi import FastAPI
from app.api.meeting import router as meeting_router

app = FastAPI(title="Morning Meeting MVP")

app.include_router(meeting_router)

@app.get("/")
def root():
    return {"status": "running"}
