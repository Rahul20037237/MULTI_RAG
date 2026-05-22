"""
Database models for DOCKEY'S
Using SQLAlchemy ORM with strong typing and validation
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Enum, Table
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
from passlib.context import CryptContext
import enum

Base = declarative_base()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Association tables for many-to-many relationships
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE')),
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'))
)

document_roles = Table(
    'document_roles',
    Base.metadata,
    Column('document_id', Integer, ForeignKey('documents.id', ondelete='CASCADE')),
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'))
)


class UserRole(str, enum.Enum):
    """Predefined user roles"""
    ADMIN = "admin"
    FINANCE_ANALYST = "finance_analyst"
    CFO = "cfo"
    HR_MANAGER = "hr_manager"
    EMPLOYEE = "employee"
    SECURITY_ENGINEER = "security_engineer"
    EXECUTIVE = "executive"


class Department(str, enum.Enum):
    """Organization departments"""
    EXECUTIVE = "executive"
    FINANCE = "finance"
    HR = "hr"
    ENGINEERING = "engineering"
    SECURITY = "security"


class Classification(str, enum.Enum):
    """Document classification levels"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"


class ModelProvider(str, enum.Enum):
    """AI model providers"""
    GROQ = "groq"
    OPENAI = "openai"
    LOCAL = "local"


class User(Base):
    """User model with authentication and RBAC"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    department = Column(Enum(Department), nullable=False)
    clearance_level = Column(Enum(Classification), default=Classification.INTERNAL)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    documents = relationship("Document", back_populates="owner")
    queries = relationship("Query", back_populates="user")
    api_keys = relationship("APIKey", back_populates="user", cascade="all, delete-orphan")
    
    def verify_password(self, password: str) -> bool:
        """Verify password against hash"""
        return pwd_context.verify(password, self.hashed_password)
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password"""
        # Ensure password is within bcrypt's 72-byte limit
        if len(password.encode('utf-8')) > 72:
            raise ValueError("Password too long (max 72 bytes)")
        return pwd_context.hash(password)
    
    def has_role(self, role_name: str) -> bool:
        """Check if user has a specific role"""
        return any(role.name == role_name for role in self.roles)
    
    def can_access_classification(self, classification: Classification) -> bool:
        """Check if user can access documents with given classification"""
        levels = [Classification.PUBLIC, Classification.INTERNAL, 
                  Classification.CONFIDENTIAL, Classification.RESTRICTED]
        user_level_index = levels.index(self.clearance_level)
        doc_level_index = levels.index(classification)
        return user_level_index >= doc_level_index


class Role(Base):
    """Role model for RBAC"""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text)
    permissions = Column(Text)  # JSON string of permissions
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    users = relationship("User", secondary=user_roles, back_populates="roles")
    documents = relationship("Document", secondary=document_roles, back_populates="allowed_roles")


class Document(Base):
    """Document model with metadata and RBAC"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500))
    file_size = Column(Integer)
    file_type = Column(String(50))
    source_id = Column(String(100), unique=True, nullable=False, index=True)
    classification = Column(Enum(Classification), nullable=False, index=True)
    department = Column(Enum(Department), nullable=False, index=True)
    owner_id = Column(Integer, ForeignKey('users.id'))
    chunk_count = Column(Integer, default=0)
    vector_store_id = Column(String(100))
    supabase_url = Column(String(500))
    metadata_json = Column(Text)  # Additional metadata as JSON
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", back_populates="documents")
    allowed_roles = relationship("Role", secondary=document_roles, back_populates="documents")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")


class DocumentChunk(Base):
    """Document chunk model for vector storage"""
    __tablename__ = "document_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey('documents.id', ondelete='CASCADE'))
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding_id = Column(String(100))  # Reference to vector store
    metadata_json = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="chunks")


class Query(Base):
    """Query history model for analytics"""
    __tablename__ = "queries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    query_text = Column(Text, nullable=False)
    response_text = Column(Text)
    documents_used = Column(Text)  # JSON array of document IDs
    chunks_used = Column(Integer)
    route = Column(String(50))
    execution_time = Column(Integer)  # milliseconds
    success = Column(Boolean, default=True)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="queries")


class APIKey(Base):
    """API key model for external integrations"""
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'))
    key_name = Column(String(100), nullable=False)
    key_hash = Column(String(255), nullable=False, unique=True)
    provider = Column(Enum(ModelProvider), nullable=False)
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime(timezone=True))
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="api_keys")


class ModelConfig(Base):
    """Model configuration for online/offline models"""
    __tablename__ = "model_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    provider = Column(Enum(ModelProvider), nullable=False)
    model_name = Column(String(100), nullable=False)
    api_endpoint = Column(String(500))
    local_path = Column(String(500))
    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    config_json = Column(Text)  # Additional config as JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class AuditLog(Base):
    """Audit log for security and compliance"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(50))
    resource_id = Column(Integer)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    details = Column(Text)  # JSON details
    success = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

# Made with Bob
