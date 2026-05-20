from pathlib import Path
import sys

if __package__ is None or __package__ == '':
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from app.api.router import api_router
from app.core.config import settings

_FRONTEND_DIR = Path(__file__).resolve().parent.parent / 'frontend'

app = FastAPI(title=settings.PROJECT_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_PREFIX)

@app.get('/health')
def health_check() -> dict[str, str]:
    return {'status': 'ok'}

app.mount('/', StaticFiles(directory=_FRONTEND_DIR, html=True), name='frontend')

if __name__ == '__main__':
    uvicorn.run('app.main:app', host='127.0.0.1', port=8000, reload=True)
