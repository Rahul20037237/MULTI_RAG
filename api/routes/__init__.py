"""
API Routes package for DOCKEY'S
Organized routing with separation of concerns
"""

from .auth import router as auth_router
from .documents import router as documents_router
from .query import router as query_router
from .admin import router as admin_router
from .models import router as models_router

__all__ = [
    "auth_router",
    "documents_router",
    "query_router",
    "admin_router",
    "models_router"
]

# Made with Bob
