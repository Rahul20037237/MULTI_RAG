"""
Model configuration routes for DOCKEY'S
Handles online/offline model selection and API key management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional

from ..database import get_db
from ..auth import get_current_active_user, require_role
from ..models import User, ModelConfig, APIKey, ModelProvider
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class ModelConfigCreate(BaseModel):
    name: str
    provider: str
    model_name: str
    api_endpoint: Optional[str] = None
    local_path: Optional[str] = None
    is_default: bool = False


class APIKeyCreate(BaseModel):
    key_name: str
    provider: str
    api_key: str


@router.get("/configs")
async def list_model_configs(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List available model configurations
    """
    configs = db.query(ModelConfig).filter(ModelConfig.is_active == True).all()
    
    return {
        "total": len(configs),
        "configs": [
            {
                "id": config.id,
                "name": config.name,
                "provider": config.provider.value,
                "model_name": config.model_name,
                "is_default": config.is_default,
                "is_local": bool(config.local_path)
            }
            for config in configs
        ]
    }


@router.post("/configs", dependencies=[Depends(require_role(["admin"]))])
async def create_model_config(
    config_data: ModelConfigCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new model configuration (Admin only)
    """
    try:
        config = ModelConfig(
            name=config_data.name,
            provider=ModelProvider[config_data.provider.upper()],
            model_name=config_data.model_name,
            api_endpoint=config_data.api_endpoint,
            local_path=config_data.local_path,
            is_default=config_data.is_default
        )
        
        db.add(config)
        db.commit()
        db.refresh(config)
        
        logger.info(f"Model config created: {config.name} by {current_user.username}")
        
        return {
            "message": "Model configuration created",
            "config_id": config.id
        }
    
    except Exception as e:
        logger.error(f"Model config creation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create model configuration"
        )


@router.post("/api-keys")
async def create_api_key(
    key_data: APIKeyCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Store API key for model provider
    """
    try:
        # Hash the API key for security
        from ..models import User as UserModel
        key_hash = UserModel.hash_password(key_data.api_key)
        
        api_key = APIKey(
            user_id=current_user.id,
            key_name=key_data.key_name,
            key_hash=key_hash,
            provider=ModelProvider[key_data.provider.upper()]
        )
        
        db.add(api_key)
        db.commit()
        
        logger.info(f"API key stored: {key_data.key_name} by {current_user.username}")
        
        return {"message": "API key stored successfully"}
    
    except Exception as e:
        logger.error(f"API key storage error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to store API key"
        )


@router.get("/api-keys")
async def list_api_keys(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List user's API keys (without revealing actual keys)
    """
    keys = db.query(APIKey).filter(
        APIKey.user_id == current_user.id,
        APIKey.is_active == True
    ).all()
    
    return {
        "total": len(keys),
        "keys": [
            {
                "id": key.id,
                "key_name": key.key_name,
                "provider": key.provider.value,
                "created_at": key.created_at.isoformat(),
                "last_used": key.last_used.isoformat() if key.last_used else None
            }
            for key in keys
        ]
    }


@router.delete("/api-keys/{key_id}")
async def delete_api_key(
    key_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete an API key
    """
    key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    db.delete(key)
    db.commit()
    
    logger.info(f"API key deleted: {key.key_name} by {current_user.username}")
    
    return {"message": "API key deleted successfully"}

# Made with Bob
