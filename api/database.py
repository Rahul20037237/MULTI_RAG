"""
Database connection and session management for DOCKEY'S
Implements connection pooling and session lifecycle management
"""

from typing import Generator, Optional
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from contextlib import contextmanager
import logging

from .config import config
from .models import Base

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Singleton database manager with connection pooling"""
    
    _instance: Optional['DatabaseManager'] = None
    _engine = None
    _session_factory = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._engine is None:
            self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize database engine with appropriate settings"""
        database_url = config.get_database_url()
        
        # SQLite specific settings
        if database_url.startswith("sqlite"):
            connect_args = {"check_same_thread": False}
            poolclass = StaticPool if config.TESTING else None
            
            self._engine = create_engine(
                database_url,
                connect_args=connect_args,
                poolclass=poolclass,
                echo=config.DEBUG
            )
            
            # Enable foreign keys for SQLite
            @event.listens_for(self._engine, "connect")
            def set_sqlite_pragma(dbapi_conn, connection_record):
                cursor = dbapi_conn.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()
        
        # PostgreSQL settings
        else:
            self._engine = create_engine(
                database_url,
                pool_size=config.DATABASE_POOL_SIZE,
                max_overflow=config.DATABASE_MAX_OVERFLOW,
                pool_pre_ping=True,
                echo=config.DEBUG
            )
        
        # Create session factory
        self._session_factory = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self._engine
        )
        
        logger.info(f"Database engine initialized: {database_url}")
    
    def create_tables(self):
        """Create all database tables"""
        try:
            Base.metadata.create_all(bind=self._engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {e}")
            raise
    
    def drop_tables(self):
        """Drop all database tables (use with caution!)"""
        try:
            Base.metadata.drop_all(bind=self._engine)
            logger.warning("All database tables dropped")
        except Exception as e:
            logger.error(f"Error dropping database tables: {e}")
            raise
    
    def get_session(self) -> Session:
        """Get a new database session"""
        if self._session_factory is None:
            raise RuntimeError("Database not initialized")
        return self._session_factory()
    
    @contextmanager
    def session_scope(self):
        """Provide a transactional scope for database operations"""
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database transaction error: {e}")
            raise
        finally:
            session.close()
    
    def close(self):
        """Close database connections"""
        if self._engine:
            self._engine.dispose()
            logger.info("Database connections closed")


# Global database manager instance
db_manager = DatabaseManager()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for FastAPI to get database session
    Usage: db: Session = Depends(get_db)
    """
    session = db_manager.get_session()
    try:
        yield session
    finally:
        session.close()


def init_db():
    """Initialize database with tables and default data"""
    try:
        # Create tables
        db_manager.create_tables()
        
        # Create default roles if they don't exist
        with db_manager.session_scope() as session:
            from .models import Role, UserRole
            
            default_roles = [
                {
                    "name": UserRole.ADMIN.value,
                    "description": "Full system access",
                    "permissions": '["*"]'
                },
                {
                    "name": UserRole.FINANCE_ANALYST.value,
                    "description": "Access to financial documents",
                    "permissions": '["read:finance", "write:finance"]'
                },
                {
                    "name": UserRole.CFO.value,
                    "description": "Executive financial access",
                    "permissions": '["read:finance", "read:executive"]'
                },
                {
                    "name": UserRole.HR_MANAGER.value,
                    "description": "Access to HR documents",
                    "permissions": '["read:hr", "write:hr"]'
                },
                {
                    "name": UserRole.EMPLOYEE.value,
                    "description": "Basic internal access",
                    "permissions": '["read:internal"]'
                },
                {
                    "name": UserRole.SECURITY_ENGINEER.value,
                    "description": "Security and audit access",
                    "permissions": '["read:security", "read:audit"]'
                },
                {
                    "name": UserRole.EXECUTIVE.value,
                    "description": "Executive reports access",
                    "permissions": '["read:executive", "read:confidential"]'
                }
            ]
            
            for role_data in default_roles:
                existing_role = session.query(Role).filter_by(name=role_data["name"]).first()
                if not existing_role:
                    role = Role(**role_data)
                    session.add(role)
                    logger.info(f"Created default role: {role_data['name']}")
        
        logger.info("Database initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise


def reset_db():
    """Reset database (drop and recreate all tables)"""
    logger.warning("Resetting database...")
    db_manager.drop_tables()
    init_db()
    logger.info("Database reset complete")

# Made with Bob
