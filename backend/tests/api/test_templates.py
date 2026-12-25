import pytest
from httpx import AsyncClient

from app.models import Template, Modality, User, UserRole


class TestTemplatesCRUD:
    """Test templates CRUD operations."""

    @pytest.mark.asyncio
    async def test_create_template_especialista(self, async_client, especialista_headers):
        """Especialista can create templates."""
        template_data = {
            "name": "RM Cerebro Estándar",
            "modality": "MR",
            "body_part": "Cráneo",
            "description": "Plantilla estándar para resonancia de cerebro",
            "sections": [
                {"id": "s1", "label": "Técnica", "required": True, "default_text": "RM cerebral sin contraste.", "order": 0},
                {"id": "s2", "label": "Hallazgos", "required": True, "default_text": "Sin alteraciones.", "order": 1},
                {"id": "s3", "label": "Conclusión", "required": True, "default_text": "Normal.", "order": 2},
            ],
        }

        response = await async_client.post(
            "/api/v1/templates",
            json=template_data,
            headers=especialista_headers,
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "RM Cerebro Estándar"
        assert data["modality"] == "MR"
        assert data["body_part"] == "Cráneo"
        assert len(data["sections"]) == 3
        assert data["is_active"] is True
        assert data["is_builtin"] is False

    @pytest.mark.asyncio
    async def test_create_template_admin(self, async_client, admin_headers):
        """Admin can create templates."""
        template_data = {
            "name": "Plantilla Admin",
            "modality": "CT",
            "body_part": "Abdomen",
            "sections": [{"id": "s1", "label": "Sección 1", "required": False, "order": 0}],
        }

        response = await async_client.post(
            "/api/v1/templates",
            json=template_data,
            headers=admin_headers,
        )

        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_create_template_forbidden_for_residente(self, async_client, residente_headers):
        """Residente cannot create templates."""
        template_data = {
            "name": "Plantilla Residente",
            "modality": "CT",
            "sections": [{"id": "s1", "label": "Sec", "order": 0}],
        }

        response = await async_client.post(
            "/api/v1/templates",
            json=template_data,
            headers=residente_headers,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_create_template_forbidden_for_tecnico(self, async_client, tecnico_headers):
        """Técnico cannot create templates."""
        template_data = {
            "name": "Plantilla Técnico",
            "modality": "CT",
            "sections": [{"id": "s1", "label": "Sec", "order": 0}],
        }

        response = await async_client.post(
            "/api/v1/templates",
            json=template_data,
            headers=tecnico_headers,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_get_template(self, async_client, especialista_headers, sample_template):
        """Test getting a template by ID."""
        response = await async_client.get(
            f"/api/v1/templates/{sample_template.id}",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(sample_template.id)
        assert data["name"] == sample_template.name

    @pytest.mark.asyncio
    async def test_list_templates(self, async_client, especialista_headers):
        """Test listing templates."""
        response = await async_client.get(
            "/api/v1/templates?limit=10",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert isinstance(data["items"], list)
        assert data["total"] >= 394

    @pytest.mark.asyncio
    async def test_update_template_especialista(self, async_client, especialista_headers, sample_template):
        """Especialista can update their own template."""
        update_data = {
            "description": "Descripción actualizada",
            "sections": [
                {"id": "s1", "label": "Técnica", "required": True, "order": 0},
                {"id": "s2", "label": "Hallazgos", "required": True, "order": 1},
                {"id": "s3", "label": "Conclusión", "required": True, "order": 2},
                {"id": "s4", "label": "Nueva Sección", "required": False, "order": 3},
            ],
        }

        response = await async_client.patch(
            f"/api/v1/templates/{sample_template.id}",
            json=update_data,
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["description"] == "Descripción actualizada"
        assert len(data["sections"]) == 4


class TestTemplatesFiltering:
    """Test template filtering by modality and body_part."""

    @pytest.mark.asyncio
    async def test_filter_templates_by_modality(self, async_client, especialista_headers, sample_template):
        """Filter templates by modality."""
        # sample_template is CT modality
        response = await async_client.get(
            "/api/v1/templates?modality=CT",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert all(t["modality"] == "CT" for t in data["items"])

        # MR should not return CT template
        response = await async_client.get(
            "/api/v1/templates?modality=MR",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        # Should be empty or not contain our CT template
        ct_templates = [t for t in data["items"] if t["modality"] == "CT"]
        assert len(ct_templates) == 0

    @pytest.mark.asyncio
    async def test_filter_templates_by_body_part(self, async_client, especialista_headers, sample_template):
        """Filter templates by body_part."""
        # sample_template has body_part="Tórax"
        response = await async_client.get(
            "/api/v1/templates?body_part=Tórax",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        for t in data["items"]:
            assert t["body_part"] and "tórax" in t["body_part"].lower()

    @pytest.mark.asyncio
    async def test_filter_templates_by_modality_and_body_part(self, async_client, especialista_headers, sample_template):
        """Filter templates by both modality and body_part."""
        response = await async_client.get(
            "/api/v1/templates?modality=CT&body_part=Tórax",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        for t in data["items"]:
            assert t["modality"] == "CT"
            assert t["body_part"] and "tórax" in t["body_part"].lower()


class TestBuiltinTemplateCatalog:
    """Official templates are loaded from the application package, not SQL."""

    @pytest.mark.asyncio
    async def test_official_catalog_is_complete_and_marked_builtin(self, async_client, especialista_headers):
        response = await async_client.get(
            "/api/v1/templates?limit=1000",
            headers=especialista_headers,
        )
        assert response.status_code == 200
        data = response.json()
        active_builtins = [item for item in data["items"] if item["is_builtin"]]
        assert len(active_builtins) == 394
        assert len({item["id"] for item in active_builtins}) == 396
        assert all(item["is_active"] is True for item in active_builtins)
        assert all(len(item["sections"]) == 4 for item in active_builtins)
        assert all(
            not (section.get("default_text") or "").strip() and (section.get("placeholder") or "").strip()
            for item in active_builtins
            for section in item["sections"]
        )

        # Inactive official entries remain addressable for historical reports,
        # but must not appear in the default selector.
        inactive_response = await async_client.get(
            "/api/v1/templates?limit=1000&is_active=false",
            headers=especialista_headers,
        )
        assert inactive_response.status_code == 200
        inactive_data = inactive_response.json()
        inactive_builtins = [item for item in inactive_data["items"] if item["is_builtin"]]
        assert len(inactive_builtins) == 112
        assert len({item["id"] for item in inactive_builtins}) == 110
        assert not ({item["id"] for item in active_builtins} & {item["id"] for item in inactive_builtins})

    @pytest.mark.asyncio
    async def test_builtin_template_is_readable_but_immutable(self, async_client, admin_headers):
        builtin_id = "9afcc4d7-bf5c-43de-8301-e0bf47b0444b"
        response = await async_client.get(
            f"/api/v1/templates/{builtin_id}",
            headers=admin_headers,
        )
        assert response.status_code == 200
        assert response.json()["is_builtin"] is True

        update = await async_client.patch(
            f"/api/v1/templates/{builtin_id}",
            json={"name": "No debe cambiar"},
            headers=admin_headers,
        )
        assert update.status_code == 403

        delete = await async_client.delete(
            f"/api/v1/templates/{builtin_id}",
            headers=admin_headers,
        )
        assert delete.status_code == 403


class TestTemplatesPermissions:
    """Test template access permissions."""

    @pytest.mark.asyncio
    async def test_admin_can_delete_template(self, async_client, admin_headers, sample_template):
        """Admin can delete templates."""
        response = await async_client.delete(
            f"/api/v1/templates/{sample_template.id}",
            headers=admin_headers,
        )

        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_especialista_cannot_delete_template(self, async_client, especialista_headers, sample_template):
        """Especialista cannot delete templates (only admin)."""
        response = await async_client.delete(
            f"/api/v1/templates/{sample_template.id}",
            headers=especialista_headers,
        )

        assert response.status_code == 403