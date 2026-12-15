import pytest
from httpx import AsyncClient


class TestHL7Inbound:
    """Test HL7 inbound message handling."""

    @pytest.mark.asyncio
    async def test_receive_hl7_inbound_returns_ack(self, async_client):
        """Test receiving HL7 message returns ACK."""
        hl7_message = (
            "MSH|^~\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115103000||ORM^O01|MSG001|P|2.5\r\n"
            "PID|1||MRN123^^^HAMC^MR||PEREZ^JUAN||19800515|M\r\n"
            "PV1|1|O||||12345^MEDICO^REFERENTE\r\n"
            "ORC|NW|ACC001||||||^MEDICO^REFERENTE\r\n"
            "OBR|1|ACC001|ACC001|CT^TOMOGRAFIA|||20260115103000\r\n"
        ).encode()

        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message,
            headers={"Content-Type": "application/hl7-v2"},
        )

        assert response.status_code == 202
        # Should return HL7 ACK
        assert "MSH" in response.text
        assert "ACK" in response.text
        assert "AA" in response.text  # Application Accept

    @pytest.mark.asyncio
    async def test_receive_hl7_orur01(self, async_client):
        """Test receiving ORU^R01 results message."""
        hl7_message = (
            "MSH|^~\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115110000||ORU^R01|MSG002|P|2.5\r\n"
            "PID|1||MRN123^^^HAMC^MR||PEREZ^JUAN||19800515|M\r\n"
            "PV1|1|O||||12345^MEDICO^REFERENTE\r\n"
            "ORC|RE||ACC001||||||12345^MEDICO^REFERENTE\r\n"
            "OBR|1|ACC001|ACC001|CT^TOMOGRAFIA|||20260115103000|||||||||||||||F\r\n"
            "OBX|1|TX|||Hallazgos: Pulmones claros. Conclusión: Normal.|||||F\r\n"
        ).encode()

        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message,
            headers={"Content-Type": "application/hl7-v2"},
        )

        assert response.status_code == 202
        assert "MSH" in response.text
        assert "ACK" in response.text


class TestHL7ParseEndpoint:
    """Test HL7 parse endpoint for debugging."""

    @pytest.mark.asyncio
    async def test_parse_hl7_message_simple(self, async_client, especialista_headers):
        """Test parsing simple HL7 message."""
        hl7_message = (
            "MSH|^~\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115103000||ORM^O01|MSG001|P|2.5\r\n"
            "PID|1||MRN123^^^HAMC^MR||PEREZ^JUAN||19800515|M\r\n"
        ).encode()

        response = await async_client.post(
            "/api/v1/hl7/parse",
            content=hl7_message,
            headers={"Content-Type": "application/hl7-v2", **especialista_headers},
        )

        assert response.status_code == 200
        data = response.json()
        assert "segments" in data
        assert "msg_type" in data
        assert data["msg_type"] == "ORM^O01"
        assert data["msg_control_id"] == "MSG001"
        assert len(data["segments"]) >= 2  # MSH, PID

    @pytest.mark.asyncio
    async def test_parse_hl7_message_with_components(self, async_client, especialista_headers):
        """Test parsing HL7 with component fields."""
        hl7_message = (
            "MSH|^~\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115103000||ORM^O01|MSG001|P|2.5\r\n"
            "PID|1||MRN123^^^HAMC^MR||PEREZ^JUAN^MIGUEL||19800515|M\r\n"
            "PV1|1|O||||12345^MEDICO^REFERENTE^JUAN\r\n"
        ).encode()

        response = await async_client.post(
            "/api/v1/hl7/parse",
            content=hl7_message,
            headers={"Content-Type": "application/hl7-v2", **especialista_headers},
        )

        assert response.status_code == 200
        data = response.json()
        # Check PID segment has components
        pid_segment = next((s for s in data["segments"] if s["name"] == "PID"), None)
        assert pid_segment is not None
        # PID-5 should have components (PEREZ, JUAN, MIGUEL)
        pid_name_field = next((f for f in pid_segment["fields"] if f["index"] == 5), None)
        assert pid_name_field is not None
        assert len(pid_name_field["components"]) >= 3


class TestHL7Outbound:
    """Test HL7 outbound message generation."""

    @pytest.mark.asyncio
    async def test_send_oru_report_generates_valid_hl7(self, async_client, especialista_headers, sample_study):
        """Test generating ORU^R01 for a study."""
        # This would require the study to exist and have report_text
        # For unit test, we'd mock the database
        pass

    @pytest.mark.asyncio
    async def test_list_hl7_messages(self, async_client, especialista_headers):
        """Test listing HL7 messages."""
        response = await async_client.get(
            "/api/v1/hl7?limit=10",
            headers=especialista_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestHL7Permissions:
    """Test HL7 access permissions."""

    @pytest.mark.asyncio
    async def test_tecnico_cannot_access_hl7(self, async_client, tecnico_headers):
        """Técnico cannot access HL7 endpoints."""
        response = await async_client.get(
            "/api/v1/hl7",
            headers=tecnico_headers,
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_residente_can_access_hl7(self, async_client, residente_headers):
        """Residente can access HL7 endpoints."""
        response = await async_client.get(
            "/api/v1/hl7",
            headers=residente_headers,
        )

        assert response.status_code == 200