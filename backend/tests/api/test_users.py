"""Tests for Users API endpoints."""
import pytest
from uuid import uuid4
from datetime import datetime


class TestUsersCRUD:
    """Test users CRUD operations."""

    @pytest.mark.asyncio
    async def test_list_users_admin(self, async_client, admin_headers):
        """Admin can list all users."""
        response = await async_client.get("/api/v1/users", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_list_users_forbidden_especialista(self, async_client, especialista_headers):
        """Especialista cannot list users (admin only)."""
        response = await async_client.get("/api/v1/users", headers=especialista_headers, follow_redirects=True)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_list_users_forbidden_residente(self, async_client, residente_headers):
        """Residente cannot list users."""
        response = await async_client.get("/api/v1/users", headers=residente_headers, follow_redirects=True)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_list_users_forbidden_tecnico(self, async_client, tecnico_headers):
        """Tecnico cannot list users."""
        response = await async_client.get("/api/v1/users", headers=tecnico_headers, follow_redirects=True)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_list_users_pagination(self, async_client, admin_headers):
        """Users list supports pagination."""
        response = await async_client.get("/api/v1/users?limit=5&skip=0", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 5

    @pytest.mark.asyncio
    async def test_list_users_filter_by_role(self, async_client, admin_headers):
        """Users list supports filtering by role."""
        response = await async_client.get("/api/v1/users?role=especialista", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        for user in data:
            assert user["role"] == "especialista"

    @pytest.mark.asyncio
    async def test_list_users_filter_by_active(self, async_client, admin_headers):
        """Users list supports filtering by active status."""
        response = await async_client.get("/api/v1/users?is_active=true", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_user(self, async_client, admin_headers, admin_user):
        """Test getting a user by ID."""
        response = await async_client.get(f"/api/v1/users/{admin_user.id}", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(admin_user.id)
        assert data["username"] == admin_user.username

    @pytest.mark.asyncio
    async def test_get_user_not_found(self, async_client, admin_headers):
        """Test getting non-existent user returns 404."""
        response = await async_client.get(f"/api/v1/users/{uuid4()}", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_create_user_admin(self, async_client, admin_headers):
        """Admin can create users."""
        response = await async_client.post(
            "/api/v1/users",
            json={
                "username": "newuser",
                "email": "newuser@test.com",
                "full_name": "New User",
                "password": "password123",
                "role": "especialista"
            },
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["role"] == "especialista"

    @pytest.mark.asyncio
    async def test_create_user_duplicate_username(self, async_client, admin_headers, admin_user):
        """Test creating user with duplicate username fails."""
        response = await async_client.post(
            "/api/v1/users",
            json={
                "username": admin_user.username,
                "email": "other@test.com",
                "full_name": "Other",
                "password": "password123",
                "role": "especialista"
            },
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_create_user_duplicate_email(self, async_client, admin_headers, admin_user):
        """Test creating user with duplicate email fails."""
        response = await async_client.post(
            "/api/v1/users",
            json={
                "username": "otheruser",
                "email": admin_user.email,
                "full_name": "Other",
                "password": "password123",
                "role": "especialista"
            },
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_update_user_admin(self, async_client, admin_headers, especialista_user):
        """Admin can update users."""
        response = await async_client.patch(
            f"/api/v1/users/{especialista_user.id}",
            json={"full_name": "Updated Name", "email": "updated@test.com"},
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "Updated Name"
        assert data["email"] == "updated@test.com"

    @pytest.mark.asyncio
    async def test_update_user_role_admin(self, async_client, admin_headers, residente_user):
        """Admin can change user role."""
        response = await async_client.patch(
            f"/api/v1/users/{residente_user.id}",
            json={"role": "especialista"},
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "especialista"

    @pytest.mark.asyncio
    async def test_deactivate_user_admin(self, async_client, admin_headers, especialista_user):
        """Admin can deactivate users."""
        response = await async_client.patch(
            f"/api/v1/users/{especialista_user.id}",
            json={"is_active": False},
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] is False

    @pytest.mark.asyncio
    async def test_delete_user_admin(self, async_client, admin_headers):
        """Admin can delete users."""
        # Create a user to delete
        response = await async_client.post(
            "/api/v1/users",
            json={
                "username": "todelete",
                "email": "todelete@test.com",
                "full_name": "To Delete",
                "password": "password123",
                "role": "residente"
            },
            headers=admin_headers,
            follow_redirects=True
        )
        assert response.status_code == 201
        user_id = response.json()["id"]

        # Delete the user
        response = await async_client.delete(f"/api/v1/users/{user_id}", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 204

        # Verify user is deleted
        response = await async_client.get(f"/api/v1/users/{user_id}", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 404


class TestUsersPermissions:
    """Test user permissions by role."""

    @pytest.mark.asyncio
    async def test_especialista_cannot_create_user(self, async_client, especialista_headers):
        """Especialista cannot create users."""
        response = await async_client.post(
            "/api/v1/users",
            json={
                "username": "newuser2",
                "email": "newuser2@test.com",
                "full_name": "New User 2",
                "password": "password123",
                "role": "residente"
            },
            headers=especialista_headers,
            follow_redirects=True
        )
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_residente_cannot_access_users(self, async_client, residente_headers):
        """Residente cannot access users endpoints."""
        response = await async_client.get("/api/v1/users", headers=residente_headers, follow_redirects=True)
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_tecnico_cannot_access_users(self, async_client, tecnico_headers):
        """Tecnico cannot access users endpoints."""
        response = await async_client.get("/api/v1/users", headers=tecnico_headers, follow_redirects=True)
        assert response.status_code == 403


class TestUsersMe:
    """Test /me endpoints - skipped as not implemented."""

    @pytest.mark.skip(reason="/me endpoint not implemented in users router")
    @pytest.mark.asyncio
    async def test_get_me_admin(self, async_client, admin_headers, admin_user):
        """Test /me endpoint for admin."""
        pass

    @pytest.mark.skip(reason="/me endpoint not implemented in users router")
    @pytest.mark.asyncio
    async def test_get_me_especialista(self, async_client, especialista_headers, especialista_user):
        """Test /me endpoint for especialista."""
        pass


class TestUsersPreferences:
    """Test user preferences endpoints - skipped as not implemented."""

    @pytest.mark.skip(reason="Preferences endpoint not implemented")
    @pytest.mark.asyncio
    async def test_get_user_preferences(self, async_client, admin_headers, admin_user):
        pass

    @pytest.mark.skip(reason="Preferences endpoint not implemented")
    @pytest.mark.asyncio
    async def test_update_user_preferences(self, async_client, admin_headers, admin_user):
        pass


class TestUsersResponseSchema:
    """Test user response schema."""

    @pytest.mark.asyncio
    async def test_user_response_contains_all_fields(self, async_client, admin_headers, admin_user):
        """Test user response contains all expected fields."""
        response = await async_client.get(f"/api/v1/users/{admin_user.id}", headers=admin_headers, follow_redirects=True)
        assert response.status_code == 200
        data = response.json()
        
        assert "id" in data
        assert "username" in data
        assert "email" in data
        assert "full_name" in data
        assert "role" in data
        assert "is_active" in data
        assert "created_at" in data
        assert "updated_at" in data