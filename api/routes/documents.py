"""
Document management routes for DOCKEY'S
Handles document upload, retrieval, and management
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from pathlib import Path
import shutil

from ..database import get_db
from ..auth import get_current_active_user, RBACService
from ..models import User, Document, Classification, Department
from ..config import config
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    classification: str = Form(...),
    department: str = Form(...),
    allowed_roles: str = Form(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Upload a new document
    
    - **file**: Document file
    - **classification**: Security classification (public, internal, confidential, restricted)
    - **department**: Owning department
    - **allowed_roles**: Comma-separated list of allowed roles
    """
    try:
        # Validate file size
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        
        if file_size > config.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Max size: {config.MAX_UPLOAD_SIZE} bytes"
            )
        
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in config.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not allowed. Allowed: {config.ALLOWED_EXTENSIONS}"
            )
        
        # Save file
        config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        file_path = config.UPLOAD_DIR / file.filename
        
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Create document record
        document = Document(
            file_name=file.filename,
            file_path=str(file_path),
            file_size=file_size,
            file_type=file_ext,
            source_id=f"{current_user.username}_{file.filename}",
            classification=Classification[classification.upper()],
            department=Department[department.upper()],
            owner_id=current_user.id
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        logger.info(f"Document uploaded: {file.filename} by {current_user.username}")
        
        return {
            "message": "Document uploaded successfully",
            "document_id": document.id,
            "file_name": file.filename,
            "file_size": file_size
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document upload error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload failed"
        )


@router.get("/")
async def list_documents(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    List accessible documents for current user
    """
    try:
        # Get all documents
        documents = db.query(Document).filter(Document.is_active == True).offset(skip).limit(limit).all()
        
        # Filter by RBAC
        accessible_docs = RBACService.filter_accessible_documents(current_user, documents)
        
        return {
            "total": len(accessible_docs),
            "documents": [
                {
                    "id": doc.id,
                    "file_name": doc.file_name,
                    "classification": doc.classification.value,
                    "department": doc.department.value,
                    "file_size": doc.file_size,
                    "created_at": doc.created_at.isoformat()
                }
                for doc in accessible_docs
            ]
        }
    
    except Exception as e:
        logger.error(f"Document list error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve documents"
        )


@router.get("/{document_id}")
async def get_document(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get document details by ID
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check access
    doc_roles = [role.name for role in document.allowed_roles]
    if not RBACService.can_access_document(current_user, document.classification, doc_roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to access this document"
        )
    
    return {
        "id": document.id,
        "file_name": document.file_name,
        "classification": document.classification.value,
        "department": document.department.value,
        "file_size": document.file_size,
        "chunk_count": document.chunk_count,
        "created_at": document.created_at.isoformat()
    }


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a document (soft delete)
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check if user is owner or admin
    if document.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only document owner or admin can delete"
        )
    
    document.is_active = False
    db.commit()
    
    logger.info(f"Document deleted: {document.file_name} by {current_user.username}")
    
    return {"message": "Document deleted successfully"}

# Made with Bob
