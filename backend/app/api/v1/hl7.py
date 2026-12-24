from typing import List, Optional, Any, Dict
from uuid import UUID
from datetime import datetime
import hl7

from fastapi import APIRouter, Depends, HTTPException, Query, status, Request, Body
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_active_user, require_role, verify_hl7_api_key
from app.database import get_db
from app.models import HL7Message, Study, UserRole
from app.schemas import HL7MessageResponse

router = APIRouter()


def parse_hl7_to_dict(raw_bytes: bytes) -> Dict[str, Any]:
    """Parse HL7 message and return structured dict."""
    parsed = hl7.parse(raw_bytes)
    result = {"segments": []}
    
    for segment in parsed:
        seg_name = str(segment[0]).lstrip('\n\r') if segment else ""
        fields = []
        for i, field in enumerate(segment[1:], 1):
            if field is not None:
                # Handle components - field may have nested structure
                components = []
                if hasattr(field, '__iter__') and not isinstance(field, str):
                    for comp in field:
                        if hasattr(comp, '__iter__') and not isinstance(comp, str):
                            # Flatten nested components (e.g., [['PEREZ'], ['JUAN']])
                            for sub_comp in comp:
                                if sub_comp:
                                    components.append(str(sub_comp[0]) if isinstance(sub_comp, list) else str(sub_comp))
                        else:
                            components.append(str(comp))
                fields.append({
                    "index": i,
                    "value": str(field),
                    "components": components
                })
        result["segments"].append({
            "name": seg_name,
            "fields": fields
        })
    
    # Extract common fields
    msh = parsed.segment("MSH")
    if msh:
        result["msg_type"] = str(msh[9][0]) if msh[9] else "UNKNOWN"
        result["msg_control_id"] = str(msh[10]) if msh[10] else "UNKNOWN"
        result["sending_app"] = str(msh[3]) if msh[3] else ""
        result["receiving_app"] = str(msh[5]) if msh[5] else ""
    
    return result


@router.post("/parse", response_model=Dict[str, Any])
async def parse_hl7_message(
    raw_message: bytes = Body(..., media_type="application/hl7-v2", description="Raw HL7 message to parse"),
    current_user = Depends(get_current_active_user),
):
    """Parse raw HL7 message and return structured JSON. Useful for testing/debugging."""
    try:
        return parse_hl7_to_dict(raw_message)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error parsing HL7: {str(e)}")


@router.post("/inbound", status_code=status.HTTP_202_ACCEPTED)
async def receive_hl7_message(
    request: Request,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_hl7_api_key),
):
    """Receive HL7 message from PACS/HIS (e.g., XAVIA worklist, modality results)"""
    raw_message = await request.body()
    raw_text = raw_message.decode("utf-8", errors="replace")

    try:
        parsed = hl7.parse(raw_text)
        msg_type = str(parsed.segment("MSH")[9][0]) if parsed.segment("MSH") else "UNKNOWN"
        msg_control_id = str(parsed.segment("MSH")[10]) if parsed.segment("MSH") else "UNKNOWN"
    except Exception as e:
        msg_type = "UNKNOWN"
        msg_control_id = "UNKNOWN"

    # Store message
    hl7_msg = HL7Message(
        message_type=msg_type,
        message_control_id=msg_control_id,
        raw_message=raw_text,
        direction="inbound",
        status="received",
    )

    # Try to link to study via OBR-3 (Filler Order Number) or ORC-2 (Placer Order Number)
    try:
        obr = parsed.segment("OBR")
        if obr and obr[3]:
            filler_order = str(obr[3])
            result = await db.execute(select(Study).where(Study.accession_number == filler_order))
            study = result.scalar_one_or_none()
            if study:
                hl7_msg.study_id = study.id
    except Exception:
        pass

    db.add(hl7_msg)
    await db.commit()
    await db.refresh(hl7_msg)

    # Generate ACK
    ack = f"MSH|^~\\&|RADREPORT|HAMC|XAVIA|HAMC|{datetime.now().strftime('%Y%m%d%H%M%S')}||ACK|{msg_control_id}|P|2.5\rMSA|AA|{msg_control_id}\r"
    return ack


@router.get("", response_model=List[HL7MessageResponse])
async def list_hl7_messages(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    direction: Optional[str] = Query(None, pattern="^(inbound|outbound)$"),
    status: Optional[str] = Query(None),
    study_id: Optional[UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN, UserRole.ESPECIALISTA, UserRole.RESIDENTE))
):
    query = select(HL7Message).options(selectinload(HL7Message.study))
    if direction:
        query = query.where(HL7Message.direction == direction)
    if status:
        query = query.where(HL7Message.status == status)
    if study_id:
        query = query.where(HL7Message.study_id == study_id)
    query = query.offset(skip).limit(limit).order_by(HL7Message.received_at.desc())
    result = await db.execute(query)
    messages = result.scalars().all()
    return [HL7MessageResponse.model_validate(m) for m in messages]


@router.get("/{message_id}", response_model=HL7MessageResponse)
async def get_hl7_message(
    message_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN, UserRole.ESPECIALISTA, UserRole.RESIDENTE)),
):
    result = await db.execute(select(HL7Message).where(HL7Message.id == message_id))
    msg = result.scalar_one_or_none()
    if not msg:
        raise HTTPException(status_code=404, detail="Mensaje HL7 no encontrado")
    return HL7MessageResponse.model_validate(msg)


@router.post("/{message_id}/reprocess")
async def reprocess_hl7_message(
    message_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role("admin"))
):
    result = await db.execute(select(HL7Message).where(HL7Message.id == message_id))
    msg = result.scalar_one_or_none()
    if not msg:
        raise HTTPException(status_code=404, detail="Mensaje HL7 no encontrado")

    msg.status = "received"
    msg.error_message = None
    await db.commit()

    # TODO: Add to processing queue
    return {"message": "Mensaje encolado para reprocesamiento"}


# Outbound HL7 (ORU - Observation Result / MDM - Medical Document Management)
async def send_oru_report(db: AsyncSession, study_id: UUID) -> str:
    """Generate and send ORU^R01 message with report results"""
    from app.models import Study, Patient
    result = await db.execute(
        select(Study).options(selectinload(Study.patient)).where(Study.id == study_id)
    )
    study = result.scalar_one_or_none()
    if not study:
        raise ValueError("Estudio no encontrado")

    # Build ORU^R01
    now = datetime.now().strftime("%Y%m%d%H%M%S")
    msg_control_id = f"RADREPORT{now}"

    msh = f"MSH|^~\\&|RADREPORT|HAMC|HIS|HAMC|{now}||ORU^R01|{msg_control_id}|P|2.5"
    pid = f"PID|1||{study.patient.mrn}||{study.patient.last_name}^{study.patient.first_name}||{study.patient.birth_date.strftime('%Y%m%d') if study.patient.birth_date else ''}|{study.patient.sex or ''}"
    pv1 = f"PV1|1|O||||{study.referring_physician or ''}|||||||||||{study.accession_number}"
    orc = f"ORC|RE||{study.accession_number}|||||||{study.referring_physician or ''}"
    obr = f"OBR|1|{study.accession_number}|{study.accession_number}|{study.study_description or study.modality.value}|||{study.study_date.strftime('%Y%m%d%H%M%S') if study.study_date else now}|||{study.author.full_name if study.author else ''}||||||||||||||||F"
    obx = f"OBX|1|TX|||{study.report_text or ''}||||||F"

    oru_message = "\r".join([msh, pid, pv1, orc, obr, obx]) + "\r"

    # Store outbound message
    hl7_msg = HL7Message(
        study_id=study_id,
        message_type="ORU",
        message_control_id=msg_control_id,
        raw_message=oru_message,
        direction="outbound",
        status="sent",
    )
    db.add(hl7_msg)
    await db.commit()

    # TODO: Send via MLLP to HIS
    return oru_message