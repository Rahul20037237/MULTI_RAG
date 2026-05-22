"""
Authentication tests for DOCKEY'S
"""

import pytest
from fastapi import status


class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_register_user(self, client, test_roles):
        """Test user registration"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "SecurePass123!",
                "full_name": "New User",
                "department": "engineering",
                "roles": ["employee"]
            }
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert "employee" in data["roles"]
    
    def test_register_duplicate_username(self, client, test_user, test_roles):
        """Test registration with duplicate username"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": "testuser",
                "email": "different@example.com",
                "password": "SecurePass123!",
                "department": "engineering",
                "roles": ["employee"]
            }
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_login_success(self, client, test_user):
        """Test successful login"""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "testuser", "password": "TestPass123!"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_wrong_password(self, client, test_user):
        """Test login with wrong password"""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "testuser", "password": "WrongPassword"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user"""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "nonexistent", "password": "password"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_current_user(self, client, auth_headers):
        """Test getting current user info"""
        response = client.get(
            "/api/v1/auth/me",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["username"] == "testuser"
    
    def test_get_current_user_no_token(self, client):
        """Test getting current user without token"""
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_logout(self, client, auth_headers):
        """Test logout"""
        response = client.post(
            "/api/v1/auth/logout",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK


class TestRBAC:
    """Test role-based access control"""
    
    def test_admin_access(self, client, admin_headers):
        """Test admin can access admin endpoints"""
        response = client.get(
            "/api/v1/admin/stats",
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
    
    def test_user_cannot_access_admin(self, client, auth_headers):
        """Test regular user cannot access admin endpoints"""
        response = client.get(
            "/api/v1/admin/stats",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN

# Made with Bob
