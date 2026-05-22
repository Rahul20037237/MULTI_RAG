"""
Pytest configuration and fixtures for DOCKEY'S tests
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.app import create_app
from api.database import get_db, db_manager
from api.models import Base, User, Role, UserRole
from api.config import config

# Test database URL
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def test_engine():
    """Create test database engine"""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_db(test_engine):
    """Create test database session"""
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(test_db):
    """Create test client with database override"""
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app = create_app()
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_roles(test_db):
    """Create test roles"""
    roles_data = [
        {"name": UserRole.ADMIN.value, "description": "Admin role"},
        {"name": UserRole.EMPLOYEE.value, "description": "Employee role"},
        {"name": UserRole.FINANCE_ANALYST.value, "description": "Finance role"},
    ]
    
    roles = []
    for role_data in roles_data:
        role = Role(**role_data)
        test_db.add(role)
        roles.append(role)
    
    test_db.commit()
    return roles


@pytest.fixture(scope="function")
def test_user(test_db, test_roles):
    """Create test user"""
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=User.hash_password("TestPass123!"),
        full_name="Test User",
        department="engineering",
        clearance_level="internal"
    )
    
    # Add employee role
    employee_role = test_db.query(Role).filter(Role.name == UserRole.EMPLOYEE.value).first()
    if employee_role:
        user.roles.append(employee_role)
    
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    
    return user


@pytest.fixture(scope="function")
def test_admin(test_db, test_roles):
    """Create test admin user"""
    admin = User(
        username="admin",
        email="admin@example.com",
        hashed_password=User.hash_password("AdminPass123!"),
        full_name="Admin User",
        department="executive",
        clearance_level="restricted",
        is_superuser=True
    )
    
    # Add admin role
    admin_role = test_db.query(Role).filter(Role.name == UserRole.ADMIN.value).first()
    if admin_role:
        admin.roles.append(admin_role)
    
    test_db.add(admin)
    test_db.commit()
    test_db.refresh(admin)
    
    return admin


@pytest.fixture(scope="function")
def auth_headers(client, test_user):
    """Get authentication headers for test user"""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "testuser", "password": "TestPass123!"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="function")
def admin_headers(client, test_admin):
    """Get authentication headers for admin user"""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "admin", "password": "AdminPass123!"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_document_data():
    """Sample document data for testing"""
    return {
        "file_name": "test_document.pdf",
        "classification": "internal",
        "department": "finance",
        "allowed_roles": "admin,finance_analyst"
    }


@pytest.fixture
def sample_query_data():
    """Sample query data for testing"""
    return {
        "query": "What is the company policy?",
        "max_results": 5
    }

# Made with Bob
