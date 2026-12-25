import json
from pathlib import Path
from uuid import UUID


CATALOG_DIR = Path(__file__).resolve().parents[2] / "app" / "data" / "radiology_templates"
EXPECTED_FILES = {"cr", "ct", "dx", "mg", "mr", "nm", "pt", "us"}
EXPECTED_SECTION_IDS = ["technique", "findings", "impression", "recommendations"]
EXPECTED_SECTION_LABELS = ["Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"]


def _catalog_records():
    records = []
    for path in sorted(CATALOG_DIR.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(payload, list), f"{path.name} must contain a JSON array"
        records.extend((path.stem, item) for item in payload)
    return records


def test_builtin_catalog_has_eight_modality_files_and_unique_valid_uuids():
    files = {path.stem for path in CATALOG_DIR.glob("*.json")}
    assert files == EXPECTED_FILES

    records = _catalog_records()
    ids = []
    for modality_file, item in records:
        parsed_id = str(UUID(item["id"]))
        assert parsed_id == item["id"].lower()
        assert item["modality"] == modality_file.upper()
        ids.append(parsed_id)

    assert len(records) == 543
    assert len(ids) == len(set(ids)) == 543


def test_every_builtin_template_has_the_stable_report_section_contract():
    records = _catalog_records()

    for modality_file, item in records:
        sections = item.get("sections") or []
        context = f"{modality_file}/{item.get('id')} ({item.get('name')})"
        assert [section.get("id") for section in sections] == EXPECTED_SECTION_IDS, context
        assert [section.get("label") for section in sections] == EXPECTED_SECTION_LABELS, context
        assert [section.get("order") for section in sections] == [0, 1, 2, 3], context
        assert [section.get("required") for section in sections] == [True, True, True, False], context
        assert all((section.get("placeholder") or "").strip() for section in sections), context
        assert all(not (section.get("default_text") or "").strip() for section in sections), context


def test_catalog_active_and_historical_counts_are_consistent():
    records = [item for _, item in _catalog_records()]
    active = [item for item in records if item.get("is_active", True)]
    inactive = [item for item in records if not item.get("is_active", True)]

    assert len(active) == 393
    assert len(inactive) == 150
    assert len(active) + len(inactive) == len(records)


def test_tanda_88_clinical_guardrails_remain_in_the_catalog():
    by_id = {item["id"]: item for _, item in _catalog_records()}

    salivary = by_id["84095270-71de-4483-82dc-c165e1c63f9c"]
    assert "sialografía convencional" in salivary["description"].lower()
    assert "sialografía us" not in salivary["name"].lower()

    shoulder = by_id["4f65a005-efd0-4006-bdd2-7600ce6f91cd"]
    assert "no caracteriza de forma completa el labrum" in shoulder["sections"][0]["placeholder"].lower()

    breast = by_id["5d7ac432-ba7f-43fa-95c7-10f03d0237d7"]
    assert "4b/4c/5/6" in breast["sections"][2]["placeholder"].lower()

    renal = by_id["195d715b-1c96-4b6c-b00a-c877dd8ee2eb"]
    assert "no asignar categoría bosniak" in renal["sections"][1]["placeholder"].lower()

    cervical_nodes = by_id["7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee"]
    assert "nunca a ganglios" in cervical_nodes["sections"][2]["placeholder"].lower()

def test_dxa_templates_follow_iscd_reporting_positions():
    by_id = {item["id"]: item for _, item in _catalog_records()}

    central = by_id["7477c241-938f-4ccc-a60b-dfbd0161036f"]
    assert central["is_active"] is True
    assert central["name"] == "Densitometría Ósea Central (DXA - Columna Lumbar / Cadera)"
    central_text = " ".join(section["placeholder"] for section in central["sections"]).lower()
    assert "mujeres posmenopáusicas y hombres ≥50 años" in central_text
    assert "mujeres premenopáusicas y hombres <50 años" in central_text
    assert "no incorporar vfa, tbs ni cuerpo total si no se realizaron" in central_text

    advanced = by_id["52590944-9bc6-40a6-b499-b77085428f12"]
    assert advanced["is_active"] is True
    assert "VFA" in advanced["name"] and "TBS" in advanced["name"]
    advanced_text = " ".join(section["placeholder"] for section in advanced["sections"]).lower()
    assert "adultos ≥40 años" in advanced_text
    assert "l1-l4 sin exclusiones" in advanced_text
    assert "artefacto estructural o patológico severo" in advanced_text
    assert "no debe determinar tratamiento por sí solo" in advanced_text
    assert "no informar cambio seriado de tbs" in advanced_text

