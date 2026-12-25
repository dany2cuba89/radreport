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

    assert len(records) == 567
    assert len(ids) == len(set(ids)) == 567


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

    assert len(active) == 410
    assert len(inactive) == 157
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

def test_tanda_93_removes_generic_normal_defaults_from_radiography_and_hsg():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    reviewed_ids = [
        "a33d93bb-071f-4b6d-8eff-664c4a616cee",
        "a181ce5d-6d27-41c5-8ed7-b95aba359fbf",
        "8abc3ff0-6958-4866-bcde-fccdd2f7c825",
        "ee08946c-9d41-4c1e-a3ce-ffc64ddb46d8",
        "b47e3489-0a69-4e42-8573-ea5677b91db5",
        "2bd7920e-6fa6-41a0-875e-12eeae8a3793",
        "fba69f10-3f15-4a06-820d-fe12433d3819",
        "26fda4b0-73b4-45be-a0f7-ab87847abe5c",
        "fe22a51e-7ad6-4e52-a79f-55f0b8df9410",
        "5ca1e76b-86a2-40a0-b1b8-ab856a4dd474",
        "ae073379-7025-4faa-8b12-c95ff93033bc",
    ]
    for template_id in reviewed_ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        text = " ".join(section["placeholder"] for section in item["sections"]).lower()
        assert "estudio realizado según protocolo estándar" not in text
        assert "sin fracturas vertebrales" not in text

    hsg = by_id["2bd7920e-6fa6-41a0-875e-12eeae8a3793"]
    hsg_text = " ".join(section["placeholder"] for section in hsg["sections"]).lower()
    assert "trompa derecha" in hsg_text and "trompa izquierda" in hsg_text
    assert "intravasación" in hsg_text
    assert "exclusión de embarazo" in hsg_text

    kub = by_id["ae073379-7025-4faa-8b12-c95ff93033bc"]
    kub_text = " ".join(section["placeholder"] for section in kub["sections"]).lower()
    assert "no excluye litiasis" in kub_text

def test_tanda_94_removes_unverified_normal_claims_from_vascular_and_ct_reports():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    expected = [
        "02b045b8-e65e-4b27-911d-e9a3d72727df",
        "61e51638-b257-455e-8424-a521504e0296",
        "de928483-be4b-4be0-a667-39589f5b3306",
        "2e8635f3-37d3-4166-ab8d-a64e3cf4e83e",
        "acf53a02-3acf-4186-a457-a3be38a69fdf",
        "6d2a5247-290e-4dfb-97d1-ce7d36050eb2",
        "cf8d1d77-42b2-4917-ac71-f12888030d39",
        "39006ba9-430a-4231-bf07-73255a8b3ab9",
    ]
    for template_id in expected:
        item = by_id[template_id]
        assert item["is_active"] is (template_id not in {expected[0], expected[1]})
        assert all((section["placeholder"] or "").strip() for section in item["sections"])

    lymph = " ".join(s["placeholder"] for s in by_id[expected[0]]["sections"]).lower()
    assert "no declarar normalidad" in lymph
    aorto = " ".join(s["placeholder"] for s in by_id[expected[1]]["sections"]).lower()
    assert "no afirmar permeabilidad" in aorto
    caverno = " ".join(s["placeholder"] for s in by_id[expected[2]]["sections"]).lower()
    assert "no fijar dosis, presiones o flujos universales" in caverno
    phallo = " ".join(s["placeholder"] for s in by_id[expected[3]]["sections"]).lower()
    assert "no inferir fuga venosa" in phallo
    spinal = " ".join(s["placeholder"] for s in by_id[expected[4]]["sections"]).lower()
    assert "no concluir normalidad de pedículos no cateterizados" in spinal
    colon = " ".join(s["placeholder"] for s in by_id[expected[5]]["sections"]).lower()
    assert "no declarar ausencia de pólipos en segmentos no evaluables" in colon
    head = " ".join(s["placeholder"] for s in by_id[expected[6]]["sections"]).lower()
    assert "no se precargan" in by_id[expected[6]]["description"].lower()
    assert "hemorragia" in head and "efecto de masa" in head
    face = " ".join(s["placeholder"] for s in by_id[expected[7]]["sections"]).lower()
    assert "no declarar normales estructuras fuera del campo" in face

def test_tanda_94_procedure_specific_templates_do_not_preload_normal_findings():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "02b045b8-e65e-4b27-911d-e9a3d72727df",
        "61e51638-b257-455e-8424-a521504e0296",
        "de928483-be4b-4be0-a667-39589f5b3306",
        "2e8635f3-37d3-4166-ab8d-a64e3cf4e83e",
        "acf53a02-3acf-4186-a457-a3be38a69fdf",
        "6d2a5247-290e-4dfb-97d1-ce7d36050eb2",
        "cf8d1d77-42b2-4917-ac71-f12888030d39",
        "39006ba9-430a-4231-bf07-73255a8b3ab9",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is (template_id not in {ids[0], ids[1]})
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    lymph = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    assert "territorio efectivamente opacificado" in lymph
    aorto = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    assert "no afirmar permeabilidad" in aorto
    caverno = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    assert "cavernosometría" in caverno and "cavernosografía" in caverno
    phallo = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    assert "no inferir fuga venosa" in phallo
    spinal = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "pedículos no cateterizados" in spinal
    colon = " ".join(s["placeholder"] for s in by_id[ids[5]]["sections"]).lower()
    assert "no declarar ausencia de pólipos en segmentos no evaluables" in colon
    assert "c-rads" in colon and "calidad técnica" in colon
    head = " ".join(s["placeholder"] for s in by_id[ids[6]]["sections"]).lower()
    assert "parénquima supratentorial" in head and "hemorragia" in head
    face = " ".join(s["placeholder"] for s in by_id[ids[7]]["sections"]).lower()
    assert "no declarar normales estructuras fuera del campo" in face

def test_tanda_95_mri_and_dmsa_recommendations_are_not_automatic_management_orders():
    records = _catalog_records()
    by_id = {item["id"]: item for _, item in records}
    reviewed = [
        "b969d09d-d5e5-42f0-bc5a-be309edcc857",
        "4485e17c-dbcc-4cf4-aa77-f9428ba73f7d",
        "b04a19ef-8738-423f-a416-57b2ff9d0938",
        "a82bc5f4-8882-4eab-a5e0-833ab3e4d1b1",
        "8fa79cf2-1624-4aba-84e2-4bf3b6c28d95",
        "44c0ec85-c107-45bd-b0b4-030b11fee599",
        "cf0ff502-8a6a-4421-ab12-ba65e32dd63d",
        "c7c9ef86-891f-43f3-8bc7-16cf83ceb66a",
        "c98e4348-63e0-4360-b932-505b838aa283",
        "7128d087-e578-4489-9503-2c182bfe2b6a",
        "e21a6a10-9c3d-4a5b-8f21-001000000005",
    ]
    for template_id in reviewed:
        text = by_id[template_id]["sections"][3]["placeholder"].lower()
        assert any(term in text for term in ("automáticamente", "individualizarse", "depende", "corresponden al equipo", "no indicar", "no recomendar", "no prescribir"))

    ms = by_id["b04a19ef-8738-423f-a416-57b2ff9d0938"]["sections"][3]["placeholder"].lower()
    assert "no fijar 6–12 meses" in ms
    tumor = by_id["a82bc5f4-8882-4eab-a5e0-833ab3e4d1b1"]["sections"][3]["placeholder"].lower()
    assert "no inferir biopsia" in tumor
    prostate = by_id["c98e4348-63e0-4360-b932-505b838aa283"]["sections"][3]["placeholder"].lower()
    assert "no indicar biopsia" in prostate
    dmsa = by_id["e21a6a10-9c3d-4a5b-8f21-001000000005"]["sections"][3]["placeholder"].lower()
    assert "al menos 6 meses" in dmsa

def test_tanda_107_separates_transcranial_doppler_indications():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    general = by_id["ec84a895-f0d1-4ceb-bb37-3718b4faa763"]
    vasospasm = by_id["d890fa99-e3ab-431c-ae38-e4cd8566b349"]
    shunt = by_id["d7e8f901-2345-4b67-8c90-e1f2a3b4c5d6"]
    sickle = by_id["f1a0c006-0001-4000-8000-000000000007"]

    assert general["name"] == "Doppler Transcraneal de Flujo Arterial Intracraneal (Estudio Hemodinámico)"
    assert "vasoespasmo" in vasospasm["name"].lower() and "hsa" in vasospasm["name"].lower()
    assert "microburbujas" in shunt["name"].lower()
    assert "drepanocitosis" in sickle["name"].lower()
    assert "no intercambiar umbrales" in sickle["sections"][0]["placeholder"].lower()
    assert "relación de lindegaard" in vasospasm["sections"][1]["placeholder"].lower()
    assert "no localiza por sí solo origen intracardíaco vs intrapulmonar" in shunt["sections"][1]["placeholder"].lower()
    assert all(not (section["default_text"] or "").strip() for item in (general, vasospasm, shunt, sickle) for section in item["sections"])


def test_tanda_106_retires_generic_pelvic_oncology_ct_and_clarifies_single_phase_protocol():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    retired = by_id["1b7134cb-e4b6-4a2e-8a6d-52a27be5beb0"]
    single_phase = by_id["2b51055a-5838-486c-9e23-359e9ae2beec"]

    assert retired["is_active"] is False
    assert "plantilla histórica inactiva" in retired["description"].lower()
    assert "estadificación abdominopélvica" in retired["description"].lower()
    assert single_phase["is_active"] is True
    technique = single_phase["sections"][0]["placeholder"].lower()
    findings = single_phase["sections"][1]["placeholder"].lower()
    assert "única fase postcontraste" in technique
    assert "no asumir fase sin contraste" in technique
    assert "no extrapolar hallazgos al abdomen no incluido" in findings
    assert "no neumoperitoneo" not in findings


def test_tanda_105_retires_legacy_splenoportography_and_adds_transsplenic_portography():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    legacy = by_id["59e12175-5ab3-4fcb-8150-d43a88c47eba"]
    transsplenic = by_id["f1a0c005-0005-4000-8000-000000000001"]

    assert legacy["is_active"] is False
    assert "plantilla histórica inactiva" in legacy["description"].lower()
    assert transsplenic["is_active"] is True
    assert transsplenic["name"] == "Portografía Transesplénica Percutánea (Acceso Portal Directo / Intervención)"
    assert "no equivale a la antigua esplenoportografía" in transsplenic["description"].lower()

    technique = transsplenic["sections"][0]["placeholder"].lower()
    findings = transsplenic["sections"][1]["placeholder"].lower()
    impression = transsplenic["sections"][2]["placeholder"].lower()
    recommendations = transsplenic["sections"][3]["placeholder"].lower()
    assert "guiado por ecografía" in technique and "cierre del trayecto" in technique
    assert "vena mesentérica superior" in findings and "hemoperitoneo" in findings
    assert "no medidos" in impression
    assert "vigilancia hemostática" in recommendations
    assert "no indicar automáticamente" in recommendations
    assert all(not (section["default_text"] or "").strip() for section in transsplenic["sections"])


def test_tanda_104_separates_aortoiliac_angiography_from_lower_limb_runoff():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    retired = by_id["61e51638-b257-455e-8424-a521504e0296"]
    aortoiliac = by_id["f1a0c005-0004-4000-8000-000000000001"]
    runoff = by_id["d2b8c0d4-3f50-4b71-9c23-6d8e0f1a2b34"]

    assert retired["is_active"] is False
    assert "plantilla paraguas histórica retirada" in retired["description"].lower()
    assert aortoiliac["is_active"] is True
    assert aortoiliac["name"] == "Arteriografía Aortoilíaca Diagnóstica (Inflow / Estenosis / Gradiente)"
    assert runoff["is_active"] is True
    assert "runoff" in runoff["name"].lower()
    assert aortoiliac["id"] != runoff["id"]
    assert aortoiliac["body_part"] == "AORTA ABDOMINAL / ARTERIAS ILÍACAS"

    inflow_text = " ".join(section["placeholder"] for section in aortoiliac["sections"]).lower()
    runoff_text = " ".join(section["placeholder"] for section in runoff["sections"]).lower()
    assert "gradiente translesional" in inflow_text
    assert "no asumir runoff distal" in inflow_text
    assert "arterias del pie" in runoff_text
    assert "no asumir evaluación bilateral" in runoff["description"].lower()
    assert "no usar como cribado inicial rutinario" in aortoiliac["sections"][3]["placeholder"].lower()
    assert all(not (section["default_text"] or "").strip() for item in (aortoiliac, runoff) for section in item["sections"])


def test_tanda_103_separates_pedal_and_intranodal_lymphangiography():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    retired = by_id["02b045b8-e65e-4b27-911d-e9a3d72727df"]
    pedal = by_id["f1a0c005-0003-4000-8000-000000000001"]
    intranodal = by_id["f1a0c005-0003-4000-8000-000000000002"]

    assert retired["is_active"] is False
    assert "plantilla paraguas histórica retirada" in retired["description"].lower()
    assert pedal["name"] == "Linfangiografía Transpedal Convencional (Canulación de Linfáticos del Pie)"
    assert intranodal["name"] == "Linfangiografía Intranodal Ecoguiada (Punción Ganglionar)"
    assert pedal["id"] != intranodal["id"]
    assert pedal["body_part"] == intranodal["body_part"] == "LINFÁTICOS"

    pedal_text = " ".join(section["placeholder"] for section in pedal["sections"]).lower()
    nodal_text = " ".join(section["placeholder"] for section in intranodal["sections"]).lower()
    assert "canulación" in pedal_text and "pie" in pedal_text
    assert "punción" in nodal_text and "ecográfica" in nodal_text
    assert "no es la vía intranodal" in pedal["description"].lower()
    assert "no requiere disección/canulación" in intranodal["description"].lower()
    assert all(not (section["default_text"] or "").strip() for item in (pedal, intranodal) for section in item["sections"])


def test_tanda_102_separates_cavernosometry_from_cavernosography():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    combined = by_id["de928483-be4b-4be0-a667-39589f5b3306"]
    cavernosometry = by_id["f1a0c005-0002-4000-8000-000000000001"]
    cavernosography = by_id["f1a0c005-0002-4000-8000-000000000002"]

    assert combined["name"] == "Estudio DICC Combinado (Cavernosometría + Cavernosografía Dinámica)"
    assert "combinado" in combined["description"].lower()
    assert cavernosometry["name"] == "Cavernosometría Dinámica (Presión / Flujo Intracavernoso)"
    assert cavernosography["name"] == "Cavernosografía Dinámica (Venografía de Cuerpos Cavernosos)"
    assert cavernosometry["id"] != cavernosography["id"]
    assert cavernosometry["body_part"] == cavernosography["body_part"] == "PENE / CUERPOS CAVERNOSOS"

    manometry = " ".join(section["placeholder"] for section in cavernosometry["sections"]).lower()
    venography = " ".join(section["placeholder"] for section in cavernosography["sections"]).lower()
    assert "presión intracavernosa" in manometry and "flujo" in manometry
    assert "no incluye venografía" in cavernosometry["description"].lower()
    assert "vías de drenaje" in venography and "sitio" in venography
    assert "no incluye medición manométrica" in cavernosography["description"].lower()
    assert "no emitir indicación automática" in cavernosometry["sections"][3]["placeholder"].lower()
    assert all(not (section["default_text"] or "").strip() for item in (cavernosometry, cavernosography) for section in item["sections"])


def test_tanda_101_separates_native_aortic_disease_cta_from_traumatic_aortic_injury():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    native = by_id["98e0af4b-721c-4a43-8275-c1b054547599"]
    trauma = by_id["f1a0c003-0001-4000-8000-000000000014"]

    assert native["name"] == "Angio-TC de Aorta Torácica Nativa (Aneurisma / Síndrome Aórtico Agudo)"
    assert trauma["name"] == "Angio-TC de Aorta Torácica en Trauma (Lesión Aórtica Cerrada)"
    assert "lesión aórtica cerrada" not in native["description"].lower()
    assert "traumática" in trauma["description"].lower()
    trauma_text = " ".join(section["placeholder"] for section in trauma["sections"]).lower()
    assert "fase arterial" in trauma_text
    assert "istmo" in trauma_text and "pseudoaneurisma" in trauma_text
    assert "extravasación" in trauma_text and "hematoma mediastínico" in trauma_text
    assert all(not (section["default_text"] or "").strip() for section in trauma["sections"])


def test_tanda_100_separates_native_abdominal_aorta_ct_from_post_evar_surveillance():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    native = by_id["dd8a2d08-82af-41cc-9a20-1613700bea82"]
    evar = by_id["f1a0c003-0001-4000-8000-000000000013"]

    assert native["name"] == "Angio-TC de Aorta Abdominal Nativa (Aneurisma / Disección / Planificación)"
    assert evar["name"] == "Angio-TC de Aorta Abdominal Post-EVAR (Seguimiento / Endofuga)"
    assert "endofuga" not in native["description"].lower()
    assert "post-evar" in evar["description"].lower()

    native_text = " ".join(section["placeholder"] for section in native["sections"]).lower()
    evar_text = " ".join(section["placeholder"] for section in evar["sections"]).lower()
    assert "aorta abdominal nativa" in native["sections"][0]["placeholder"].lower()
    assert "fases" in evar_text and "endofuga" in evar_text
    assert "volumen" in evar_text and "dispositivo" in evar_text
    assert "una sola fase arterial excluye endofuga" in evar_text
    assert "no imponer intervalos de seguimiento automáticos" in evar["sections"][3]["placeholder"].lower()
    assert all(not (section["default_text"] or "").strip() for section in evar["sections"])


def test_tanda_99_replaces_generic_extremity_ct_with_anatomy_specific_templates():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    retired = by_id["c7b627cb-ef1a-444a-a263-c77d642c49c1"]
    assert retired["is_active"] is False
    assert "plantilla paraguas histórica retirada" in retired["description"].lower()

    expected = {
        "f1a0c003-0001-4000-8000-000000000005": "TC de Hombro sin Contraste (Fractura / Trauma Óseo)",
        "f1a0c003-0001-4000-8000-000000000006": "TC de Codo sin Contraste (Fractura / Trauma Óseo)",
        "f1a0c003-0001-4000-8000-000000000007": "TC de Muñeca sin Contraste (Fractura / Carpo)",
        "f1a0c003-0001-4000-8000-000000000008": "TC de Mano sin Contraste (Fractura / Lesión Ósea)",
        "f1a0c003-0001-4000-8000-000000000009": "TC de Cadera sin Contraste (Fractura / Trauma Óseo)",
        "f1a0c003-0001-4000-8000-000000000010": "TC de Rodilla sin Contraste (Fractura / Meseta Tibial)",
        "f1a0c003-0001-4000-8000-000000000011": "TC de Tobillo sin Contraste (Fractura / Mortaja)",
        "f1a0c003-0001-4000-8000-000000000012": "TC de Pie sin Contraste (Fractura / Lisfranc / Retropié)",
    }
    for template_id, name in expected.items():
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item["name"] == name
        assert item["body_part"] in {
            "HOMBRO", "CODO", "MUÑECA", "MANO", "CADERA", "RODILLA", "TOBILLO", "PIE"
        }
        assert len(item["sections"]) == 4
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])
        text = " ".join(section["placeholder"] for section in item["sections"]).lower()
        assert "sin contraste iv" in text
        assert "radiografías" in text
        assert "no" in text


def test_tanda_98_separates_maxillofacial_and_orbital_ct_protocols():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    maxillofacial_noncontrast = by_id["39006ba9-430a-4231-bf07-73255a8b3ab9"]
    orbital_noncontrast = by_id["f1a0c003-0001-4000-8000-000000000003"]
    maxillofacial_contrast = by_id["a9c3708f-bcdd-4b9a-84c5-f097fdfd87e1"]
    orbital_contrast = by_id["f1a0c003-0001-4000-8000-000000000004"]

    assert maxillofacial_noncontrast["name"] == "TC Maxilofacial sin Contraste (Trauma / Fractura)"
    assert orbital_noncontrast["name"] == "TC de Órbitas sin Contraste (Trauma / Cuerpo Extraño)"
    assert maxillofacial_contrast["name"] == "TC Maxilofacial con Contraste IV (Infección / Masa)"
    assert orbital_contrast["name"] == "TC de Órbitas con Contraste IV (Celulitis / Absceso / Masa)"

    face_text = " ".join(section["placeholder"] for section in maxillofacial_noncontrast["sections"]).lower()
    orbit_text = " ".join(section["placeholder"] for section in orbital_noncontrast["sections"]).lower()
    orbit_contrast_text = " ".join(section["placeholder"] for section in orbital_contrast["sections"]).lower()
    assert "sin contraste iv" in maxillofacial_noncontrast["sections"][0]["placeholder"].lower()
    assert "sin contraste iv" in orbital_noncontrast["sections"][0]["placeholder"].lower()
    assert "cuerpo extraño radiopaco" in orbit_text
    assert "no excluir lesión" in orbit_text
    assert "absceso" in orbit_contrast_text and "contraste" in orbit_contrast_text
    assert "maxilar" in face_text and "mandíbula" in face_text
    assert "campo orbitario" in orbital_contrast["description"].lower()
    assert all(item["is_active"] for item in (
        maxillofacial_noncontrast, orbital_noncontrast, maxillofacial_contrast, orbital_contrast
    ))
    assert all(
        not (section["default_text"] or "").strip()
        for item in (maxillofacial_noncontrast, orbital_noncontrast, maxillofacial_contrast, orbital_contrast)
        for section in item["sections"]
    )


def test_tanda_96_mastoid_and_ct_templates_do_not_preload_normal_anatomy():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "2c6e5d2c-a0ed-45fe-99b7-fe5ae6a61ca9",
        "d4ee5551-c158-4958-8cc6-725ecf0200ce",
        "d0ece97e-97e6-4cf3-955e-6a87189c67d8",
        "619a4de5-eac0-4674-8049-41e6819f102a",
        "41744b66-d5f1-4152-a7b0-2b18bcdcf5a8",
        "404ba098-fbe4-4168-9ff7-f87e746b17d1",
        "fa0975c1-e460-4e61-b8c1-f1ddf0c35cad",
        "67323a6b-6fc2-483b-8174-d6966cff554d",
        "09ec57ae-3d1c-4035-b992-0630996ca8f1",
        "8427e723-1925-4a85-aad6-5ed42a56ad34",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])

    mastoid = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    assert "limitado" in by_id[ids[0]]["description"].lower()
    assert "no afirmar integridad" in mastoid
    myelo = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    assert "no describir mielografía si no se administró" in myelo
    spectral = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    assert "mapas de yodo" in spectral and "hemorragia" in spectral
    neck = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    assert "no declarar permeabilidad vascular" in neck
    mediastinum = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no asignar histología" in mediastinum
    pelvis = " ".join(s["placeholder"] for s in by_id[ids[5]]["sections"]).lower()
    assert "no declarar órganos pélvicos normales" in pelvis
    sella = " ".join(s["placeholder"] for s in by_id[ids[6]]["sections"]).lower()
    assert "no diagnosticar microadenoma" in sella
    trauma = " ".join(s["placeholder"] for s in by_id[ids[7]]["sections"]).lower()
    assert "no concluir ausencia de taponamiento" in trauma
    lung = " ".join(s["placeholder"] for s in by_id[ids[8]]["sections"]).lower()
    assert "lung-rads" in by_id[ids[8]]["description"].lower() and "v2026" in by_id[ids[8]]["description"].lower()
    assert "estudio es incompleto" in lung
    chest = " ".join(s["placeholder"] for s in by_id[ids[9]]["sections"]).lower()
    assert "no inferir permeabilidad vascular" in chest

def test_tanda_97_nonangiographic_ct_and_prostate_mri_do_not_assert_unseen_findings():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    spine = " ".join(s["placeholder"] for s in by_id["10e7264a-c7b5-4995-8e98-a5a655ad8dd5"]["sections"]).lower()
    assert "no afirmar ausencia de masas" in spine
    head = by_id["a80b9f54-8323-4010-a535-6babea61cd23"]
    head_text = " ".join(s["placeholder"] for s in head["sections"]).lower()
    assert "no equivale a angio-tc" in head["description"].lower()
    assert "no evaluables para permeabilidad" in head_text
    assert "no concluir ausencia de trombosis venosa" in head_text
    prostate = " ".join(s["placeholder"] for s in by_id["c98e4348-63e0-4360-b932-505b838aa283"]["sections"]).lower()
    assert "ganglios pélvicos" in prostate
    assert "no afirmar ausencia de adenopatías" in prostate

def test_tanda_107_separates_transcranial_doppler_indications():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    general = by_id["ec84a895-f0d1-4ceb-bb37-3718b4faa763"]
    vasospasm = by_id["d890fa99-e3ab-431c-ae38-e4cd8566b349"]
    shunt = by_id["d7e8f901-2345-4b67-8c90-e1f2a3b4c5d6"]
    sickle = by_id["f1a0c006-0001-4000-8000-000000000007"]

    assert general["name"] == "Doppler Transcraneal de Flujo Arterial Intracraneal (Estudio Hemodinámico)"
    assert "vasoespasmo" in vasospasm["name"].lower() and "hsa" in vasospasm["name"].lower()
    assert "microburbujas" in shunt["name"].lower()
    assert "drepanocitosis" in sickle["name"].lower()
    assert "no intercambiar umbrales" in sickle["sections"][0]["placeholder"].lower()
    assert "relación de lindegaard" in vasospasm["sections"][1]["placeholder"].lower()
    assert "no localiza por sí solo origen intracardíaco vs intrapulmonar" in shunt["sections"][1]["placeholder"].lower()
    assert all(
        not (section["default_text"] or "").strip()
        for item in (general, vasospasm, shunt, sickle)
        for section in item["sections"]
    )


def test_tanda_108_pelvic_iliac_cta_is_not_mislabeled_as_full_runoff():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    pelvic = by_id["2c4c884b-8d07-4f34-9935-7fa7b198eb9a"]
    extended = by_id["5c095ef1-59a4-4d2b-8b91-38ef4571b114"]

    assert pelvic["is_active"] is True
    assert pelvic["name"] == "Angio-TC de Pelvis e Ilíacas (Evaluación Vascular Dirigida)"
    assert "no incluye por defecto" in pelvic["description"].lower()
    technique = pelvic["sections"][0]["placeholder"].lower()
    findings = pelvic["sections"][1]["placeholder"].lower()
    impression = pelvic["sections"][2]["placeholder"].lower()
    assert "no asumir cobertura" in technique
    assert "no precargar normalidad" in findings
    assert "no asignar rutherford" in impression
    assert extended["is_active"] is True
    assert "femoropoplíteo" in extended["name"].lower()
    assert all(not (section["default_text"] or "").strip() for section in pelvic["sections"])


def test_tanda_109_gastric_emptying_solid_liquid_and_dual_phase_are_separate():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    umbrella = by_id["e21a6a10-9c3d-4a5b-8f21-001000000001"]
    solid = by_id["f1a0c00a-0001-4000-8000-000000000001"]
    liquid = by_id["f1a0c00a-0001-4000-8000-000000000002"]
    dual = by_id["f1a0c00a-0001-4000-8000-000000000003"]

    assert umbrella["is_active"] is False
    assert "paraguas histórica retirada" in umbrella["description"].lower()
    assert solid["is_active"] and "sólida" in solid["name"].lower()
    assert liquid["is_active"] and "líquida" in liquid["name"].lower()
    assert dual["is_active"] and "dual" in dual["name"].lower()
    assert "no aplicar sus referencias" in solid["description"].lower()
    assert "no aplicar umbrales de comida sólida" in liquid["sections"][1]["placeholder"].lower()
    assert "no intercambiar umbrales" in dual["sections"][1]["placeholder"].lower()
    assert all(not (section["default_text"] or "").strip() for item in (solid, liquid, dual) for section in item["sections"])


def test_tanda_110_brain_mri_general_and_cranial_nerve_protocols_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    general = by_id["8fa79cf2-1624-4aba-84e2-4bf3b6c28d95"]
    cranial = by_id["44c0ec85-c107-45bd-b0b4-030b11fee599"]

    assert general["is_active"] and cranial["is_active"]
    assert "parénquima" in general["name"].lower()
    assert "pares craneales" in cranial["name"].lower()
    assert "requieren indicación/protocolo específico" in general["sections"][0]["placeholder"].lower()
    assert "pequeño campo de visión" in cranial["sections"][0]["placeholder"].lower()
    assert "no inferir permeabilidad" in cranial["sections"][1]["placeholder"].lower()
    assert general["defaults"] == {} and cranial["defaults"] == {}
    assert all(not (section["default_text"] or "").strip() for item in (general, cranial) for section in item["sections"])


def test_tanda_111_separates_thyroid_parenchyma_cervical_nodes_and_elastography():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    thyroid = by_id["5f0ff94a-dd84-45f9-b714-7ddd6343d569"]
    nodes = by_id["7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee"]
    elast = by_id["9b54072b-0c93-41be-8a81-d78efa33a3b2"]

    assert thyroid["is_active"] and nodes["is_active"] and elast["is_active"]
    assert "tiroides" in thyroid["name"].lower() and "ganglios" not in thyroid["name"].lower()
    assert "ganglios cervicales" in nodes["name"].lower()
    assert "elastografía" in elast["name"].lower()
    assert "mapeo ganglionar completo" in thyroid["sections"][0]["placeholder"].lower()
    assert "niveles ii-vi" in nodes["name"].lower()
    assert "no está establecida de forma definitiva" in elast["sections"][3]["placeholder"].lower()
    assert all(item["defaults"] == {} for item in (thyroid, nodes, elast))
    assert all(not (section["default_text"] or "").strip() for item in (thyroid, nodes, elast) for section in item["sections"])


def test_catalog_modality_totals_match_the_reviewed_inventory():
    records = _catalog_records()
    expected = {
        "cr": (180, 109),
        "ct": (75, 63),
        "dx": (5, 5),
        "mg": (10, 10),
        "mr": (96, 73),
        "nm": (62, 40),
        "pt": (4, 2),
        "us": (135, 108),
    }
    for modality, (total, active) in expected.items():
        items = [item for file_modality, item in records if file_modality == modality]
        assert len(items) == total, modality
        assert sum(bool(item.get("is_active", True)) for item in items) == active, modality


def test_tanda_112_thyroid_scintigraphy_tracers_are_separate():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    umbrella = by_id["dade0760-afc5-47c8-a024-6c5c6f807e04"]
    iodine = by_id["f1a0c00a-0001-4000-8000-000000000004"]
    pertechnetate = by_id["f1a0c00a-0001-4000-8000-000000000005"]

    assert umbrella["is_active"] is False
    assert "paraguas retirada" in umbrella["description"].lower()
    assert iodine["is_active"] and "123i" in iodine["name"].lower()
    assert pertechnetate["is_active"] and "pertecnetato" in pertechnetate["name"].lower()
    assert "organificación" in iodine["description"].lower()
    assert "no se organifica" in pertechnetate["description"].lower()
    assert "no informar organificación" in pertechnetate["sections"][1]["placeholder"].lower()
    assert all(item["defaults"] == {} for item in (iodine, pertechnetate))
    assert all(not (section["default_text"] or "").strip() for item in (iodine, pertechnetate) for section in item["sections"])
