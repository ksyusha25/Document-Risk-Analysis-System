from fastapi import APIRouter

from app.backend_api.router import backend_api_router
from app.api.routes.debug import router as debug_router

api_router = APIRouter()

api_router.include_router(backend_api_router)

api_router.include_router(debug_router)
