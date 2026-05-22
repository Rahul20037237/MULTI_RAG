"""
Admin routes for DOCKEY'S
System administration and management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any

from ..database import get_db, reset_db
from ..auth import get_current_active_user, require_role
from ..models import User, Document, Query, Role
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/stats", dependencies=[Depends(require_role(["admin"]))])
async def get_system_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get system statistics (Admin only)
    """
    try:
        total_users = db.query(User).count()
        active_users = db.query(User).filter(User.is_active == True).count()
        total_documents = db.query(Document).count()
        active_documents = db.query(Document).filter(Document.is_active == True).count()
        total_queries = db.query(Query).count()
        
        return {
            "users": {
                "total": total_users,
                "active": active_users
            },
            "documents": {
                "total": total_documents,
                "active": active_documents
            },
            "queries": {
                "total": total_queries
            }
        }
    
    except Exception as e:
        logger.error(f"Stats retrieval error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics"
        )


@router.get("/users", dependencies=[Depends(require_role(["admin"]))])
async def list_all_users(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    List all users (Admin only)
    """
    users = db.query(User).offset(skip).limit(limit).all()
    
    return {
        "total": len(users),
        "users": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "department": user.department.value,
                "is_active": user.is_active,
                "created_at": user.created_at.isoformat()
            }
            for user in users
        ]
    }


@router.post("/users/{user_id}/activate", dependencies=[Depends(require_role(["admin"]))])
async def activate_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Activate a user account (Admin only)
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = True
    db.commit()
    
    logger.info(f"User activated: {user.username} by {current_user.username}")
    
    return {"message": f"User {user.username} activated"}


@router.post("/users/{user_id}/deactivate", dependencies=[Depends(require_role(["admin"]))])
async def deactivate_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deactivate a user account (Admin only)
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )
    
    user.is_active = False
    db.commit()
    
    logger.warning(f"User deactivated: {user.username} by {current_user.username}")
    
    return {"message": f"User {user.username} deactivated"}


@router.post("/reset-database", dependencies=[Depends(require_role(["admin"]))])
async def reset_database(
    current_user: User = Depends(get_current_active_user),
    confirm: str = ""
):
    """
    Reset the entire database (Admin only, DANGEROUS!)
    
    Requires confirmation parameter: confirm="RESET_DATABASE"
    """
    if confirm != "RESET_DATABASE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Confirmation required. Set confirm='RESET_DATABASE'"
        )
    
    try:
        reset_db()
        logger.warning(f"Database reset by {current_user.username}")
        return {"message": "Database reset successfully"}
    
    except Exception as e:
        logger.error(f"Database reset error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database reset failed"
        )

# Made with Bob
