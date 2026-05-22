"""
DOCKEY'S API Package
Production-grade API for document management and RAG system
"""

__version__ = "1.0.0"
__author__ = "DOCKEY'S Team"

from .app import create_app
from .config import Config

__all__ = ["create_app", "Config"]

# Made with Bob
