"""
Query routes for DOCKEY'S RAG system
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional

from ..database import get_db
from ..auth import get_current_active_user
from ..models import User, Query as QueryModel
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class QueryRequest(BaseModel):
    query: str
    max_results: int = 5


class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    chunks_used: int
    route: str
    execution_time: int


@router.post("/", response_model=QueryResponse)
async def query_documents(
    request: QueryRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Query the RAG system
    """
    try:
        # TODO: Integrate with actual RAG pipeline
        # This is a placeholder implementation
        
        response = QueryResponse(
            answer="This is a placeholder response. RAG pipeline integration pending.",
            sources=["document1.pdf", "document2.pdf"],
            chunks_used=3,
            route="general",
            execution_time=150
        )
        
        # Log query
        query_log = QueryModel(
            user_id=current_user.id,
            query_text=request.query,
            response_text=response.answer,
            chunks_used=response.chunks_used,
            route=response.route,
            execution_time=response.execution_time,
            success=True
        )
        db.add(query_log)
        db.commit()
        
        return response
    
    except Exception as e:
        logger.error(f"Query error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query processing failed"
        )


@router.get("/history")
async def get_query_history(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    limit: int = 50
):
    """
    Get user's query history
    """
    queries = db.query(QueryModel).filter(
        QueryModel.user_id == current_user.id
    ).order_by(QueryModel.created_at.desc()).limit(limit).all()
    
    return {
        "total": len(queries),
        "queries": [
            {
                "id": q.id,
                "query": q.query_text,
                "created_at": q.created_at.isoformat()
            }
            for q in queries
        ]
    }

# Made with Bob
