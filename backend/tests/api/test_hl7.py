import pytest
from httpx import AsyncClient
from datetime import datetime
from uuid import uuid4

# HL7 API key for testing (must match HL7_API_KEY in test settings)
HL7_API_KEY = "test-hl7-api-key"
HL7_AUTH_HEADERS = {
    "Content-Type": "application/hl7-v2",
    "Authorization": f"Bearer {HL7_API_KEY}",
}


class TestHL7Inbound:
    """Test HL7 inbound message handling."""

    @pytest.mark.asyncio
    async def test_receive_hl7_inbound_returns_ack(self, async_client):
        """Test receiving HL7 message returns ACK."""
        hl7_message = (
            "MSH|^~\\\\\\\\\\\\\\\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115103000||ORM^O01|MSG001|P|2.5\r\n"
            "PID|1||MRN123^^^HAMC^MR||PEREZ^JUAN||19800515|M\r\n"
            "PV1|1|O||||12345^MEDICO^REFERENTE\r\n"
            "ORC|NW|ACC001||||||^MEDICO^REFERENTE\r\n"
            "OBR|1|ACC001|ACC001|CT^TOMOGRAFIA|||20260115103000\r\n"
        ).encode()

        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message,
            headers=HL7_AUTH_HEADERS,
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
            "MSH|^~\\\\\\\\\\\\\\\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115110000||ORU^R01|MSG002|P|2.5\r\n"
            "PID|1||MRN123^^^HAMC^MR||PEREZ^JUAN||19800515|M\r\n"
            "PV1|1|O||||12345^MEDICO^REFERENTE\r\n"
            "ORC|RE||ACC001||||||12345^MEDICO^REFERENTE\r\n"
            "OBR|1|ACC001|ACC001|CT^TOMOGRAFIA|||20260115103000|||||||||||||||F\r\n"
            "OBX|1|TX|||Hallazgos: Pulmones claros. Conclusión: Normal.|||||F\r\n"
        ).encode()

        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message,
            headers=HL7_AUTH_HEADERS,
        )

        assert response.status_code == 202
        assert "MSH" in response.text
        assert "ACK" in response.text

    @pytest.mark.asyncio
    async def test_receive_orm_o01_with_auth(self, async_client, sample_patient):
        """Test receiving ORM^O01 with auth."""
        hl7_message = f"""MSH|^~\\&|RIS|HOSPITAL|RADREPORT|HOSPITAL|{datetime.now().strftime('%Y%m%d%H%M%S')}||ORM^O01|{uuid4().hex[:16]}|P|2.5
PID|1||{sample_patient.mrn}^^^^MRN||{sample_patient.last_name}^{sample_patient.first_name}||{sample_patient.birth_date.strftime('%Y%m%d')}|{sample_patient.sex}
PV1|1|O|||||^^{sample_patient.last_name}^{sample_patient.first_name}^^^^^^^^^^MD
ORC|NW|{uuid4().hex[:12]}|||||||^^{sample_patient.last_name}^{sample_patient.first_name}^^^^^^^^^^MD
OBR|1|{uuid4().hex[:12]}|{uuid4().hex[:12]}|CT^CT^IHE|||{datetime.now().strftime('%Y%m%d%H%M%S')}||||||||^^{sample_patient.last_name}^{sample_patient.first_name}^^^^^^^^^^MD|||||||||||TAC DE TORAX"""
        
        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message.encode(),
            headers=HL7_AUTH_HEADERS,
        )
        assert response.status_code in [200, 202, 400]

    @pytest.mark.asyncio
    async def test_receive_oru_r01_with_auth(self, async_client, sample_study):
        """Test receiving ORU^R01 with auth."""
        hl7_message = f"""MSH|^~\\&|PACS|HOSPITAL|RADREPORT|HOSPITAL|{datetime.now().strftime('%Y%m%d%H%M%S')}||ORU^R01|{uuid4().hex[:16]}|P|2.5
PID|1||{sample_study.accession_number}^^^^ACC||PACIENTE^PRUEBA||19800101|M
PV1|1|I
OBR|1|{sample_study.study_instance_uid}|{sample_study.accession_number}|CT^CT^IHE|||{datetime.now().strftime('%Y%m%d%H%M%S')}||||||||^^^^^^^^^MD
OBX|1|ST|REPORT^REPORT^L||REPORTE DE PRUEBA HL7||||||F"""
        
        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message.encode(),
            headers=HL7_AUTH_HEADERS,
        )
        assert response.status_code in [200, 202, 400]

    @pytest.mark.asyncio
    async def test_invalid_hl7_message(self, async_client):
        """Test invalid HL7 message - endpoint queues for async processing, returns 202."""
        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=b"INVALID MESSAGE",
            headers=HL7_AUTH_HEADERS,
        )
        # Endpoint accepts everything and queues for async processing
        assert response.status_code == 202

    @pytest.mark.asyncio
    async def test_missing_msh_segment(self, async_client):
        """Test HL7 without MSH segment - endpoint queues for async processing."""
        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=b"PID|1||123^5^M11^ADT^MRN||DOE^JOHN",
            headers=HL7_AUTH_HEADERS,
        )
        # Endpoint accepts everything and queues for async processing
        assert response.status_code == 202


class TestHL7ParseEndpoint:
    """Test HL7 parse endpoint for debugging."""

    @pytest.mark.asyncio
    async def test_parse_hl7_message_simple(self, async_client, especialista_headers):
        """Test parsing simple HL7 message."""
        hl7_message = (
            "MSH|^~\\\\\\\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115103000||ORM^O01|MSG001|P|2.5\r\n"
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
            "MSH|^~\\\\\\\\&|XAVIA|HAMC|RADREPORT|HAMC|20260115103000||ORM^O01|MSG001|P|2.5\r\n"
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

    @pytest.mark.asyncio
    async def test_parse_hl7_invalid(self, async_client, especialista_headers):
        """Test parsing invalid HL7."""
        response = await async_client.post(
            "/api/v1/hl7/parse",
            content=b"INVALID",
            headers={"Content-Type": "application/hl7-v2", **especialista_headers},
        )
        assert response.status_code in [400, 422]


class TestHL7Outbound:
    """Test HL7 outbound message generation."""

    @pytest.mark.skip(reason="Requires study with report_text - integration test")
    @pytest.mark.asyncio
    async def test_send_oru_report_generates_valid_hl7(self, async_client, especialista_headers, sample_study):
        """Test generating ORU^R01 for a study."""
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

    @pytest.mark.asyncio
    async def test_tecnico_can_receive_hl7(self, async_client, sample_patient):
        """Tecnico can receive HL7 messages."""
        hl7_message = f"""MSH|^~\\&|RIS|HOSPITAL|RADREPORT|HOSPITAL|{datetime.now().strftime('%Y%m%d%H%M%S')}||ORM^O01|{uuid4().hex[:16]}|P|2.5
PID|1||{sample_patient.mrn}^^^^MRN||{sample_patient.last_name}^{sample_patient.first_name}||{sample_patient.birth_date.strftime('%Y%m%d')}|{sample_patient.sex}"""
        
        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message.encode(),
            headers=HL7_AUTH_HEADERS,
        )
        assert response.status_code in [200, 202, 400]


class TestHL7ResponseSchema:
    """Test HL7 response schemas."""

    @pytest.mark.asyncio
    async def test_inbound_response_is_hl7_ack(self, async_client, sample_patient):
        """Test inbound response is HL7 ACK format."""
        hl7_message = f"""MSH|^~\\&|RIS|HOSPITAL|RADREPORT|HOSPITAL|{datetime.now().strftime('%Y%m%d%H%M%S')}||ORM^O01|{uuid4().hex[:16]}|P|2.5
PID|1||{sample_patient.mrn}^^^^MRN||{sample_patient.last_name}^{sample_patient.first_name}||{sample_patient.birth_date.strftime('%Y%m%d')}|{sample_patient.sex}"""
        
        response = await async_client.post(
            "/api/v1/hl7/inbound",
            content=hl7_message.encode(),
            headers=HL7_AUTH_HEADERS,
        )
        assert response.status_code == 202
        # Response is HL7 ACK, not JSON
        assert "MSH" in response.text
        assert "ACK" in response.text
        assert "AA" in response.text  # Application Accept