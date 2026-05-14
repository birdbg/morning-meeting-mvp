from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.api.meeting import router as meeting_router
from app.api.broadcast import router as broadcast_router
from app.api.config import router as config_router
from app.api.asr import router as asr_router

app = FastAPI(title='智能早会播报平台 V1')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
storage_dir = Path(__file__).parent / 'storage'
storage_dir.mkdir(exist_ok=True)
app.mount('/storage', StaticFiles(directory=str(storage_dir)), name='storage')
app.include_router(meeting_router)
app.include_router(broadcast_router)
app.include_router(config_router)
app.include_router(asr_router)

@app.get('/')
def root():
    return {'name': '智能早会播报平台 V1', 'status': 'running'}
