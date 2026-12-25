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

    assert len(records) == 430
    assert len(ids) == len(set(ids)) == 430


def test_every_builtin_template_has_the_stable_report_section_contract():
    records = _catalog_records()

    for modality_file, item in records:
        sections = item.get("sections") or []
        context = f"{modality_file}/{item.get('id')} ({item.get('name')})"
        assert [section.get("id") for section in sections] == EXPECTED_SECTION_IDS, context
        assert [section.get("label") for section in sections] == EXPECTED_SECTION_LABELS, context
        assert [section.get("order") for section in sections] == [0, 1, 2, 3], context
        assert [section.get("required") for section in sections] == [True, True, True, False], context
        assert item.get("defaults", {}) == {}, context
        assert all(not (section.get("default_text") or "").strip() for section in sections), context
        assert all((section.get("placeholder") or "").strip() for section in sections), context
        assert all(not (section.get("default_text") or "").strip() for section in sections), context


def test_builtin_catalog_contains_only_selectable_templates():
    records = [item for _, item in _catalog_records()]
    assert len(records) == 430
    assert all(item.get("is_active", True) is not False for item in records)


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
    assert "no asignar bosniak por ecografía" in renal["sections"][1]["placeholder"].lower()
    assert "no asignar categoría bosniak" in renal["sections"][2]["placeholder"].lower()

    cervical_nodes = by_id["7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee"]
    assert "no aplicar acr ti-rads a ganglios" in cervical_nodes["sections"][2]["placeholder"].lower()

def test_dxa_templates_follow_iscd_reporting_positions():
    by_id = {item["id"]: item for _, item in _catalog_records()}

    central = by_id["7477c241-938f-4ccc-a60b-dfbd0161036f"]
    assert central["is_active"] is True
    assert central["name"] == "Densitometría Ósea Central (DXA - Columna Lumbar / Cadera)"
    central_text = " ".join(section["placeholder"] for section in central["sections"]).lower()
    assert "mujeres posmenopáusicas y hombres ≥50 años" in central_text
    assert "mujeres premenopáusicas y hombres <50 años" in central_text
    assert "no incorporar ni informar vfa, tbs o cuerpo total si esas adquisiciones no se realizaron" in central_text

    advanced = by_id["52590944-9bc6-40a6-b499-b77085428f12"]
    assert advanced["is_active"] is True
    assert "VFA" in advanced["name"] and "TBS" in advanced["name"]
    advanced_text = " ".join(section["placeholder"] for section in advanced["sections"]).lower()
    assert "adultos ≥40 años" in advanced_text
    assert "l1-l4 sin exclusiones" in advanced_text
    assert "artefacto estructural o patológico severo" in advanced_text
    assert "no determina tratamiento por sí solo" in advanced_text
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
    assert "trompa derecha e izquierda por separado" in hsg_text
    assert "intravasación" in hsg_text
    assert "excluir embarazo" in hsg_text

    kub = by_id["ae073379-7025-4faa-8b12-c95ff93033bc"]
    kub_text = " ".join(section["placeholder"] for section in kub["sections"]).lower()
    assert "no excluye litiasis" in kub_text

def test_tanda_94_removed_umbrella_templates_are_absent_and_replacements_remain():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    assert "02b045b8-e65e-4b27-911d-e9a3d72727df" not in by_id
    assert "61e51638-b257-455e-8424-a521504e0296" not in by_id
    for template_id in [
        "de928483-be4b-4be0-a667-39589f5b3306", "2e8635f3-37d3-4166-ab8d-a64e3cf4e83e",
        "acf53a02-3acf-4186-a457-a3be38a69fdf", "6d2a5247-290e-4dfb-97d1-ce7d36050eb2",
        "cf8d1d77-42b2-4917-ac71-f12888030d39", "39006ba9-430a-4231-bf07-73255a8b3ab9",
    ]:
        item = by_id[template_id]
        assert item.get("is_active", True) is True
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])


def test_tanda_94_procedure_specific_templates_do_not_preload_normal_findings():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    caverno = " ".join(s["placeholder"] for s in by_id["de928483-be4b-4be0-a667-39589f5b3306"]["sections"]).lower()
    assert "cavernosometría" in caverno and "cavernosografía" in caverno
    phallo = " ".join(s["placeholder"] for s in by_id["2e8635f3-37d3-4166-ab8d-a64e3cf4e83e"]["sections"]).lower()
    assert "ni fuga venosa a partir de arteriografía" in phallo
    spinal = " ".join(s["placeholder"] for s in by_id["acf53a02-3acf-4186-a457-a3be38a69fdf"]["sections"]).lower()
    assert "pedículos no cateterizados" in spinal
    colon = " ".join(s["placeholder"] for s in by_id["6d2a5247-290e-4dfb-97d1-ce7d36050eb2"]["sections"]).lower()
    assert "no declarar ausencia de pólipos en segmentos no evaluables" in colon
    assert "c-rads" in colon and "calidad técnica" in colon
    head = " ".join(s["placeholder"] for s in by_id["cf8d1d77-42b2-4917-ac71-f12888030d39"]["sections"]).lower()
    assert "parénquima supratentorial" in head and "hemorragia" in head
    face = " ".join(s["placeholder"] for s in by_id["39006ba9-430a-4231-bf07-73255a8b3ab9"]["sections"]).lower()
    assert "no afirmar normalidad de estructuras fuera de cobertura" in face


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
        assert any(term in text for term in ("automáticamente", "individualizarse", "depende", "corresponden al equipo", "no indicar", "no recomendar", "no prescribir", "no asignar precise"))

    ms = by_id["b04a19ef-8738-423f-a416-57b2ff9d0938"]["sections"][3]["placeholder"].lower()
    assert "no fijar 6–12 meses" in ms
    tumor = by_id["a82bc5f4-8882-4eab-a5e0-833ab3e4d1b1"]["sections"][3]["placeholder"].lower()
    assert "no inferir biopsia" in tumor
    prostate = by_id["c98e4348-63e0-4360-b932-505b838aa283"]["sections"][3]["placeholder"].lower()
    assert "considerar biopsia dirigida y sistemática según riesgo individual" in prostate
    dmsa = by_id["e21a6a10-9c3d-4a5b-8f21-001000000005"]["sections"][3]["placeholder"].lower()
    assert "al menos 6 meses" in dmsa

def test_tanda_107_separates_transcranial_doppler_indications():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    general = by_id["ec84a895-f0d1-4ceb-bb37-3718b4faa763"]
    vasospasm = by_id["d890fa99-e3ab-431c-ae38-e4cd8566b349"]
    microemboli = by_id["c6d7e8f9-0123-4a56-bc78-d9e0f1a2b3c4"]
    shunt = by_id["d7e8f901-2345-4b67-8c90-e1f2a3b4c5d6"]
    sickle = by_id["f1a0c006-0001-4000-8000-000000000007"]

    assert general["name"] == "Doppler Transcraneal de Flujo Arterial Intracraneal (Estudio Hemodinámico)"
    assert "vasoespasmo" in vasospasm["name"].lower() and "hsa" in vasospasm["name"].lower()
    assert "microburbujas" in shunt["name"].lower()
    assert "microembólicas" in microemboli["name"].lower()
    assert "drepanocitosis" in sickle["name"].lower()
    assert "no incluir contraste con microburbujas" in general["sections"][0]["placeholder"].lower()
    assert "relación de lindegaard" in vasospasm["sections"][1]["placeholder"].lower()
    assert "no diagnosticar isquemia cerebral tardía solo por doppler" in vasospasm["sections"][2]["placeholder"].lower()
    assert "no extrapolar ausencia de mes" in microemboli["sections"][3]["placeholder"].lower()
    assert "no localiza por sí solo origen intracardíaco vs intrapulmonar" in shunt["sections"][1]["placeholder"].lower()
    assert "no intercambiar umbrales" in sickle["sections"][0]["placeholder"].lower()
    assert "no sustituir la velocidad media máxima por psv" in sickle["sections"][1]["placeholder"].lower()
    assert all(
        not (section["default_text"] or "").strip()
        for item in (general, vasospasm, microemboli, shunt, sickle)
        for section in item["sections"]
    )


def test_tanda_106_removes_generic_pelvic_oncology_ct_and_clarifies_single_phase_protocol():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    assert "1b7134cb-e4b6-4a2e-8a6d-52a27be5beb0" not in by_id
    single_phase = by_id["2b51055a-5838-486c-9e23-359e9ae2beec"]
    technique = single_phase["sections"][0]["placeholder"].lower()
    findings = single_phase["sections"][1]["placeholder"].lower()
    assert "única fase postcontraste" in technique and "no asumir fase sin contraste" in technique
    assert "no extrapolar hallazgos al abdomen no incluido" in findings
    assert "no neumoperitoneo" not in findings


def test_tanda_105_removes_legacy_splenoportography_and_keeps_transsplenic_portography():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    assert "59e12175-5ab3-4fcb-8150-d43a88c47eba" not in by_id
    transsplenic = by_id["f1a0c005-0005-4000-8000-000000000001"]
    assert transsplenic["name"] == "Portografía Transesplénica Percutánea (Acceso Portal Directo / Intervención)"
    assert "no equivale a la antigua esplenoportografía" in transsplenic["description"].lower()
    assert "guiado por ecografía" in transsplenic["sections"][0]["placeholder"].lower()
    assert "cierre del trayecto" in transsplenic["sections"][0]["placeholder"].lower()
    assert "hemoperitoneo" in transsplenic["sections"][1]["placeholder"].lower()
    assert "vigilancia hemostática" in transsplenic["sections"][3]["placeholder"].lower()


def test_tanda_104_removes_aortoiliac_umbrella_and_keeps_specific_protocols():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    assert "61e51638-b257-455e-8424-a521504e0296" not in by_id
    aortoiliac = by_id["f1a0c005-0004-4000-8000-000000000001"]
    runoff = by_id["d2b8c0d4-3f50-4b71-9c23-6d8e0f1a2b34"]
    assert aortoiliac["name"] == "Arteriografía Aortoilíaca Diagnóstica (Inflow / Estenosis / Gradiente)"
    assert "runoff" in runoff["name"].lower()
    assert "gradiente translesional" in " ".join(s["placeholder"] for s in aortoiliac["sections"]).lower()
    assert "arterias del pie" in " ".join(s["placeholder"] for s in runoff["sections"]).lower()


def test_tanda_103_removes_combined_lymphangiography_and_keeps_specific_routes():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    assert "02b045b8-e65e-4b27-911d-e9a3d72727df" not in by_id
    pedal = by_id["f1a0c005-0003-4000-8000-000000000001"]
    intranodal = by_id["f1a0c005-0003-4000-8000-000000000002"]
    assert "canulación" in " ".join(s["placeholder"] for s in pedal["sections"]).lower()
    assert "punción" in " ".join(s["placeholder"] for s in intranodal["sections"]).lower()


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
    assert "c7b627cb-ef1a-444a-a263-c77d642c49c1" not in by_id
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
        assert by_id[template_id]["name"] == name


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
    assert "limitada" in by_id[ids[0]]["description"].lower()
    assert "no inferir integridad" in mastoid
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
    assert "no sustituye angio-tc" in head["description"].lower()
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
    assert "femoropoplítea" in extended["name"].lower()
    assert all(not (section["default_text"] or "").strip() for section in pelvic["sections"])


def test_tanda_109_removes_gastric_emptying_umbrella_and_keeps_specific_protocols():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    assert "e21a6a10-9c3d-4a5b-8f21-001000000001" not in by_id
    solid = by_id["f1a0c00a-0001-4000-8000-000000000001"]
    liquid = by_id["f1a0c00a-0001-4000-8000-000000000002"]
    dual = by_id["f1a0c00a-0001-4000-8000-000000000003"]
    assert "sólida" in solid["name"].lower() and "líquida" in liquid["name"].lower() and "dual" in dual["name"].lower()
    assert "comidas alternativas" in solid["description"].lower()
    assert "no aplicar puntos de corte de comida sólida al líquido" in liquid["sections"][1]["placeholder"].lower()
    assert "no intercambiar umbrales" in dual["sections"][1]["placeholder"].lower()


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


def test_cardiac_nuclear_templates_preserve_protocol_and_modality_boundaries():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    mpi_1d = by_id["6faa8471-71a6-4a78-912c-ca2cb23c1fdc"]
    mpi_2d = by_id["5095d0fa-109b-4c5d-a8c9-0a20fc2fcf0f"]
    muga_stress = by_id["b9d8ded0-c916-45ed-896c-7772a8bde803"]
    muga_oncology = by_id["96105748-052c-4a31-96a0-04267577b17a"]
    amyloid = by_id["f1a0c009-0001-4000-8000-000000000001"]
    viability = by_id["f1a0c009-0001-4000-8000-000000000002"]

    assert "1 día" in mpi_1d["name"].lower() and "2 días" in mpi_2d["name"].lower()
    assert "estrés primero" in mpi_1d["sections"][0]["placeholder"].lower()
    assert "no existe comparación de reposo" in mpi_1d["sections"][1]["placeholder"].lower()
    assert "protocolo de 2 días" in mpi_2d["sections"][0]["placeholder"].lower()
    assert "no describir defectos de perfusión" in muga_stress["sections"][0]["placeholder"].lower()
    assert "cmr no está disponible" in muga_oncology["sections"][0]["placeholder"].lower()

    amyloid_technique = amyloid["sections"][0]["placeholder"].lower()
    amyloid_findings = amyloid["sections"][1]["placeholder"].lower()
    amyloid_impression = amyloid["sections"][2]["placeholder"].lower()
    amyloid_recommendations = amyloid["sections"][3]["placeholder"].lower()
    assert "spect cardíaco obligatorio" in amyloid_technique
    assert "nunca es diagnóstica" in amyloid_findings
    assert "solo permite diagnóstico no invasivo de attr" in amyloid_impression
    assert "la gammagrafía no distingue attr de al" in amyloid_impression
    assert "inmunofijación sérica y urinaria" in amyloid_recommendations
    assert "no clasificar como attr" in amyloid_recommendations

    assert "perfusión en reposo es necesaria" in viability["sections"][0]["placeholder"].lower()
    assert "no equiparar viabilidad demostrada" in viability["sections"][2]["placeholder"].lower()
    assert "no debe usarse aisladamente para indicar o negar revascularización" in viability["sections"][3]["placeholder"].lower()


def test_prrt_template_records_somatostatin_analog_timing_and_radiation_safety():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    prrt = by_id["f1a0c007-0001-4000-8000-000000000006"]
    technique = prrt["sections"][0]["placeholder"].lower()

    assert "análogo(s) de somatostatina" in technique
    assert "última dosis y fecha/hora" in technique
    assert "aminoácidos nefroprotectores" in technique
    assert "radioprotección" in technique
    assert "manejo de fluidos/excretas" in technique
    assert "prevención de contaminación" in technique


def test_fdg_pet_vascular_graft_early_postoperative_caution_is_explicit():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    infection = by_id["2993652e-77c9-46cf-8a94-76dc3ded711c"]
    recommendations = infection["sections"][3]["placeholder"].lower()

    assert "primeros 4 meses" in recommendations
    assert "leucocitos marcados" in recommendations
    assert "preferentemente desde los 4 meses" in recommendations


def test_pet_fdg_and_sstr_protocols_are_classified_once_under_pt():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    nm_ids = {item["id"] for item in json.loads((CATALOG_DIR / "nm.json").read_text(encoding="utf-8"))}
    pt_ids = {item["id"] for item in json.loads((CATALOG_DIR / "pt.json").read_text(encoding="utf-8"))}

    # The historical NM copies were modality duplicates, not separate clinical indications.
    assert "f1a0c005-0001-4000-8000-000000000002" not in by_id
    assert "f1a0c007-0001-4000-8000-000000000003" not in by_id
    assert "f1a0c007-0001-4000-8000-000000000001" not in nm_ids
    assert "f1a0c007-0001-4000-8000-000000000001" in pt_ids

    oncology = by_id["1550dbac-e2ce-4851-9f5b-56ad66e03c7f"]
    infection = by_id["2993652e-77c9-46cf-8a94-76dc3ded711c"]
    sstr = by_id["f1a0c007-0001-4000-8000-000000000001"]
    viability = by_id["f1a0c009-0001-4000-8000-000000000002"]

    assert oncology["modality"] == infection["modality"] == sstr["modality"] == "PT"
    assert viability["modality"] == "NM"
    assert "oncología" in oncology["name"].lower()
    assert "infección" in infection["name"].lower()
    assert "viabilidad miocárdica" in viability["name"].lower()

    # The four report sections retain indication-specific content; myocardial viability is not a generic FDG PET.
    for template in (oncology, infection, viability):
        assert [section["id"] for section in template["sections"]] == EXPECTED_SECTION_IDS
        assert [section["label"] for section in template["sections"]] == EXPECTED_SECTION_LABELS
    assert "neoplasia" in oncology["sections"][0]["placeholder"].lower()
    assert "microbiología" in infection["sections"][0]["placeholder"].lower()
    assert "mismatch" in viability["sections"][1]["placeholder"].lower()
    assert "perfusión en reposo" in viability["sections"][0]["placeholder"].lower()
    sstr_findings = sstr["sections"][1]["placeholder"].lower()
    assert "no es directamente intercambiable" in sstr_findings
    assert "condiciones técnicas comparables" in sstr_findings
    assert not any("viabilidad miocárdica" in item["name"].lower() for item in by_id.values() if item["modality"] == "PT")


def test_catalog_modality_totals_match_the_reviewed_inventory():
    records = _catalog_records()
    expected = {
        "cr": (117, 117),
        "ct": (64, 64),
        "dx": (5, 5),
        "mg": (10, 10),
        "mr": (83, 83),
        "nm": (37, 37),
        "pt": (3, 3),
        "us": (106, 106),
    }
    for modality, (total, active) in expected.items():
        items = [item for file_modality, item in records if file_modality == modality]
        assert len(items) == total, modality
        assert sum(bool(item.get("is_active", True)) for item in items) == active, modality



























def test_tanda_137_first_trimester_dating_is_separate_from_11_14_week_nt_scan():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    dating = by_id["5e70af6b-c85b-40b2-9b62-be876608eb45"]
    nt = by_id["311abde2-3249-4533-b1a7-b035b3282f9d"]
    early = by_id["f1a0c001-0001-4000-8000-000000000002"]

    assert "datación" in dating["name"].lower()
    assert "no incluye" in dating["description"].lower() and "translucencia nucal" in dating["description"].lower()
    assert "no realizar ni informar tn" in dating["sections"][0]["placeholder"].lower()
    assert "no incluir translucencia nucal" in dating["sections"][1]["placeholder"].lower()
    assert "11–14 semanas" in nt["name"].lower()
    nt_technique = nt["sections"][0]["placeholder"].lower()
    assert "crl debe estar entre 45 y 84 mm" in nt_technique
    assert "tres mediciones" in nt_technique and "usar la mayor" in nt_technique
    assert "algoritmo validado" in nt_technique
    assert "no diagnosticar aneuploidía" in nt["sections"][2]["placeholder"].lower()
    assert "embarazo temprano" in early["name"].lower()


def test_tanda_136_rectal_mri_baseline_staging_and_post_neoadjuvant_restage_are_separated():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    baseline = by_id["4bf1d297-3d74-4e36-aa08-f9c8b053c79f"]
    restage = by_id["4c1fc7fa-a233-427d-88f4-2c1f0bc00ee7"]

    assert "estadificación inicial" in baseline["description"].lower()
    assert "restadificación/respuesta tiene plantilla dedicada" in baseline["description"].lower()
    assert "no incluir respuesta post-neoadyuvante" in baseline["sections"][1]["placeholder"].lower()
    assert "no asignar yct ni trg" in baseline["sections"][2]["placeholder"].lower()
    assert "restadificación post-neoadyuvante" in restage["name"].lower()
    restage_technique = restage["sections"][0]["placeholder"].lower()
    assert "dwi obligatoria" in restage_technique
    assert "microenema preparatorio" in restage_technique
    assert "gadolinio no rutinario" in restage_technique
    restage_findings = restage["sections"][1]["placeholder"].lower()
    assert "near-complete" in restage_findings
    assert "no detallar yct" in restage_findings
    assert "≤1 mm" in restage_findings
    assert "no declarar respuesta clínica completa" in restage["sections"][2]["placeholder"].lower()
    assert "6–12 semanas" in restage["sections"][3]["placeholder"].lower()
    assert "no imponer intervalo fijo" in restage["sections"][3]["placeholder"].lower()


def test_tanda_135_abdominal_mri_mrcp_pancreas_liver_and_renal_protocols_are_separated():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    mrcp = by_id["c907427e-eb5f-49a6-af4a-13470ca39e1b"]
    pancreas = by_id["657d1962-d0af-4d71-8eab-a8f96bfd49a9"]
    liver = by_id["5f57416d-2c33-475f-a855-a62a735ced24"]
    renal = by_id["17d55fff-a8a9-451e-bfc4-781fe0308f97"]
    adrenal = by_id["f4a5b6c7-d8e9-4f10-a2b3-c4d5e6f70819"]

    assert "árbol biliar" in mrcp["description"].lower()
    assert "caracterización hepática multifásica" in mrcp["description"].lower()
    assert "no incluir de rutina protocolo hepático gadoxetato" in mrcp["sections"][0]["placeholder"].lower()
    assert "no asignar li-rads" in mrcp["sections"][1]["placeholder"].lower()
    assert "no recomendar seguimiento de ipmn" in mrcp["sections"][3]["placeholder"].lower()
    assert "rm pancreática dedicada" in pancreas["description"].lower()
    assert "no usar como protocolo primario de coledocolitiasis" in pancreas["sections"][0]["placeholder"].lower()
    assert "no usar li-rads" in pancreas["sections"][2]["placeholder"].lower()
    assert "li-rads ct/mri v2018 solo en adultos" in liver["description"].lower()
    assert "solo si el paciente y el protocolo cumplen criterios li-rads" in liver["sections"][2]["placeholder"].lower()
    assert "mrcp solo si existe pregunta biliar adicional" in liver["sections"][0]["placeholder"].lower()
    assert "suprarrenal" in renal["description"].lower() and "plantilla específica separada" in renal["description"].lower()
    assert "no utilizar esta plantilla para caracterizar suprarrenales" in renal["sections"][0]["placeholder"].lower()
    assert "bosniak v2019" in renal["sections"][1]["placeholder"].lower()
    assert "rm suprarrenal" in adrenal["name"].lower()


def test_tanda_134_duplicate_supra_aortic_and_carotid_duplex_templates_consolidated():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    assert "616e8add-6a03-4aa1-a8fe-6f2dece5cbaa" not in by_id
    tssa = by_id["9d0ac14e-7ceb-450c-8d09-120976e097f0"]

    assert "troncos supraaórticos" in tssa["name"].lower()
    assert "carótidas, vertebrales y subclavias" in tssa["name"].lower()
    technique = tssa["sections"][0]["placeholder"].lower()
    findings = tssa["sections"][1]["placeholder"].lower()
    assert "subclavias" in technique and "vertebrales" in technique
    assert "iac 2023" in findings
    assert "criterios escritos y validados" in tssa["sections"][2]["placeholder"].lower()
    assert "no usar psv aislada" in tssa["sections"][3]["placeholder"].lower()


def test_tanda_133_generic_scrotal_umbrella_removed_and_urgent_nonurgent_protocols_retained():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    assert "8dc117a3-b85d-4b8e-b666-177ae7d4d125" not in by_id
    nonurgent = by_id["82d7daa2-f751-4fce-a535-7d7c9e6ca697"]
    urgent = by_id["b8c9d012-4e3f-4a61-9b20-000000000001"]

    assert "no urgente" in nonurgent["description"].lower()
    assert "protocolo urgente independiente" in nonurgent["description"].lower()
    assert "varicocele" in nonurgent["name"].lower()
    assert "no utilizar esta plantilla para escroto agudo" in nonurgent["sections"][1]["placeholder"].lower()
    assert "urgente" in urgent["name"].lower()
    assert "no demorar consulta/intervención quirúrgica" in urgent["sections"][0]["placeholder"].lower()
    assert "flujo arterial conservado no descarta torsión" in urgent["sections"][1]["placeholder"].lower()


def test_tanda_132_mr_angiography_and_venography_territories_are_separated():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    neck = by_id["389df291-578c-4c56-b4d2-2af63faabe43"]
    intracranial = by_id["b02c50d0-b0a1-4183-ac18-f1aa33d05b66"]
    cerebral_venous = by_id["82e2ac30-ed18-4414-8c90-f41848348dfa"]
    runoff = by_id["eab5c02a-fe2a-4762-854e-48c97791cd8b"]
    renal = by_id["f1a0c002-0002-4000-8000-000000000001"]
    mesenteric = by_id["f1a0c002-0002-4000-8000-000000000002"]
    central_venous = by_id["f1a0c002-0001-4000-8000-000000000007"]
    portal_venous = by_id["f1a0c002-0001-4000-8000-000000000008"]
    aorta = by_id["f1a0c002-0003-4000-8000-000000000001"]

    assert "no incluye el polígono de willis" in neck["description"].lower()
    assert "no incluye evaluación completa de bifurcaciones carotídeas" in intracranial["description"].lower()
    assert "venografía-rm" in cerebral_venous["name"].lower()
    assert "hipoplasia/flujo lento" in cerebral_venous["sections"][1]["placeholder"].lower()
    assert "sin intervalo fijo universal" in cerebral_venous["sections"][3]["placeholder"].lower()
    assert cerebral_venous["defaults"] == {}
    assert "runoff" in runoff["name"].lower() and "no sustituye una angio-rm aórtica" in runoff["description"].lower()
    assert "arterias renales" in renal["name"].lower() and "no incluye arterias mesentéricas" in renal["description"].lower()
    assert "mesentérica" in mesenteric["name"].lower() and "no incluir arterias renales" in mesenteric["sections"][1]["placeholder"].lower()
    assert "central e iliocavo" in central_venous["name"].lower()
    assert "portal y hepático" in portal_venous["name"].lower()
    assert "no incluye runoff arterial" in aorta["description"].lower()


def test_tanda_131_cardiac_mri_protocols_remain_distinct_and_criterion_specific():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    ischemic = by_id["f1a0c002-0001-4000-8000-000000000001"]
    stress = by_id["f1a0c002-0001-4000-8000-000000000002"]
    myocarditis = by_id["f1a0c002-0001-4000-8000-000000000003"]
    cardiomyopathy = by_id["f1a0c002-0001-4000-8000-000000000004"]
    congenital = by_id["f1a0c002-0001-4000-8000-000000000005"]
    hcm = by_id["f1a0c002-0004-4000-8000-000000000001"]
    arvc = by_id["f1a0c002-0004-4000-8000-000000000002"]
    fontan = by_id["f1a0c002-0004-4000-8000-000000000003"]
    tof = by_id["f1a0c002-0004-4000-8000-000000000004"]
    iron = by_id["f1a0c002-0004-4000-8000-000000000005"]
    amyloidosis = by_id["f1a0c002-0004-4000-8000-000000000006"]
    sarcoidosis = by_id["f1a0c002-0004-4000-8000-000000000007"]

    assert "viabilidad" in ischemic["name"].lower()
    assert "no presupone que se haya realizado perfusión de estrés" in ischemic["description"].lower()
    assert "perfusión miocárdica de estrés" in stress["name"].lower()
    assert "perfusión de primer paso durante estrés" in stress["sections"][0]["placeholder"].lower()
    ischemic_technique = ischemic["sections"][0]["placeholder"].lower()
    ischemic_findings = ischemic["sections"][1]["placeholder"].lower()
    stress_technique = stress["sections"][0]["placeholder"].lower()
    stress_findings = stress["sections"][1]["placeholder"].lower()
    assert "tiempo desde infarto/revascularización" in ischemic_technique
    assert "≤25%" in ischemic_findings and "76–100%" in ischemic_findings
    assert "reserva contráctil" in ischemic_findings
    assert "antes, durante el estrés, en pico y recuperación" in stress_technique
    assert "aminofilina" in stress_technique and "cafeína/metilxantinas" in stress_technique
    assert "modelo aha de 17 segmentos" in stress_findings
    assert "≤5, >5–10 o >10 latidos" in stress_findings
    assert "co-registrados solo si fueron adquiridos" in stress_findings
    assert "artefactos de banda oscura" in stress_findings
    assert "criterios lake louise revisados" in myocarditis["sections"][2]["placeholder"].lower()
    assert "al menos un marcador t1-based y uno t2-based" in myocarditis["defaults"]["Técnica"]["text"].lower()
    myocarditis_technique = myocarditis["sections"][0]["placeholder"].lower()
    myocarditis_findings = myocarditis["sections"][1]["placeholder"].lower()
    myocarditis_impression = myocarditis["sections"][2]["placeholder"].lower()
    assert "hematocrito" in myocarditis_technique and "24 h" in myocarditis_technique
    assert "rangos locales validados" in myocarditis_technique and "controles de calidad" in myocarditis_technique
    assert "derrame/pericarditis" in myocarditis_findings and "disfunción sistólica" in myocarditis_findings
    assert "menor especificidad" in myocarditis_impression
    assert "no establece etiología genética" in cardiomyopathy["sections"][2]["placeholder"].lower()
    assert "no calcular qp/qs" in congenital["sections"][1]["placeholder"].lower()
    assert "circulación fontan" in fontan["name"].lower()
    fontan_text = " ".join(s["placeholder"] for s in fontan["sections"]).lower()
    assert "conducto fontan" in fontan_text and "fenestración" in fontan_text
    assert "colaterales venovenosas/aortopulmonares" in fontan_text
    assert "no mide directamente presión fontan" in fontan["sections"][3]["placeholder"].lower()
    assert "tetralogía de fallot reparada" in tof["name"].lower()
    tof_text = " ".join(s["placeholder"] for s in tof["sections"]).lower()
    assert "fracción regurgitante" in tof_text
    assert "aneurisma/disquinesia del parche" in tof_text
    assert "reemplazo valvular" in tof["sections"][2]["placeholder"].lower()
    assert "sobrecarga férrica" in iron["name"].lower()
    iron_text = " ".join(s["placeholder"] for s in iron["sections"]).lower()
    assert "multi-eco gre t2*" in iron_text
    assert "septo interventricular" in iron_text and "1,5 t" in iron_text
    assert "no trasladar directamente los umbrales de 1,5 t a 3 t" in iron["sections"][1]["placeholder"].lower()
    assert "t2* cardíaca y hepática son mediciones independientes" in iron["sections"][3]["placeholder"].lower()
    assert "amiloidosis" in amyloidosis["name"].lower()
    amy_text = " ".join(s["placeholder"] for s in amyloidosis["sections"]).lower()
    assert "lGE preferiblemente psir".lower() in amyloidosis["sections"][0]["placeholder"].lower()
    assert "hematocrito" in amyloidosis["sections"][0]["placeholder"].lower()
    assert "no cuantificar porcentaje de lge" in amyloidosis["sections"][1]["placeholder"].lower()
    assert "no distingue de forma definitiva al frente a attr" in amyloidosis["sections"][2]["placeholder"].lower()
    assert "cadenas ligeras libres" in amyloidosis["sections"][3]["placeholder"].lower()
    assert "sarcoidosis cardíaca" in sarcoidosis["name"].lower()
    sarcoid_text = " ".join(s["placeholder"] for s in sarcoidosis["sections"]).lower()
    assert "septo basal" in sarcoid_text and "pared libre vd" in sarcoid_text
    assert "no imponer umbral cuantitativo universal" in sarcoidosis["sections"][1]["placeholder"].lower()
    assert "lGE es inespecífico".lower() in sarcoidosis["sections"][2]["placeholder"].lower()
    assert "ausencia de lge no excluye" in sarcoidosis["sections"][2]["placeholder"].lower()
    assert "fdg-pet cardíaco" in sarcoidosis["sections"][3]["placeholder"].lower()
    assert "miocardiopatía hipertrófica" in hcm["name"].lower()
    hcm_text = " ".join(s["placeholder"] for s in hcm["sections"]).lower()
    assert "espesor máximo telediastólico por segmento" in hcm_text
    assert "sam/contacto septal/lvot" in hcm_text
    assert "aneurisma apical" in hcm_text and "no atribuir etiología" in hcm_text
    assert "miocardiopatía arritmogénica" in arvc["name"].lower()
    arvc_text = " ".join(s["placeholder"] for s in arvc["sections"]).lower()
    assert "acinesia, discinesia o abombamiento" in arvc_text
    assert "nomogramas validados por edad, sexo y superficie corporal" in arvc_text
    assert "excluir realce de unión septal aislado" in arvc_text
    assert "no diagnosticar por grasa aislada" in arvc["sections"][2]["placeholder"].lower()
    assert "grasa miocárdica" in arvc_text and "no es criterio aislado" in arvc_text
    assert "no diagnosticar por grasa aislada" in arvc["sections"][2]["placeholder"].lower()
    congenital_flow = congenital["sections"][0]["placeholder"].lower()
    assert "venc" in congenital_flow and "corrección de fondo" in congenital_flow
    assert "flujo neto/anterógrado/retrógrado" in congenital_flow
    assert "shunts múltiples" in congenital_flow


def test_autologous_labeled_leukocyte_scintigraphy_uses_tracer_specific_windows():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    wbc = by_id["f1a0c005-0001-4000-8000-000000000001"]
    technique = wbc["sections"][0]["placeholder"].lower()
    findings = wbc["sections"][1]["placeholder"].lower()

    assert "111in-oxina / 99mtc-hmpao" in technique
    assert "habitualmente dentro de 1 h" in technique
    assert "18–24 h" in technique
    assert "30 min y 2–3 h" in technique
    assert "reservando 4–6 h para sospecha de fístula/absceso" in technique
    assert "evitar imágenes 20–24 h de rutina con hmpao" in technique
    assert "elución del trazador" in findings
    assert "111in puede ser preferible" in findings


def test_tanda_130_postoperative_spine_infection_and_csf_leak_mri_are_separated():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    postoperative = by_id["a9e1869a-6a0d-4a0e-afdf-8aed9b9adbe6"]
    infection = by_id["3dfa4f0a-883f-4c49-9b3a-0b2aec7da327"]
    csf_leak = by_id["17e64cc2-38d7-4c3b-8dce-107f5454f8d4"]

    assert "fibrosis epidural" in postoperative["name"].lower()
    assert "infección y fuga de lcr tienen protocolos dedicados" in postoperative["description"].lower()
    assert "no incluir protocolo de infección" in postoperative["sections"][0]["placeholder"].lower()
    assert "no imponer rm a las 6–8 semanas como intervalo universal" in postoperative["sections"][3]["placeholder"].lower()
    assert "sospecha de infección" in infection["name"].lower()
    infection_technique = infection["sections"][0]["placeholder"].lower()
    assert "pre y posgadolinio" in infection_technique
    assert "no realizar solo fase poscontraste aislada" in infection_technique
    assert "colección epidural" in infection["sections"][1]["placeholder"].lower()
    assert "fuga de lcr" in csf_leak["name"].lower()
    csf_technique = csf_leak["sections"][0]["placeholder"].lower()
    assert "3d fuertemente t2" in csf_technique
    assert "no administrar gadolinio intratecal de rutina" in csf_technique
    csf_recs = csf_leak["sections"][3]["placeholder"].lower()
    assert "ctm/dsm dinámica" in csf_recs
    assert "slec ausente" in csf_recs
    for item in (postoperative, infection, csf_leak):
        assert item["defaults"] == {}
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])


def test_tanda_129_prostate_mri_diagnosis_mapping_and_active_surveillance_are_separated():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    mapping = by_id["91b5fb30-208d-430c-88ca-8ba82807d71c"]
    diagnostic = by_id["c98e4348-63e0-4360-b932-505b838aa283"]
    surveillance = by_id["3f084798-38a3-44a8-8009-1abb77f4136b"]

    assert "prebiopsia" in mapping["description"].lower()
    assert "no es el procedimiento de biopsia" in mapping["description"].lower()
    assert "no usar esta plantilla para vigilancia activa" in mapping["sections"][3]["placeholder"].lower()
    assert "detección/localización" in diagnostic["description"].lower()
    assert "no asignar precise" in diagnostic["sections"][3]["placeholder"].lower()
    assert "vigilancia activa" in surveillance["description"].lower()
    surveillance_text = " ".join(s["placeholder"] for s in surveillance["sections"]).lower()
    assert "rm basal" in surveillance_text and "rm inmediatamente previa" in surveillance_text
    assert "precise v2" in surveillance_text
    assert "3-v visible estable" in surveillance_text and "3-nonv no visible estable" in surveillance_text
    assert "x [calidad insuficiente/no puntuable]" in surveillance_text
    assert "pi-qual ≥4" in surveillance["sections"][0]["placeholder"].lower()
    assert "máxima de cualquier lesión" in surveillance["sections"][1]["placeholder"].lower()
    assert "t2 (al menos dos diámetros" in surveillance["sections"][1]["placeholder"].lower()
    assert "mapa/imagen/contorno" in surveillance["sections"][1]["placeholder"].lower()
    assert "hasta cuatro lesiones pi-rads 3–5" in diagnostic["sections"][1]["placeholder"].lower()
    assert "serie/imagen" in diagnostic["sections"][1]["placeholder"].lower()
    for item in (mapping, diagnostic, surveillance):
        assert item["defaults"] == {}
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])


def test_tanda_128_breast_mri_screening_diagnostic_and_staging_are_separated():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    diagnostic_bilateral = by_id["0f7ff885-7506-4b77-a8ae-0671def71814"]
    screening = by_id["a4582f70-d1f7-42a4-8f40-c3d7f7b5bc36"]
    staging = by_id["f55add54-2558-4bbb-9bb1-af9e01b66ef7"]
    diagnostic_unilateral = by_id["6f73529b-35c7-452c-b396-f690653e64ac"]

    assert "problema diagnóstico" in diagnostic_bilateral["name"].lower()
    assert "no es cribado" in diagnostic_bilateral["description"].lower()
    assert "no usar esta plantilla para cribado" in diagnostic_bilateral["sections"][0]["placeholder"].lower()
    assert "cribado" in screening["name"].lower()
    assert "paciente asintomática" in screening["sections"][0]["placeholder"].lower()
    assert "no incluir estadificación" in screening["sections"][0]["placeholder"].lower()
    assert "no recomendar pet/tc" in screening["sections"][3]["placeholder"].lower()
    assert "estadificación" in staging["name"].lower()
    assert "cáncer de mama histológicamente confirmado" in staging["sections"][0]["placeholder"].lower()
    assert "no usar como cribado" in staging["sections"][0]["placeholder"].lower()
    assert "no declarar respuesta patológica completa" in staging["sections"][2]["placeholder"].lower()
    assert "unilateral" in diagnostic_unilateral["name"].lower()
    for item in (diagnostic_bilateral, screening, staging):
        assert item["defaults"] == {}
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])


def test_tanda_127_mammography_templates_keep_screening_diagnostic_and_interventions_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mg"}
    ductography = by_id["09acd410-0fe5-430a-b53e-548a5e32e045"]
    tomo = by_id["be1fb0a1-1d49-4700-b564-44318ba4a7bc"]
    screening = by_id["748df0e9-4e44-49f8-ad9d-1de1f8452923"]
    core = by_id["10238549-36d6-470f-9185-ffaf011ce44d"]
    vacuum = by_id["3240b4b3-7ff7-4b4d-b207-05443a62fd54"]
    post_treatment = by_id["0772e1c4-0d15-481b-b09f-c4409cdb7c27"]
    diagnostic = by_id["b13072d2-9142-4a21-b85f-617b2d464c1c"]
    cem = by_id["91d25915-31ab-4fbe-a454-c6e96bc172f8"]
    additional = by_id["485008db-5b8a-4f75-bd95-aa9143dbf645"]
    implants = by_id["16d138f0-9773-4eee-9146-45b87bf8e2e7"]

    assert "secreción patológica activa" in ductography["sections"][0]["placeholder"].lower()
    assert "tomosíntesis" in tomo["name"].lower()
    assert "paciente asintomática" in screening["sections"][0]["placeholder"].lower()
    assert "síntoma/hallazgo previo" in diagnostic["sections"][0]["placeholder"].lower()
    assert "aguja de corte" in core["name"].lower()
    assert "asistida por vacío" in vacuum["name"].lower()
    assert "postratamiento" in post_treatment["sections"][1]["placeholder"].lower()
    assert "imágenes recombinadas" in cem["sections"][1]["placeholder"].lower()
    assert "proyecciones mamográficas complementarias" in additional["sections"][0]["placeholder"].lower()
    assert "no es una prueba fiable para descartar rotura intracapsular" in implants["sections"][0]["placeholder"].lower()
    assert "ecografía o rm sin contraste" in implants["sections"][3]["placeholder"].lower()


def test_tanda_126_incidental_lung_nodule_ct_uses_fleischner_not_lung_rads():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    nodule = by_id["3828ab9d-5ef6-4bc7-b133-d49928c88fbc"]
    screening = by_id["09ec57ae-3d1c-4035-b992-0630996ca8f1"]
    conventional = by_id["8427e723-1925-4a85-aad6-5ed42a56ad34"]

    assert "fleischner" in nodule["description"].lower()
    assert "no asignar categoría lung-rads" in nodule["sections"][2]["placeholder"].lower()
    assert "lung-rads se reserva a ct de cribado" in nodule["sections"][3]["placeholder"].lower()
    assert "lung-rads" in screening["description"].lower() and "v2026" in screening["description"].lower()
    assert "no seleccionar hrct, espiración o prono" in conventional["sections"][0]["placeholder"].lower()
    assert "hrct" in conventional["description"].lower()


def test_tanda_125_cranial_ct_protocols_remain_distinct_and_avoid_fixed_cta_parameters():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    noncontrast = by_id["cf8d1d77-42b2-4917-ac71-f12888030d39"]
    pre_post = by_id["a80b9f54-8323-4010-a535-6babea61cd23"]
    contrast_only = by_id["b74a6a9a-115d-4f28-9f39-d799e1580c8b"]
    ctp = by_id["759e759d-c52a-4048-92ca-3cf1e7d5c075"]
    spectral = by_id["d0ece97e-97e6-4cf3-955e-6a87189c67d8"]
    cta = by_id["212c4a66-08c3-4d3f-8e4a-e8cfc9aeb114"]
    ctv = by_id["f1a0c003-0001-4000-8000-000000000001"]

    assert "sin contraste" in noncontrast["name"].lower()
    assert "simple y con contraste" in pre_post["name"].lower()
    assert "postcontraste" in contrast_only["description"].lower()
    assert "fase simple si no se adquirió" in contrast_only["sections"][0]["placeholder"].lower()
    assert "perfusión cerebral dinámica" in ctp["sections"][0]["placeholder"].lower()
    assert "mapas de yodo" in spectral["sections"][0]["placeholder"].lower()
    cta_technique = cta["sections"][0]["placeholder"].lower()
    assert "fase arterial" in cta_technique and "bolus tracking" in cta_technique
    assert "1,5 mm" in cta_technique and "no fijar 0,6 mm" in cta_technique
    assert "venografía-tac" in ctv["name"].lower()
    assert "fase arterial de cta como sustituto de ctv" in ctv["sections"][0]["placeholder"].lower()


def test_tanda_124_noncontrast_urolithiasis_ct_is_separate_from_abdominal_trauma_ct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    noncontrast = by_id["2b33af14-a9ad-49d5-84a3-b1126b2cfa38"]
    contrast_single = by_id["6daa2090-f5b8-4e97-9f62-d2b6dfadf55a"]
    trauma = by_id["5ec0c70c-f899-495e-a4b5-298cad22f917"]

    assert "urolitiasis" in noncontrast["name"].lower()
    assert "no es el protocolo de elección para trauma" in noncontrast["description"].lower()
    assert "no usar este protocolo para descartar lesión visceral/vascular en trauma" in noncontrast["sections"][0]["placeholder"].lower()
    assert "trauma abdominal usa plantilla dedicada" in contrast_single["sections"][0]["placeholder"].lower()
    assert "trauma" in trauma["name"].lower() and "contraste iv" in trauma["name"].lower()
    trauma_technique = trauma["sections"][0]["placeholder"].lower()
    assert "fase portovenosa" in trauma_technique
    assert "fase arterial/cta" in trauma_technique
    assert "fase excretora tardía" in trauma_technique
    assert "no administrar contraste oral de rutina" in trauma_technique
    assert "grado aast" in trauma["sections"][1]["placeholder"].lower()
    assert trauma["defaults"] == {}
    assert all(not (s["default_text"] or "").strip() for s in trauma["sections"])


def test_tanda_123_cephalometric_projections_and_sinus_radiography_are_scoped_correctly():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    lateral = by_id["a8d26dd9-61cb-4d75-8252-dca508094df5"]
    pa = by_id["64e71b27-0f8a-4c4b-bf8b-396440500975"]
    sinus = by_id["05ba1048-5658-45e2-8b16-df131477edbd"]

    assert "lateral" in lateral["name"].lower()
    assert "no incluir proyección pa" in lateral["sections"][0]["placeholder"].lower()
    assert "pa" in pa["name"].lower() and "transversal" in pa["name"].lower()
    pa_findings = pa["sections"][1]["placeholder"].lower()
    assert "anchura/posición transversal" in pa_findings
    assert "no aplicar sna/snb/anb" in pa_findings
    assert "no indicada" in sinus["description"].lower()
    sinus_text = " ".join(s["placeholder"] for s in sinus["sections"]).lower()
    assert "no solicitar como imagen inicial" in sinus_text
    assert "no se recomienda imagen rutinaria" in sinus_text


def test_tanda_122_lower_extremity_radiography_templates_remain_anatomically_specific():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    hip = by_id["6d0e31f3-fb2c-4efe-ae68-12391af43b8b"]
    calcaneus = by_id["4f2be252-9874-4db8-b383-bd3453e5ee6e"]
    femur = by_id["bfc2a448-d60b-466f-b526-6bc94946f525"]
    pelvis = by_id["26fda4b0-73b4-45be-a0f7-ab87847abe5c"]
    foot = by_id["fe22a51e-7ad6-4e52-a79f-55f0b8df9410"]
    knee = by_id["8f2c1810-1204-47c2-a6c6-44ee74b31515"]
    patella = by_id["49b9074c-ab38-4b96-ae88-4c2a2e711aaa"]
    sacrum = by_id["be64a7d7-ffb2-4f56-96e3-657be8d880e1"]
    tibfib = by_id["4bfd7516-2234-44c0-b59b-5cf63b2eb780"]
    ankle = by_id["5ca1e76b-86a2-40a0-b1b8-ab856a4dd474"]

    assert "cadera" in hip["name"].lower() and "cross-table lateral" in hip["sections"][0]["placeholder"].lower()
    assert "calcáneo" in calcaneus["name"].lower() and "axial" in calcaneus["name"].lower()
    assert "fémur" in femur["name"].lower()
    assert "pelvis" in pelvis["name"].lower()
    assert "pie" in foot["name"].lower() and "oblicua" in foot["name"].lower()
    assert "patelofemoral axial" not in knee["name"].lower()
    assert "rótula/patela" in patella["name"].lower()
    assert "sacro y cóccix" in sacrum["name"].lower()
    assert "tibia-peroné" in tibfib["name"].lower()
    assert "mortaja" in ankle["name"].lower()


def test_tanda_121_dedicated_patellar_radiography_is_separate_from_knee_series():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    knee = by_id["8f2c1810-1204-47c2-a6c6-44ee74b31515"]
    patella = by_id["49b9074c-ab38-4b96-ae88-4c2a2e711aaa"]

    assert "túnel intercondíleo" in knee["name"].lower()
    assert "patelofemoral axial" not in knee["name"].lower()
    assert "axial patelofemoral no forma parte" in knee["sections"][0]["placeholder"].lower()
    assert "rótula/patela" in patella["name"].lower()
    assert "lateral y axial" in patella["name"].lower()
    patella_text = " ".join(s["placeholder"] for s in patella["sections"]).lower()
    assert "no forzar flexión" in patella_text
    assert "cartílago" in patella_text
    assert set(patella["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
    assert [patella["defaults"][s["label"]]["text"] for s in patella["sections"]] == [s["placeholder"] for s in patella["sections"]]
    assert all(not (s["default_text"] or "").strip() for s in patella["sections"])


def test_tanda_120_upper_extremity_radiography_views_and_joint_scope_are_correct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    elbow = by_id["deee4639-7a1f-49cc-97fe-f8cf9e3ca139"]
    shoulder = by_id["fba69f10-3f15-4a06-820d-fe12433d3819"]
    ac = by_id["b02eeb2d-7d3f-4b7c-ad83-6aaf43389064"]
    sc = by_id["fffd6534-e808-4224-97a6-2cbfa3e0bfc5"]
    hand = by_id["42744721-14fd-4c0b-bb54-d1f8246eaa91"]
    wrist = by_id["3f3c1ff2-3ae4-4825-99ff-831c71d2ea94"]
    finger = by_id["a182cdbf-0fc0-41f1-a5d0-ccb0fdfbb4be"]

    assert "ap y lateral" in elbow["name"].lower()
    assert "oblicuas" in elbow["sections"][0]["placeholder"].lower()
    assert "al menos dos proyecciones" in shoulder["sections"][0]["placeholder"].lower()
    assert "pa, oblicua y lateral" in hand["name"].lower()
    assert "pa, oblicua y lateral" in wrist["name"].lower()
    assert "pa, oblicua y lateral" in finger["name"].lower()
    assert "serendipity" not in ac["name"].lower()
    assert "outlet/lateral" in ac["description"].lower()
    assert "no incluir proyección serendipity" in ac["sections"][0]["placeholder"].lower()
    assert "serendipity" in sc["sections"][0]["placeholder"].lower()
    assert "tc para definir desplazamiento" in sc["sections"][3]["placeholder"].lower()


def test_tanda_119_percutaneous_biliary_procedures_are_separated_by_procedure():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    ptc = by_id["8b5f2da3-6e74-4081-ab32-4d7f9a1b3c56"]
    ptbd = by_id["76b199d3-c370-4b1c-882d-dde4ed8689f4"]
    stent = by_id["e47bdc17-8d07-4f72-b9c6-589ece56341e"]
    stones = by_id["4b6088fd-4efa-4a1a-abb6-5904c758f7f2"]
    drain_check = by_id["524ef15e-5750-448e-87b7-f716a6bd8fa4"]

    assert "diagnóstica" in ptc["name"].lower()
    assert "no incluye colocación de drenaje" in ptc["description"].lower()
    assert "drenaje biliar" in ptbd["name"].lower()
    assert "stent" in stent["name"].lower()
    assert "extracción" in stones["name"].lower()
    assert "catéter biliar" in drain_check["name"].lower()
    assert "no incluye nueva punción transhepática" in drain_check["description"].lower()
    assert "no describir colocación de drenaje" in ptc["sections"][0]["placeholder"].lower()
    assert "no confundir con la colocación de un catéter de drenaje aislado" in stent["sections"][0]["placeholder"].lower()
    assert "catéter biliar preexistente" in drain_check["sections"][0]["placeholder"].lower()
    for item in (ptc, ptbd, stent, stones, drain_check):
        assert item["defaults"] == {}
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])


def test_tanda_118_single_and_biphasic_esophagrams_are_separate():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    single = by_id["3948e695-fc22-4144-966f-b59887220691"]
    biphasic = by_id["eeed4092-ac2f-4927-b951-33daf66dbb1b"]

    assert "contraste único" in single["name"].lower()
    assert "bifásico" in biphasic["name"].lower()
    single_technique = single["sections"][0]["placeholder"].lower()
    biphasic_technique = biphasic["sections"][0]["placeholder"].lower()
    assert "motilidad" in single_technique and "hidrosoluble" in single_technique
    assert "no administrar agente efervescente" in single_technique
    assert "agente efervescente" in biphasic_technique
    assert "bario de alta densidad" in biphasic_technique
    assert "trastorno motor (incluida acalasia)" in single_technique
    assert "contraste hidrosoluble" in biphasic_technique
    assert "recubrimiento insuficiente" in biphasic["sections"][1]["placeholder"].lower()
    for item in (single, biphasic):
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]


def test_tanda_117_lumbar_flexion_extension_is_separate_from_static_spine_radiographs():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    cervical_static = by_id["a33d93bb-071f-4b6d-8eff-664c4a616cee"]
    cervical_dynamic = by_id["de7e5593-4f8a-44be-bea3-e7235f9ff63d"]
    lumbar_static = by_id["8abc3ff0-6958-4866-bcde-fccdd2f7c825"]
    lumbar_dynamic = by_id["d97107fd-91f2-4e13-9d90-ba9108ae9570"]

    assert "flexión-extensión" in cervical_dynamic["name"].lower()
    assert "flexión-extensión pertenece a protocolo separado" in cervical_static["sections"][0]["placeholder"].lower()
    assert "flexión-extensión no pertenece a este protocolo" in lumbar_static["sections"][0]["placeholder"].lower()
    assert "flexión-extensión" in lumbar_dynamic["name"].lower()
    dynamic_text = " ".join(s["placeholder"] for s in lumbar_dynamic["sections"]).lower()
    assert "no forzar el movimiento" in dynamic_text
    assert "no aplicar un umbral universal" in dynamic_text
    assert "estudio no concluyente por excursión limitada" in dynamic_text


def test_tanda_116_chest_radiography_views_have_distinct_scope_and_positioning():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    portable = by_id["9e0714ba-02d0-41e6-a860-31f881e089d9"]
    standard = by_id["2b560cb1-85b7-4580-b894-191384164a6b"]
    lordotic = by_id["ea6ea632-1406-486a-ae9d-b292b58cc07c"]
    decubitus = by_id["ec099914-9c89-447a-bb51-4f499929b29c"]
    expiration = by_id["bb1b5ed7-d103-4ee8-a995-f0cf0e1c4710"]
    telecardiogram = by_id["df77c044-5298-45ed-9732-81caec94c448"]

    assert "no asumir proyección lateral" in portable["sections"][0]["placeholder"].lower()
    assert "pa erecta y lateral" in standard["sections"][0]["placeholder"].lower()
    assert "lordótica" in lordotic["sections"][0]["placeholder"].lower()
    decubitus_text = decubitus["sections"][0]["placeholder"].lower()
    assert "lado sospechoso en posición dependiente" in decubitus_text
    assert "lado sospechoso hacia arriba" in decubitus_text
    expiration_text = " ".join(s["placeholder"] for s in expiration["sections"]).lower()
    assert "atrapamiento aéreo" in expiration_text
    assert "utilidad limitada" in expiration_text and "no excluye por sí sola aspiración" in expiration_text
    assert "no incluye una proyección lateral" in telecardiogram["description"].lower()
    assert "no incluir ni asumir proyección lateral" in telecardiogram["sections"][0]["placeholder"].lower()


def test_tanda_115_abdominal_radiography_projection_protocols_remain_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    supine = by_id["f8887bce-2bc5-4740-8de2-f27a5fe3f3c1"]
    upright = by_id["c53f9af5-ed3c-4626-905c-3b9ac578335a"]
    series = by_id["c6c08c83-2228-43af-b54c-0cad7e610c35"]
    pediatric = by_id["c2d30e06-9b96-4c7c-acd8-a713a63277b1"]
    kub = by_id["390db0cd-8f88-47ee-964b-d3bc664e7da0"]

    assert "decúbito supino" in supine["name"].lower()
    assert "proyección erecta" in upright["sections"][0]["placeholder"].lower()
    assert "haz horizontal" in upright["sections"][0]["placeholder"].lower()
    assert "ap supina y" in series["sections"][0]["placeholder"].lower()
    assert "edad y contexto clínico" in pediatric["sections"][0]["placeholder"].lower()
    assert "radiografía kub en decúbito supino" in kub["sections"][0]["placeholder"].lower() or "ap supina kub" in kub["sections"][0]["placeholder"].lower()
    assert "no detecta cálculos radiolúcidos" in kub["sections"][1]["placeholder"].lower()


def test_tanda_114_dental_radiography_templates_are_modality_specific_and_patient_selected():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "dx"}
    panoramic = by_id["252520e0-810c-4b2e-913c-8b553252751b"]
    periapical = by_id["a318c600-0c80-422b-a85c-b1baee8ab841"]
    endodontic = by_id["d99b501b-6241-453f-9736-bf059f314ede"]
    mixed = by_id["5ddfaa18-bd4b-43c9-9f15-b9a73e43ffd9"]
    bitewing = by_id["9a5a150a-9df7-431f-aa7f-80d19dacefed"]

    pano_text = " ".join(s["placeholder"] for s in panoramic["sections"]).lower()
    mixed_text = " ".join(s["placeholder"] for s in mixed["sections"]).lower()
    periapical_technique = periapical["sections"][0]["placeholder"].lower()
    endo_technique = endodontic["sections"][0]["placeholder"].lower()
    bitewing_technique = bitewing["sections"][0]["placeholder"].lower()
    bitewing_findings = bitewing["sections"][1]["placeholder"].lower()

    assert "no fijar kvp" in pano_text and "no inferir vitalidad pulpar" in pano_text
    assert "no clasificar con fiabilidad" in mixed_text and "no recomendar repetición automática" in mixed_text
    assert "no incluir como alternativas bitewing u oclusal" in periapical_technique
    assert "no sustituir por bitewing u oclusal" in endo_technique
    assert "no combinar periapicales" in bitewing_technique
    assert "no inferir pulpitis" in bitewing_findings
    for item in (panoramic, periapical, endodontic, mixed, bitewing):
        assert item["defaults"] == {}
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])


def test_tanda_113_separates_single_and_double_contrast_enemas():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    single = by_id["e9a123ef-5120-406b-bb9b-d587d5fb6481"]
    double = by_id["391952be-6cd5-41cf-ba9a-2328f75770ee"]

    assert "contraste único" in single["name"].lower()
    assert "doble contraste" in double["name"].lower()
    assert "hidrosoluble" in single["description"].lower()
    assert "alta densidad" in double["description"].lower()
    single_technique = single["sections"][0]["placeholder"].lower()
    double_technique = double["sections"][0]["placeholder"].lower()
    assert "fuga/perforación" in single_technique
    assert "obstrucción/volvulus" in single_technique
    assert "insuflación de aire" in double_technique
    assert "recubrimiento mucoso" in double_technique or "recubrimiento mucoso" in double["sections"][1]["placeholder"].lower()
    double_findings = double["sections"][1]["placeholder"].lower()
    assert "distintas posiciones" in double_findings
    assert all(not (section["default_text"] or "").strip() for item in (single, double) for section in item["sections"])


def test_tanda_112_thyroid_scintigraphy_tracers_are_separate():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    assert "dade0760-afc5-47c8-a024-6c5c6f807e04" not in by_id
    iodine = by_id["f1a0c00a-0001-4000-8000-000000000004"]
    pertechnetate = by_id["f1a0c00a-0001-4000-8000-000000000005"]
    assert ("¹²³i" in iodine["name"].lower() or "yodo-123" in iodine["name"].lower()) and "pertecnetato" in pertechnetate["name"].lower()
    assert "organificación" in iodine["description"].lower()
    assert "no se organifica" in pertechnetate["description"].lower()
    assert "no informar organificación" in pertechnetate["sections"][1]["placeholder"].lower()
    iodine_technique = iodine["sections"][0]["placeholder"].lower()
    iodine_findings = iodine["sections"][1]["placeholder"].lower()
    tc_technique = pertechnetate["sections"][0]["placeholder"].lower()
    tc_findings = pertechnetate["sections"][1]["placeholder"].lower()
    assert "2–6 h" in iodine_technique and "4–6 h" in iodine_technique and "24 h" in iodine_technique
    assert "phantom" in iodine_technique and "referencias locales validadas" in iodine_technique
    assert "no equiparar intensidad visual" in iodine_findings
    assert "5–30 min" in tc_technique and "15–20 min" in tc_technique
    assert "no denominarla raiu" in tc_technique
    assert "no se organifica" in tc_findings and "puede existir discordancia" in tc_findings
    assert all(set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"} for item in (iodine, pertechnetate))
    assert all(not (section["default_text"] or "").strip() for item in (iodine, pertechnetate) for section in item["sections"])




def test_tanda_138_renal_and_bladder_ultrasound_has_one_template_with_optional_transabdominal_prostate():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "us"}
    assert "c5f35fbc-1ee4-46df-993e-e437a8662b21" not in by_id
    renal = by_id["195d715b-1c96-4b6c-b00a-c877dd8ee2eb"]

    assert "estimación transabdominal del volumen prostático" in renal["description"].lower()
    assert "no sustituye ecografía prostática transrectal" in renal["description"].lower()
    technique = renal["sections"][0]["placeholder"].lower()
    findings = renal["sections"][1]["placeholder"].lower()
    assert "si se solicita evaluación prostática transabdominal" in technique
    assert "solo si solicitada y visualizada" in findings
    assert "no equivale a estudio transrectal" in findings
    assert "no asignar bosniak" in findings
    assert "no asignar categoría bosniak" in renal["sections"][2]["placeholder"].lower()
    assert "no sustituye la evaluación especializada" in renal["sections"][3]["placeholder"].lower()


def test_tanda_139_head_ct_noncontrast_postcontrast_and_paired_phases_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    noncontrast = by_id["cf8d1d77-42b2-4917-ac71-f12888030d39"]
    paired = by_id["a80b9f54-8323-4010-a535-6babea61cd23"]
    postcontrast = by_id["b74a6a9a-115d-4f28-9f39-d799e1580c8b"]

    assert "sin contraste" in noncontrast["name"].lower()
    assert "fase simple y postcontraste" in paired["sections"][0]["placeholder"].lower()
    assert "ni es protocolo inicial rutinario" in paired["description"].lower()
    assert "postcontraste iv (fase única" in postcontrast["name"].lower()
    assert "no presupone fase simple previa" in postcontrast["description"].lower()
    assert "no afirmar permeabilidad" in postcontrast["sections"][1]["placeholder"].lower()
    assert "no es estudio de primera línea rutinario" in postcontrast["description"].lower()



def test_tanda_153_pet_templates_enforce_quantitative_and_tracer_specific_limits():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "pt"}
    oncology = by_id["1550dbac-e2ce-4851-9f5b-56ad66e03c7f"]
    infection = by_id["2993652e-77c9-46cf-8a94-76dc3ded711c"]
    sstr = by_id["f1a0c007-0001-4000-8000-000000000001"]

    oncology_technique = oncology["sections"][0]["placeholder"].lower()
    oncology_findings = oncology["sections"][1]["placeholder"].lower()
    oncology_impression = oncology["sections"][2]["placeholder"].lower()
    assert "actividad administrada y residual para actividad neta" in oncology_technique
    assert "misma normalización, equipo/reconstrucción armonizada" in oncology_findings
    assert "no aplicar deauville fuera de linfoma" in oncology_findings
    assert "no comparar cambios de suv/sul como respuesta" in oncology_impression

    infection_recommendations = infection["sections"][3]["placeholder"].lower()
    assert "cta es la modalidad anatómica inicial" in infection_recommendations
    assert "primeros 4 meses posquirúrgicos" in infection_recommendations
    assert "leucocitos autólogos marcados con spect/ct" in infection_recommendations

    sstr_technique = sstr["sections"][0]["placeholder"].lower()
    sstr_findings = sstr["sections"][1]["placeholder"].lower()
    sstr_impression = sstr["sections"][2]["placeholder"].lower()
    assert "55–75 min para 68ga-dotatate" in sstr_technique
    assert "45–90 min para 64cu-dotatate" in sstr_technique
    assert "proceso uncinado pancreático" in sstr_findings
    assert "krenning adaptada a pet" in sstr_findings
    assert "no son directamente intercambiables" in sstr_impression


def test_tanda_154_dental_radiography_selection_matches_2026_ada_aaomr_guidance():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "dx"}
    panoramic = by_id["252520e0-810c-4b2e-913c-8b553252751b"]
    periapical = by_id["a318c600-0c80-422b-a85c-b1baee8ab841"]
    endodontic = by_id["d99b501b-6241-453f-9736-bf059f314ede"]
    mixed = by_id["5ddfaa18-bd4b-43c9-9f15-b9a73e43ffd9"]
    bitewing = by_id["9a5a150a-9df7-431f-aa7f-80d19dacefed"]

    pano_recommendations = panoramic["sections"][3]["placeholder"].lower()
    assert "historia médica y odontológica" in pano_recommendations
    assert "revisión de imágenes previas" in pano_recommendations
    assert "no usar como cribado de rutina" in pano_recommendations
    assert "alara/alada" in pano_recommendations
    assert "no prescribir tratamiento ni seguimiento fijo" in periapical["sections"][3]["placeholder"].lower()
    assert "no imponer 6–12 meses" in endodontic["sections"][3]["placeholder"].lower()
    assert "no recomendar repetición automática" in mixed["sections"][3]["placeholder"].lower()
    assert "no indicar controles a intervalos fijos" in bitewing["sections"][3]["placeholder"].lower()


def test_tanda_155_nuclear_cardiology_uses_2026_stress_and_amyloidosis_safeguards():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    for template_id in (
        "5095d0fa-109b-4c5d-a8c9-0a20fc2fcf0f",
        "6faa8471-71a6-4a78-912c-ca2cb23c1fdc",
    ):
        template = by_id[template_id]
        technique = template["sections"][0]["placeholder"].lower()
        findings = template["sections"][1]["placeholder"].lower()
        assert "cafeína" in technique
        assert "medicación cardiovascular" in technique
        assert "lactancia" in technique
        assert "convulsiones" in technique
        assert "terminación precoz" in findings
        assert "capacidad funcional" in findings

    attr = by_id["f1a0c009-0001-4000-8000-000000000001"]
    recommendations = attr["sections"][3]["placeholder"].lower()
    assert "no utilizar esta gammagrafía para diagnosticar al" in recommendations
    assert "no retrasar la biopsia tisular con tipificación" in recommendations
    assert "historia familiar" in recommendations
    assert "asesoramiento genético" in recommendations


def test_tanda_156_pulmonary_scintigraphy_respects_2026_vq_standards():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    planar = by_id["e5a34f2d-ff6b-441f-a165-5b4c4fef095c"]
    spect_ct = by_id["a5fe6c5c-422e-4c69-a00d-bd5f7042fb3d"]
    perfusion_only = by_id["276a9c64-f2cc-4843-b186-462a3dd806d4"]

    planar_technique = planar["sections"][0]["placeholder"].lower()
    planar_impression = planar["sections"][2]["placeholder"].lower()
    assert "technegas suele preferirse" in planar_technique
    assert "interrupción de lactancia" in planar_technique
    assert "pioped ii/pisa-ped" in planar_impression
    assert "único defecto subsegmentario" in planar_impression
    assert "no considerarlo suficiente" in planar_impression

    spect_impression = spect_ct["sections"][2]["placeholder"].lower()
    assert "criterios eanm" in spect_impression
    assert "único mismatch subsegmentario" in spect_impression
    assert "no alcanza el umbral diagnóstico" in spect_impression

    q_technique = perfusion_only["sections"][0]["placeholder"].lower()
    q_impression = perfusion_only["sections"][2]["placeholder"].lower()
    assert "embarazo/pediatría" in q_technique
    assert "riesgo de transmisión aérea" in q_technique
    assert "pisaped o pioped ii modificado" in q_impression
    assert "no clasificar como mismatch" in q_impression


def test_tanda_157_meckel_gi_bleeding_and_solid_gastric_emptying():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    meckel = by_id["e21a6a10-9c3d-4a5b-8f21-001000000002"]
    bleeding = by_id["e21a6a10-9c3d-4a5b-8f21-001000000003"]
    gastric = by_id["f1a0c00a-0001-4000-8000-000000000001"]

    meckel_tech = meckel["sections"][0]["placeholder"].lower()
    meckel_findings = meckel["sections"][1]["placeholder"].lower()
    assert "al menos 30 min" in meckel_tech
    assert "no es obligatorio ni universal" in meckel_tech
    assert "foco intestinal de aparición tardía" in meckel_findings
    assert "no excluye divertículo" in meckel["sections"][2]["placeholder"].lower()

    bleed_tech = bleeding["sections"][0]["placeholder"].lower()
    bleed_findings = bleeding["sections"][1]["placeholder"].lower()
    assert "no usar de rutina para sangrado oculto crónico" in bleed_tech
    assert "marcaje in vitro" in bleed_tech
    assert "al menos 60 min" in bleed_tech
    assert "los tres criterios" in bleed_findings
    assert "primer sitio" in bleed_findings
    assert "reimagen tardía" in bleeding["sections"][2]["placeholder"].lower()

    gastric_tech = gastric["sections"][0]["placeholder"].lower()
    gastric_impression = gastric["sections"][2]["placeholder"].lower()
    assert "agonistas glp-1" in gastric_tech
    assert "no indicar suspensión universal" in gastric_tech
    assert "medición directa a 4 h" in gastric["sections"][1]["placeholder"].lower()
    assert "no equivale a un protocolo completo de 4 h" in gastric_impression


def test_tanda_158_hemangioma_and_bone_scans_follow_acr_snmmI_scope_and_acquisition():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    hemangioma = by_id["6e3a4ca7-5272-4579-8c7d-941e38a576af"]
    whole_body = by_id["2fe70a1d-4f45-421e-9832-1cf7ee297811"]
    regional = by_id["1bd4ab07-d5ff-490c-b2d6-1320d90556c8"]

    hem_tech = hemangioma["sections"][0]["placeholder"].lower()
    hem_findings = hemangioma["sections"][1]["placeholder"].lower()
    assert "1–2 s/frame durante 60 s" in hem_tech
    assert "30–120 min" in hem_tech and "hasta 24 h" in hem_tech
    assert "llenado progresivo centrípeto" in hem_findings
    assert "lesiones pequeñas" in hem_tech
    assert "no caracteriza por sí solo la lesión" in hemangioma["sections"][2]["placeholder"].lower()

    wb_tech = whole_body["sections"][0]["placeholder"].lower()
    wb_findings = whole_body["sections"][1]["placeholder"].lower()
    assert "2–4 h" in wb_tech
    assert "todo el esqueleto axial y apendicular" in wb_tech
    assert "micción inmediatamente antes" in wb_tech
    assert "6–24 h" in wb_tech
    assert "predominantemente lítica" in whole_body["sections"][2]["placeholder"].lower()
    assert "no afirmar ausencia de enfermedad" in whole_body["sections"][3]["placeholder"].lower()

    regional_tech = regional["sections"][0]["placeholder"].lower()
    regional_impression = regional["sections"][2]["placeholder"].lower()
    assert "estudio regional inicial" in regional_tech
    assert "no permite afirmar ausencia de enfermedad" in regional_impression
    assert "survey corporal" in regional["sections"][3]["placeholder"].lower()

    for item in (hemangioma, whole_body, regional):
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert [s["id"] for s in item["sections"]] == ["technique", "findings", "impression", "recommendations"]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}


def test_tanda_159_renal_dynamic_and_dmsa_scintigraphy_follow_acr_snmmI_eanm_scope():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    renogram = by_id["e21a6a10-9c3d-4a5b-8f21-001000000004"]
    dmsa = by_id["e21a6a10-9c3d-4a5b-8f21-001000000005"]

    reno_tech = renogram["sections"][0]["placeholder"].lower()
    reno_findings = renogram["sections"][1]["placeholder"].lower()
    reno_impression = renogram["sections"][2]["placeholder"].lower()
    assert "mag3 preferente" in reno_tech and "filtración glomerular" in reno_tech
    assert "f+10 sentado" in reno_tech and "f+20" in reno_tech
    assert "postmicción" in reno_findings and "upright" in reno_findings
    assert "no diagnosticar obstrucción por t½ aislado" in reno_impression
    assert "no emitir conclusión diurética" in reno_impression
    assert "no mezclar aquí un estudio acei/captopril" in reno_tech

    dmsa_tech = dmsa["sections"][0]["placeholder"].lower()
    dmsa_findings = dmsa["sections"][1]["placeholder"].lower()
    dmsa_impression = dmsa["sections"][2]["placeholder"].lower()
    dmsa_recommendations = dmsa["sections"][3]["placeholder"].lower()
    assert "2–4 h" in dmsa_tech and "hasta 24 h" in dmsa_tech
    assert "spects selectivo" in dmsa_tech or "spect selectivo" in dmsa_tech
    assert "media geométrica" in dmsa_findings
    assert "al menos 6 meses" in dmsa_impression
    assert "no utilizar dmsa como estudio inicial rutinario" in dmsa_recommendations
    assert "no demuestra por sí solo reflujo" in dmsa_impression

    for item in (renogram, dmsa):
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert [s["id"] for s in item["sections"]] == ["technique", "findings", "impression", "recommendations"]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])



def test_tanda_160_brain_perfusion_dat_and_parathyroid_scintigraphy_are_procedure_specific():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    brain = by_id["f1a0c004-0001-4000-8000-000000000001"]
    dat = by_id["f1a0c004-0001-4000-8000-000000000002"]
    parathyroid = by_id["f1a0c004-0001-4000-8000-000000000003"]

    brain_tech = brain["sections"][0]["placeholder"].lower()
    brain_findings = brain["sections"][1]["placeholder"].lower()
    assert "≥45 min" in brain_tech and "≥90 min" in brain_tech
    assert "≤30 s" in brain_tech and "≥24 h" in brain_tech
    assert "acetazolamida" in brain_tech and "no equiparar" not in brain_tech
    assert "no establece por sí solo etiología" in brain["sections"][2]["placeholder"].lower()

    dat_tech = dat["sections"][0]["placeholder"].lower()
    dat_findings = dat["sections"][1]["placeholder"].lower()
    assert "bupropión" in dat_tech and "sin suspender medicación automáticamente" in dat_tech
    assert "3–6 h" in dat_tech and "159 kev" in dat_tech
    assert "no aplicar puntos de corte universales" in dat_findings
    assert "no distingue por sí solo" in dat["sections"][2]["placeholder"].lower()

    para_tech = parathyroid["sections"][0]["placeholder"].lower()
    para_findings = parathyroid["sections"][1]["placeholder"].lower()
    assert "hiperparatiroidismo bioquímicamente establecido" in para_tech
    assert "10–30 min" in para_tech and "90–180 min" in para_tech
    assert "base cardíaca" in para_tech and "doble trazador" in para_tech
    assert "no diagnostica hiperparatiroidismo" in parathyroid["sections"][2]["placeholder"].lower()
    assert "no es una prueba de cribado" in para_tech

    for item in (brain, dat, parathyroid):
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert [s["id"] for s in item["sections"]] == ["technique", "findings", "impression", "recommendations"]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])

def test_tanda_161_leukocyte_hepatosplenic_and_mibg_scans_follow_tracer_specific_guidance():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    wbc = by_id["f1a0c005-0001-4000-8000-000000000001"]
    colloid = by_id["f1a0c006-0001-4000-8000-000000000001"]
    mibg = by_id["f1a0c007-0001-4000-8000-000000000002"]

    wbc_tech = wbc["sections"][0]["placeholder"].lower()
    wbc_findings = wbc["sections"][1]["placeholder"].lower()
    assert "≥3.000/µl" in wbc_tech and "18–30 h" in wbc_tech
    assert "20–24 h solo cuando" in wbc_tech
    assert "infección abdominal/ibd" in wbc_tech
    assert "inflamación estéril" in wbc["sections"][2]["placeholder"].lower()
    assert "estudio medular" in wbc_findings

    colloid_tech = colloid["sections"][0]["placeholder"].lower()
    colloid_findings = colloid["sections"][1]["placeholder"].lower()
    assert "10–20 min" in colloid_tech
    assert "anteriores, posteriores, laterales y oblicuas" in colloid_tech
    assert "desplazamiento coloidal" in colloid_findings
    assert "no puede caracterizarse" in colloid_findings

    mibg_tech = mibg["sections"][0]["placeholder"].lower()
    mibg_findings = mibg["sections"][1]["placeholder"].lower()
    assert "18–48 h" in mibg_tech and "bloqueo tiroideo" in mibg_tech
    assert "labetalol" in mibg_tech and "antipsicóticos" in mibg_tech
    assert "micción previa" in mibg_tech
    assert "captación adrenal fisiológica variable" in mibg_findings
    assert "no excluye feocromocitoma" in mibg["sections"][2]["placeholder"].lower()

    for item in (wbc, colloid, mibg):
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert [s["id"] for s in item["sections"]] == ["technique", "findings", "impression", "recommendations"]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}

def test_tanda_162_radioiodine_diagnostic_therapy_and_lutathera_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    diagnostic = by_id["f1a0c007-0001-4000-8000-000000000004"]
    iodine_therapy = by_id["f1a0c007-0001-4000-8000-000000000005"]
    prrt = by_id["f1a0c007-0001-4000-8000-000000000006"]

    diagnostic_tech = diagnostic["sections"][0]["placeholder"].lower()
    diagnostic_recommendations = diagnostic["sections"][3]["placeholder"].lower()
    assert "riesgo y respuesta" in diagnostic_tech
    assert "¹²³i / baja actividad de ¹³¹i" in diagnostic_tech
    assert "no recomendar rastreos diagnósticos seriados de rutina" in diagnostic_recommendations
    assert "rastreo posterapéutico es un estudio separado" in diagnostic_recommendations

    iodine_tech = iodine_therapy["sections"][0]["placeholder"].lower()
    iodine_findings = iodine_therapy["sections"][1]["placeholder"].lower()
    assert "dieta baja en yodo (habitualmente 1–2 semanas)" in iodine_tech
    assert "no administrar durante embarazo" in iodine_tech
    assert "actividad realmente administrada" in iodine_findings
    assert "2–10 días" in iodine_therapy["sections"][3]["placeholder"]

    prrt_tech = prrt["sections"][0]["placeholder"].lower()
    prrt_findings = prrt["sections"][1]["placeholder"].lower()
    assert "7,4 gbq cada 8 ± 1 semanas por 4 ciclos" in prrt_tech
    assert "expresión tumoral suficiente" in prrt_tech
    assert "30 min antes" in prrt_findings
    assert "al menos 3 h después" in prrt_findings
    assert "no inferir respuesta" in prrt["sections"][2]["placeholder"].lower()

    for item in (diagnostic, iodine_therapy, prrt):
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert [s["id"] for s in item["sections"]] == ["technique", "findings", "impression", "recommendations"]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}

def test_tanda_163_nine_nm_templates_have_procedure_specific_safety_and_reporting():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "nm"}
    ids = ["f1a0c007-0001-4000-8000-000000000007","f1a0c008-0001-4000-8000-000000000001","f1a0c008-0001-4000-8000-000000000002","f1a0c008-0001-4000-8000-000000000003","f1a0c009-0001-4000-8000-000000000003","f1a0c009-0001-4000-8000-000000000004","f1a0c009-0001-4000-8000-000000000005","f1a0c00a-0001-4000-8000-000000000002","f1a0c00a-0001-4000-8000-000000000003"]
    for item_id in ids:
        item = by_id[item_id]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
    assert "55 kBq/kg" in by_id[ids[0]]["sections"][0]["placeholder"]
    assert "abiraterona más prednisona/prednisolona" in by_id[ids[0]]["sections"][0]["placeholder"]
    assert "no predice exactamente" in by_id[ids[1]]["sections"][2]["placeholder"]
    assert "actividad neta realmente administrada" in by_id[ids[2]]["sections"][1]["placeholder"].lower()
    assert "no presentar dosis absoluta" in by_id[ids[3]]["sections"][1]["placeholder"].lower()
    assert "no establece metástasis" in by_id[ids[4]]["sections"][2]["placeholder"]
    assert "reflujo dérmico" in by_id[ids[5]]["sections"][1]["placeholder"]
    assert "1–3 s/cuadro" in by_id[ids[6]]["sections"][0]["placeholder"]
    assert "No aplicar puntos de corte de comida sólida" in by_id[ids[7]]["sections"][1]["placeholder"]
    assert "¹¹¹In-DTPA" in by_id[ids[8]]["sections"][0]["placeholder"]


def test_tanda_165_abdominal_radiographs_keep_projection_and_indication_limits():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    supine = by_id["f8887bce-2bc5-4740-8de2-f27a5fe3f3c1"]
    erect = by_id["c53f9af5-ed3c-4626-905c-3b9ac578335a"]
    series = by_id["c6c08c83-2228-43af-b54c-0cad7e610c35"]
    pediatric = by_id["c2d30e06-9b96-4c7c-acd8-a713a63277b1"]
    kub = by_id["390db0cd-8f88-47ee-964b-d3bc664e7da0"]
    assert "no excluye neumoperitoneo" in supine["description"].lower()
    assert "niveles hidroaéreos" in supine["sections"][1]["placeholder"].lower()
    assert "hemidiafragmas" in erect["sections"][0]["placeholder"].lower()
    assert "decúbito lateral izquierdo" in erect["sections"][0]["placeholder"].lower()
    assert "proyecciones realmente adquiridas" in series["sections"][0]["placeholder"].lower()
    assert "no asumir que se adquirió la serie completa" in series["sections"][0]["placeholder"].lower()
    assert "edad gestacional" in pediatric["sections"][0]["placeholder"].lower()
    assert "enterocolitis necrosante" in pediatric["sections"][1]["placeholder"].lower()
    assert "radiopacos" in kub["description"].lower()
    assert "no excluye litiasis" in kub["sections"][2]["placeholder"].lower()
    for item in (supine, erect, series, pediatric, kub):
        assert item["is_active"]
        assert [section["order"] for section in item["sections"]] == [0, 1, 2, 3]
        assert all(section["placeholder"].strip() and not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}


def test_tanda_166_forearm_tmj_hip_calcaneus_and_vcug_protocol_limits():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    forearm = by_id["97e3ed5a-9211-4376-939c-a148512de33c"]
    tmj = by_id["3204ff79-b1ad-4380-b62b-40bf9e1ecfc2"]
    hip = by_id["6d0e31f3-fb2c-4efe-ae68-12391af43b8b"]
    calcaneus = by_id["4f2be252-9874-4db8-b383-bd3453e5ee6e"]
    vcug = by_id["ca505a56-2d59-4ce7-94b2-029638d9df97"]
    assert "codo y muñeca" in forearm["sections"][0]["placeholder"].lower()
    assert "monteggia/galeazzi" in forearm["sections"][1]["placeholder"].lower()
    assert "no evalúan directamente el disco" in tmj["description"].lower()
    assert "cross-table" in hip["sections"][0]["placeholder"].lower()
    assert "no utilizar proyección en rana" in hip["sections"][3]["placeholder"].lower()
    assert "un valor normal no excluye fractura" in calcaneus["sections"][1]["placeholder"].lower()
    assert "böhler reducido" in calcaneus["sections"][3]["placeholder"].lower()
    assert "por gravedad" in vcug["sections"][0]["placeholder"].lower()
    assert "fluoroscopia intermitente" in vcug["sections"][0]["placeholder"].lower()
    assert "uretra completa" in vcug["sections"][1]["placeholder"].lower()
    assert "fase de aparición" in vcug["sections"][1]["placeholder"].lower()
    assert "cistografía retrógrada" in vcug["sections"][3]["placeholder"].lower()
    for item in (forearm, tmj, hip, calcaneus, vcug):
        assert [section["order"] for section in item["sections"]] == [0, 1, 2, 3]
        assert all(section["placeholder"].strip() and not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}


def test_tanda_167_clavicle_elbow_contrast_enema_and_scoliosis_limits():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    clavicle = by_id["a83bd84f-ce0e-46e1-86c9-54a17ddbc38c"]
    elbow = by_id["deee4639-7a1f-49cc-97fe-f8cf9e3ca139"]
    single = by_id["e9a123ef-5120-406b-bb9b-d587d5fb6481"]
    double = by_id["391952be-6cd5-41cf-ba9a-2328f75770ee"]
    scoliosis = by_id["50db81bc-5a0b-4bc2-ad0d-0d93ad4cd9f1"]
    assert "15–30°" in clavicle["sections"][0]["placeholder"]
    assert "desplazamiento posterior" in clavicle["sections"][2]["placeholder"].lower()
    assert "10–14 días" in elbow["sections"][3]["placeholder"]
    assert "línea humeral anterior" in elbow["sections"][1]["placeholder"].lower()
    assert "15–25% p/v" in single["sections"][0]["placeholder"]
    assert "obstrucción/volvulus" in single["sections"][0]["placeholder"].lower()
    assert "80% p/v" in double["sections"][0]["placeholder"]
    assert "megacolon tóxico" in double["sections"][0]["placeholder"].lower()
    assert "no es intercambiable" in double["description"].lower()
    assert "unión craneocervical hasta fémures proximales" in scoliosis["sections"][0]["placeholder"].lower()
    assert "no más frecuente que cada seis meses" in scoliosis["sections"][3]["placeholder"].lower()
    for item in (clavicle, elbow, single, double, scoliosis):
        assert item["is_active"]
        assert [section["order"] for section in item["sections"]] == [0, 1, 2, 3]
        assert all(section["placeholder"].strip() and not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}


def test_tanda_168_cervical_thoracic_lumbar_static_and_dynamic_limits():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    cervical = by_id["a33d93bb-071f-4b6d-8eff-664c4a616cee"]
    cervical_dynamic = by_id["de7e5593-4f8a-44be-bea3-e7235f9ff63d"]
    thoracic = by_id["a181ce5d-6d27-41c5-8ed7-b95aba359fbf"]
    lumbar = by_id["8abc3ff0-6958-4866-bcde-fccdd2f7c825"]
    lumbar_dynamic = by_id["d97107fd-91f2-4e13-9d90-ba9108ae9570"]
    assert "tc sin contraste" in cervical["sections"][3]["placeholder"].lower()
    assert "no recomienda" in cervical_dynamic["sections"][3]["placeholder"].lower()
    assert "no forzar movimiento" in cervical_dynamic["sections"][0]["placeholder"].lower()
    assert "no es estudio inicial rutinario" in thoracic["description"].lower()
    assert "osteoporosis" in thoracic["sections"][3]["placeholder"].lower()
    assert "no se recomienda" in lumbar["description"].lower()
    assert "cauda equina" in lumbar["sections"][3]["placeholder"].lower()
    assert "no existe un umbral universal" in lumbar_dynamic["description"].lower()
    assert "no hay consenso universal" in lumbar_dynamic["sections"][1]["placeholder"].lower()
    for item in (cervical, cervical_dynamic, thoracic, lumbar, lumbar_dynamic):
        assert item["is_active"]
        assert [section["order"] for section in item["sections"]] == [0, 1, 2, 3]
        assert all(section["placeholder"].strip() and not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert all(item["defaults"][section["label"]]["text"] == section["placeholder"] for section in item["sections"])


def test_tanda_169_lumbosacral_ribs_skull_and_cephalometry_limits():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    lumbosacral = by_id["ee08946c-9d41-4c1e-a3ce-ffc64ddb46d8"]
    ribs = by_id["b47e3489-0a69-4e42-8573-ea5677b91db5"]
    skull = by_id["9afcc4d7-bf5c-43de-8301-e0bf47b0444b"]
    ceph_lateral = by_id["a8d26dd9-61cb-4d75-8252-dca508094df5"]
    ceph_pa = by_id["64e71b27-0f8a-4c4b-bf8b-396440500975"]
    assert "contando desde c2" in lumbosacral["sections"][3]["placeholder"].lower()
    assert "no recomendar radiografía de rutina" in lumbosacral["sections"][3]["placeholder"].lower()
    assert "radiografía de tórax suele ser" in ribs["description"].lower()
    assert "no indicar tc de rutina" in ribs["sections"][3]["placeholder"].lower()
    assert "no es estudio de elección" in skull["description"].lower()
    assert "tc sin contraste" in skull["sections"][3]["placeholder"].lower()
    assert "predice por sí sola el crecimiento futuro" in ceph_lateral["description"].lower()
    assert "clase ii/iii" in ceph_lateral["sections"][3]["placeholder"].lower()
    assert "cbct de baja dosis" in ceph_pa["sections"][3]["placeholder"].lower()
    assert "no aplicar sna/snb/anb" in ceph_pa["sections"][1]["placeholder"].lower()
    for item in (lumbosacral, ribs, skull, ceph_lateral, ceph_pa):
        assert item["is_active"]
        assert [section["order"] for section in item["sections"]] == [0, 1, 2, 3]
        assert all(section["placeholder"].strip() and not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert all(item["defaults"][section["label"]]["text"] == section["placeholder"] for section in item["sections"])


def test_tanda_170_craniocervical_finger_and_densitometry_positions():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    cranio = by_id["c7bd9950-bda5-427f-ad91-cef39ef77c74"]
    finger = by_id["a182cdbf-0fc0-41f1-a5d0-ccb0fdfbb4be"]
    dxa = by_id["7477c241-938f-4ccc-a60b-dfbd0161036f"]
    vfa_tbs = by_id["52590944-9bc6-40a6-b499-b77085428f12"]
    qus = by_id["f5833a4e-0039-466f-b9e6-8ca63e95fd91"]
    assert "tc cervical sin contraste" in cranio["sections"][3]["placeholder"].lower()
    assert "no realizar flexión-extensión en trauma agudo" in cranio["sections"][0]["placeholder"].lower()
    assert "repetición en 10–14 días" in finger["sections"][3]["placeholder"].lower()
    assert "t-score ≤−2,5" in dxa["sections"][2]["placeholder"].lower()
    assert "no declarar cambio significativo si no supera lsc" in dxa["sections"][3]["placeholder"].lower()
    assert "no diagnosticar fractura por morfometría aislada" in vfa_tbs["sections"][1]["placeholder"].lower()
    assert "adultos ≥40 años" in vfa_tbs["sections"][0]["placeholder"].lower()
    assert "monitorizar cambios seriados de tbs" in vfa_tbs["sections"][3]["placeholder"].lower() and "ni se recomienda" in vfa_tbs["sections"][3]["placeholder"].lower()
    assert "único sitio validado" in qus["description"].lower()
    assert "no sustituye dxa" in qus["sections"][3]["placeholder"].lower()
    for item in (cranio, finger, dxa, vfa_tbs, qus):
        assert item["is_active"]
        assert [section["order"] for section in item["sections"]] == [0, 1, 2, 3]
        assert all(section["placeholder"].strip() and not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert all(item["defaults"][section["label"]]["text"] == section["placeholder"] for section in item["sections"])


def test_tanda_171_discography_scapula_sternoclavicular_sternum_and_upper_gi_guardrails():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    discography = by_id["11296449-734d-4be5-b33a-fa5492fa8fba"]
    scapula = by_id["51aab183-e30f-4e92-aedc-76bbac45ab32"]
    sternoclavicular = by_id["fffd6534-e808-4224-97a6-2cbfa3e0bfc5"]
    sternum = by_id["8072a324-1d28-4e55-a099-a5f87b2fbfaf"]
    upper_gi = by_id["d24cb619-87f6-4480-993a-ef5ad16509f8"]

    disc_text = " ".join(s["placeholder"] for s in discography["sections"]).lower()
    assert "discos control" in disc_text and "presión" in disc_text and "falsos positivos" in disc_text
    assert "no demuestran causalidad" in disc_text
    scap_text = " ".join(s["placeholder"] for s in scapula["sections"]).lower()
    assert "afectación glenoidea" in scap_text and "fractura escapular oculta" in scap_text
    sc_text = " ".join(s["placeholder"] for s in sternoclavicular["sections"]).lower()
    assert "no es prueba inicial rutinaria" in sc_text and "tc como modalidad de elección" in sc_text
    sternum_text = " ".join(s["placeholder"] for s in sternum["sections"]).lower()
    assert "no excluye fractura oculta" in sternum_text and "hematoma retroesternal" in sternum_text
    gi_text = " ".join(s["placeholder"] for s in upper_gi["sections"]).lower()
    assert "riesgo de aspiración" in gi_text and "contraste hidrosoluble" in gi_text
    assert "calidad de recubrimiento/distensión" in gi_text
    for item in (discography, scapula, sternoclavicular, sternum, upper_gi):
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]


def test_tanda_172_esophagrams_limb_length_mastoid_and_femur_guardrails():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    single = by_id["3948e695-fc22-4144-966f-b59887220691"]
    biphasic = by_id["eeed4092-ac2f-4927-b951-33daf66dbb1b"]
    limb = by_id["a201d5f4-bf87-4ab1-ad4e-a75e99519675"]
    mastoid = by_id["2c6e5d2c-a0ed-45fe-99b7-fe5ae6a61ca9"]
    femur = by_id["bfc2a448-d60b-466f-b526-6bc94946f525"]

    single_text = " ".join(s["placeholder"] for s in single["sections"]).lower()
    assert "motilidad" in single_text and "unión gastroesofágica" in single_text
    assert "sospecha de fuga" in single_text and "deglución modificada" in single_text
    biphasic_text = " ".join(s["placeholder"] for s in biphasic["sections"]).lower()
    assert "doble contraste" in biphasic_text and "recubrimiento" in biphasic_text
    assert "no administrar efervescente" in biphasic_text
    limb_text = " ".join(s["placeholder"] for s in limb["sections"]).lower()
    assert "eje mecánico" in limb_text and "scanogram no permite" in limb_text
    assert "contractura de flexión" in limb_text
    mastoid_text = " ".join(s["placeholder"] for s in mastoid["sections"]).lower()
    assert "no es estudio apropiado" in mastoid_text and "erosión ósea" in mastoid_text
    femur_text = " ".join(s["placeholder"] for s in femur["sections"]).lower()
    assert "articulación de cadera y rodilla" in femur_text
    assert "fractura oculta" in femur_text
    for item in (single, biphasic, limb, mastoid, femur):
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]


def test_tanda_173_fistula_sialography_hsg_and_shoulder_protocol_guardrails():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    fistula = by_id["06c3d27d-87a5-45ad-a4e9-ac47e37c0f70"]
    sialography = by_id["27ad66c1-05cb-4697-98a7-6f28286da1ce"]
    hsg = by_id["2bd7920e-6fa6-41a0-875e-12eeae8a3793"]
    ac = by_id["b02eeb2d-7d3f-4b7c-ad83-6aaf43389064"]
    shoulder = by_id["fba69f10-3f15-4a06-820d-fe12433d3819"]
    fistula_text = " ".join(s["placeholder"] for s in fistula["sections"]).lower()
    assert "sepsis no controlada" in fistula_text and "trayecto ciego" in fistula_text
    assert "fístulas perianales" in fistula["sections"][3]["placeholder"].lower()
    sialography_text = " ".join(s["placeholder"] for s in sialography["sections"]).lower()
    assert "sialadenitis aguda" in sialography_text and "ecografía suele ser primera evaluación" in sialography_text
    assert "no establecen por sí solos sjögren" in sialography["sections"][2]["placeholder"].lower()
    hsg_text = " ".join(s["placeholder"] for s in hsg["sections"]).lower()
    assert "días 7–11" in hsg_text and "embarazo" in hsg_text and "intravasación" in hsg_text
    assert "espasmo" in hsg["sections"][2]["placeholder"].lower()
    assert "10–15°" in ac["sections"][0]["placeholder"]
    assert "alexander" in ac["sections"][0]["placeholder"].lower()
    assert "no rutinarias" in ac["sections"][0]["placeholder"].lower()
    assert "dos proyecciones ortogonales" in shoulder["sections"][0]["placeholder"].lower()
    assert "no forzar movimiento" in shoulder["sections"][0]["placeholder"].lower()
    for item in (fistula, sialography, hsg, ac, shoulder):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]


def test_tanda_174_humerus_biopsy_drainage_tips_and_vertebroplasty():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    humerus = by_id["cce02fb9-1044-40f5-97e3-52ecfeb0aa98"]
    biopsy = by_id["3df016d0-2f95-467b-96e7-73f30cf54f79"]
    drainage = by_id["a8c9523a-1dc2-46f5-8786-a520052a4c25"]
    tips = by_id["55956787-9dea-43f5-b29f-2cf33663a1af"]
    vertebro = by_id["14bfec3a-c0c6-4265-b878-571b09ca8784"]
    humerus_text = " ".join(s["placeholder"] for s in humerus["sections"]).lower()
    assert "proyecciones ortogonales" in humerus_text and "articulación glenohumeral y el codo" in humerus_text
    biopsy_text = " ".join(s["placeholder"] for s in biopsy["sections"]).lower()
    assert "riesgo hemorrágico" in biopsy_text and "medio de transporte" in biopsy_text
    assert "no un valor universal" in biopsy["sections"][3]["placeholder"].lower()
    drainage_text = " ".join(s["placeholder"] for s in drainage["sections"]).lower()
    assert "posición" in drainage_text and "abscesograma" in drainage_text
    assert "no aplicar umbral ni plazo fijo universal" in drainage["sections"][3]["placeholder"].lower()
    tips_text = " ".join(s["placeholder"] for s in tips["sections"]).lower()
    assert "vena porta principal y vci" in tips_text and "gradiente" in tips_text
    assert "4–6 semanas" in tips["sections"][3]["placeholder"]
    assert "doppler anormal aislado no indica revisión" in tips["sections"][3]["placeholder"].lower()
    vertebro_text = " ".join(s["placeholder"] for s in vertebro["sections"]).lower()
    assert "fuga extraósea" in vertebro_text and "detener inyección" in vertebro_text
    assert "dolor, función y calidad de vida" in vertebro["sections"][3]["placeholder"].lower()
    for item in (humerus, biopsy, drainage, tips, vertebro):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]



def test_tanda_175_small_bowel_mandible_hand_wrist_and_cervical_myelography():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    small_bowel = by_id["6c457c6c-d2ec-44d6-9cbf-a6224573e839"]
    mandible = by_id["fdb6d6da-f951-4a1c-a931-9ffb0de3de5a"]
    hand = by_id["42744721-14fd-4c0b-bb54-d1f8246eaa91"]
    wrist = by_id["3f3c1ff2-3ae4-4825-99ff-831c71d2ea94"]
    myelography = by_id["ecc301a3-d6b9-451b-b0f0-46c83411ea1d"]

    small_bowel_text = " ".join(s["placeholder"] for s in small_bowel["sections"]).lower()
    assert "hora individual" in small_bowel_text and "íleon terminal" in small_bowel_text
    assert "desafío de contraste" in small_bowel_text and "no aplicar un tiempo de tránsito universal" in small_bowel_text
    assert "enterografía seccional" in small_bowel["sections"][3]["placeholder"].lower()
    mandible_text = " ".join(s["placeholder"] for s in mandible["sections"]).lower()
    assert "tc maxilofacial sin contraste" in mandible_text and "trauma complejo" in mandible_text
    assert "proyecciones realmente obtenidas" in mandible["sections"][0]["placeholder"].lower()
    assert "no sustituye una serie específica de muñeca" in hand["description"].lower()
    assert "10–14 días" in hand["sections"][3]["placeholder"]
    assert "arcos de gilula" in wrist["sections"][1]["placeholder"].lower()
    assert "fractura oculta" in wrist["sections"][3]["placeholder"].lower()
    myelo_text = " ".join(s["placeholder"] for s in myelography["sections"]).lower()
    assert "c1–c2" in myelo_text and "aprobado para uso intratecal" in myelo_text
    assert "anticoagulantes/antiagregantes" in myelography["sections"][0]["placeholder"].lower()
    assert "tc-mielografía" in myelography["sections"][1]["placeholder"].lower()
    for item in (small_bowel, mandible, hand, wrist, myelography):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]



def test_tanda_176_pelvis_foot_knee_patella_and_sacrum_coccyx():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    pelvis = by_id["26fda4b0-73b4-45be-a0f7-ab87847abe5c"]
    foot = by_id["fe22a51e-7ad6-4e52-a79f-55f0b8df9410"]
    knee = by_id["8f2c1810-1204-47c2-a6c6-44ee74b31515"]
    patella = by_id["49b9074c-ab38-4b96-ae88-4c2a2e711aaa"]
    sacrum = by_id["be64a7d7-ffb2-4f56-96e3-657be8d880e1"]

    pelvis_text = " ".join(s["placeholder"] for s in pelvis["sections"]).lower()
    assert "no excluye fractura oculta" in pelvis_text
    assert "trauma pélvico de alta energía" in pelvis["sections"][3]["placeholder"].lower()
    foot_text = " ".join(s["placeholder"] for s in foot["sections"]).lower()
    assert "lisfranc" in foot_text and "no forzar apoyo" in foot["sections"][3]["placeholder"].lower()
    assert "tc sin contraste o rm sin contraste" in foot["sections"][3]["placeholder"].lower()
    assert "axial patelofemoral" in knee["description"].lower()
    assert "no excluir lesión meniscal" in knee["sections"][2]["placeholder"].lower()
    assert "no forzar flexión" in patella["sections"][0]["placeholder"].lower()
    assert "tc sin contraste" in patella["sections"][3]["placeholder"].lower()
    assert "rm sin contraste" in patella["sections"][3]["placeholder"].lower()
    sacrum_text = " ".join(s["placeholder"] for s in sacrum["sections"]).lower()
    assert "radiografía no excluye fractura oculta" in sacrum_text
    assert "trauma pélvico de alta energía" in sacrum["sections"][3]["placeholder"].lower()
    assert "coccigodinia persistente" in sacrum["sections"][3]["placeholder"].lower()
    for item in (pelvis, foot, knee, patella, sacrum):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]



def test_tanda_177_sinuses_tibia_ankle_kub_and_portable_chest():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    sinuses = by_id["05ba1048-5658-45e2-8b16-df131477edbd"]
    tibia = by_id["4bfd7516-2234-44c0-b59b-5cf63b2eb780"]
    ankle = by_id["5ca1e76b-86a2-40a0-b1b8-ab856a4dd474"]
    kub = by_id["ae073379-7025-4faa-8b12-c95ff93033bc"]
    chest = by_id["9e0714ba-02d0-41e6-a860-31f881e089d9"]

    sinuses_text = " ".join(s["placeholder"] for s in sinuses["sections"]).lower()
    assert "no se recomienda imagen" in sinuses["sections"][3]["placeholder"].lower()
    assert "no distinguen de forma fiable" in sinuses_text
    tibia_text = " ".join(s["placeholder"] for s in tibia["sections"]).lower()
    assert "toda su longitud" in tibia["sections"][0]["placeholder"].lower()
    assert "maisonneuve" in tibia_text and "articulaciones fuera del campo" in tibia["sections"][2]["placeholder"].lower()
    ankle_text = " ".join(s["placeholder"] for s in ankle["sections"]).lower()
    assert "ottawa" in ankle["sections"][0]["placeholder"].lower()
    assert "no inferir estabilidad ligamentaria" in ankle["sections"][1]["placeholder"].lower()
    assert "maisonneuve" in ankle["sections"][3]["placeholder"].lower()
    kub_text = " ".join(s["placeholder"] for s in kub["sections"]).lower()
    assert "no excluye litiasis" in kub_text and "radiopaco" in kub_text
    assert "tc abdominopélvica sin contraste" in kub["sections"][3]["placeholder"].lower()
    chest_text = " ".join(s["placeholder"] for s in chest["sections"]).lower()
    assert "magnificación ap" in chest_text
    assert "neumotórax/derrame pequeño" in chest["sections"][2]["placeholder"].lower()
    assert "trayecto, extremo" in chest["sections"][1]["placeholder"].lower()
    for item in (sinuses, tibia, ankle, kub, chest):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]



def test_tanda_178_chest_pa_lateral_special_views_and_telecardiogram():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    standard = by_id["2b560cb1-85b7-4580-b894-191384164a6b"]
    apical = by_id["ea6ea632-1406-486a-ae9d-b292b58cc07c"]
    decubitus = by_id["ec099914-9c89-447a-bb51-4f499929b29c"]
    expiratory = by_id["bb1b5ed7-d103-4ee8-a995-f0cf0e1c4710"]
    tele = by_id["df77c044-5298-45ed-9732-81caec94c448"]

    assert "solo en pa erecta" in standard["sections"][1]["placeholder"].lower()
    assert "por encima de los ápices" in apical["sections"][1]["placeholder"].lower()
    assert "valorar bases" in apical["sections"][1]["placeholder"].lower()
    assert "lado sospechoso abajo" in decubitus["sections"][0]["placeholder"].lower()
    assert "lado sospechoso arriba" in decubitus["sections"][0]["placeholder"].lower()
    assert "no excluye aspiración" in expiratory["sections"][1]["placeholder"].lower()
    assert "no solicitar espiración rutinaria" in expiratory["sections"][0]["placeholder"].lower()
    assert "180 cm/72 pulgadas" in tele["sections"][0]["placeholder"]
    assert "no inferir función cardíaca" in tele["sections"][1]["placeholder"].lower()
    for item in (standard, apical, decubitus, expiratory, tele):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]



def test_tanda_179_urography_penile_vascular_and_cerebral_dsa():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    rug = by_id["0bb8b701-3cc2-430c-adc8-7a610597c40c"]
    ivu = by_id["44a5107c-974f-4abb-8f2e-9c8a3e0ef6c7"]
    dicc = by_id["de928483-be4b-4be0-a667-39589f5b3306"]
    penile = by_id["2e8635f3-37d3-4166-ab8d-a64e3cf4e83e"]
    cerebral = by_id["6855cd08-4a75-41f1-a7c8-ded0cf9c2164"]

    rug_text = " ".join(s["placeholder"] for s in rug["sections"]).lower()
    assert "antes de cateterismo uretral ciego" in rug["sections"][0]["placeholder"].lower()
    assert "vcug" in rug_text and "30°" in rug["sections"][0]["placeholder"]
    assert "no ser fiable" in rug["sections"][1]["placeholder"].lower()
    ivu_text = " ".join(s["placeholder"] for s in ivu["sections"]).lower()
    assert "casi completamente sustituida" in ivu["description"].lower()
    assert "no es estudio inicial habitual de hematuria" in ivu["sections"][3]["placeholder"].lower()
    assert "función renal cuantitativa" in ivu["sections"][2]["placeholder"].lower()
    dicc_text = " ".join(s["placeholder"] for s in dicc["sections"]).lower()
    assert "infrecuentes" in dicc_text and "no se recomienda" in dicc["sections"][3]["placeholder"].lower()
    assert "no diagnosticar fuga venosa por un solo valor" in dicc["sections"][1]["placeholder"].lower()
    penile_text = " ".join(s["placeholder"] for s in penile["sections"]).lower()
    assert "solo cuando se considera revascularización" in penile["sections"][3]["placeholder"].lower()
    assert "no evalúa competencia veno-oclusiva" in penile["description"].lower()
    cerebral_text = " ".join(s["placeholder"] for s in cerebral["sections"]).lower()
    assert "vasos no cateterizados" in cerebral_text and "parcial" in cerebral["sections"][2]["placeholder"].lower()
    assert "parámetros de radiación" in cerebral["sections"][0]["placeholder"].lower()
    assert "sistema biplano si disponible" in cerebral["sections"][0]["placeholder"].lower()
    assert "lavado continuo o doble" in cerebral["sections"][0]["placeholder"].lower()
    for item in (rug, ivu, dicc, penile, cerebral):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]



def test_tanda_180_carotid_spinal_pulmonary_dacryocystography_and_orbits():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    carotid = by_id["547ab5f3-0ed2-4ce9-9042-d946199d6c5b"]
    spinal = by_id["acf53a02-3acf-4186-a457-a3be38a69fdf"]
    pulmonary = by_id["028937ff-6ec8-464c-b18f-309450c1673b"]
    dacryo = by_id["35c73634-6bdb-4203-b87f-a0635e08601b"]
    orbits = by_id["3afb4410-b56b-46f2-be18-1ef847c58486"]

    carotid_text = " ".join(s["placeholder"] for s in carotid["sections"]).lower()
    assert "nascet" in carotid_text and "near-occlusion" in carotid_text
    assert "territorios no estudiados" in carotid["sections"][2]["placeholder"].lower()
    assert "no es prueba de cribado inicial habitual" in carotid["sections"][3]["placeholder"].lower()
    spinal_text = " ".join(s["placeholder"] for s in spinal["sections"]).lower()
    assert "por pedículo y nivel" in spinal_text and "fase venosa" in spinal_text
    assert "no justifica interrumpir" in spinal["sections"][2]["placeholder"].lower()
    assert "pedículos relevantes" in spinal["sections"][2]["placeholder"].lower()
    pulmonary_text = " ".join(s["placeholder"] for s in pulmonary["sections"]).lower()
    assert "ctep h" in pulmonary_text or "cteph" in pulmonary_text
    assert "cateterismo derecho" in pulmonary_text
    assert "gammagrafía v/q" in pulmonary["sections"][3]["placeholder"].lower()
    dacryo_text = " ".join(s["placeholder"] for s in dacryo["sections"]).lower()
    assert "drenaje fisiológico" in dacryo["description"].lower()
    assert "umbral universal" in dacryo["sections"][2]["placeholder"].lower()
    assert "dacriocistitis aguda" in dacryo["sections"][3]["placeholder"].lower()
    orbit_text = " ".join(s["placeholder"] for s in orbits["sections"]).lower()
    assert "radiolúcido" in orbit_text and "ferromagnético" in orbit_text
    assert "tc de órbitas sin contraste" in orbits["sections"][3]["placeholder"].lower()
    for item in (carotid, spinal, pulmonary, dacryo, orbits):
        assert item["is_active"]
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]



def test_tanda_181_joint_arthrography_is_selective_and_modality_specific():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    expected = {
        "c5a1f9e2-6b37-4d18-9a42-0e71b6c3d801": "Artrografía de Hombro",
        "c5a1f9e2-6b37-4d18-9a42-0e71b6c3d802": "Artrografía de Cadera",
        "c5a1f9e2-6b37-4d18-9a42-0e71b6c3d803": "Artrografía de Rodilla",
        "c5a1f9e2-6b37-4d18-9a42-0e71b6c3d804": "Artrografía de Tobillo",
        "c5a1f9e2-6b37-4d18-9a42-0e71b6c3d805": "Artrografía de Muñeca",
    }
    items = [by_id[template_id] for template_id in expected]
    for template_id, item in zip(expected, items):
        assert item["name"] == expected[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][section["label"]]["text"] for section in item["sections"]] == [section["placeholder"] for section in item["sections"]]

    shoulder = " ".join(section["placeholder"] for section in by_id["c5a1f9e2-6b37-4d18-9a42-0e71b6c3d801"]["sections"]).lower()
    assert "inestabilidad" in shoulder and "aber" in shoulder and "desgarro parcial" in shoulder
    hip = " ".join(section["placeholder"] for section in by_id["c5a1f9e2-6b37-4d18-9a42-0e71b6c3d802"]["sections"]).lower()
    assert "radiografías" in hip and "artrosis moderada-avanzada" in hip and "cam/pincer" in hip
    knee = " ".join(section["placeholder"] for section in by_id["c5a1f9e2-6b37-4d18-9a42-0e71b6c3d803"]["sections"]).lower()
    assert "posoperatorio" in knee and "menisco" in knee and "no recomendar artro-rm rutinaria" in knee
    ankle = " ".join(section["placeholder"] for section in by_id["c5a1f9e2-6b37-4d18-9a42-0e71b6c3d804"]["sections"]).lower()
    assert "no es rutinaria" in ankle and "rm o tc sin contraste" in ankle
    wrist = " ".join(section["placeholder"] for section in by_id["c5a1f9e2-6b37-4d18-9a42-0e71b6c3d805"]["sections"]).lower()
    assert "radiocarpiano" in wrist and "mediocarpiano" in wrist and "1,5 t" in wrist



def test_tanda_182_vascular_and_ercp_templates_preserve_scope_and_safety():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    expected = {
        "d1a7b9c3-2e4f-4a60-8b12-5c7d9e0f1a23": "Angiografía Diagnóstica de Miembro Superior",
        "d2b8c0d4-3f50-4b71-9c23-6d8e0f1a2b34": "Angiografía Diagnóstica de Miembro Inferior (Runoff)",
        "e3c9d1e5-4a61-4c82-ad34-7e9f1a2b3c45": "Flebografía Diagnóstica de Miembro Superior",
        "f4dae2f6-5b72-4d93-be45-8f0a2b3c4d56": "Flebografía Diagnóstica de Miembro Inferior",
        "7a4e1c92-5d63-4f80-9a21-3c6e8f0b2d45": "Colangiopancreatografía Retrógrada Endoscópica (CPRE)",
    }
    for template_id, expected_name in expected.items():
        item = by_id[template_id]
        assert item["name"] == expected_name
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][section["label"]]["text"] for section in item["sections"]] == [section["placeholder"] for section in item["sections"]]

    upper_arterial = " ".join(s["placeholder"] for s in by_id["d1a7b9c3-2e4f-4a60-8b12-5c7d9e0f1a23"]["sections"]).lower()
    assert "mano" in upper_arterial and "no retrasar reperfusión" in upper_arterial
    lower_arterial = " ".join(s["placeholder"] for s in by_id["d2b8c0d4-3f50-4b71-9c23-6d8e0f1a2b34"]["sections"]).lower()
    assert "runoff" in lower_arterial and "no solicitarla solo para cartografiar" in lower_arterial
    upper_venous = " ".join(s["placeholder"] for s in by_id["e3c9d1e5-4a61-4c82-ad34-7e9f1a2b3c45"]["sections"]).lower()
    assert "dúplex" in upper_venous and "abducción" in upper_venous and "sujetos asintomáticos" in upper_venous
    lower_venous = " ".join(s["placeholder"] for s in by_id["f4dae2f6-5b72-4d93-be45-8f0a2b3c4d56"]["sections"]).lower()
    assert "no es apropiada como estudio inicial rutinario" in lower_venous and "reflujo" in lower_venous
    ercp = " ".join(s["placeholder"] for s in by_id["7a4e1c92-5d63-4f80-9a21-3c6e8f0b2d45"]["sections"]).lower()
    assert "guía" in ercp and "pancreatitis" in ercp and "drenaje final" in ercp


def test_tanda_183_biliary_enteroclysis_and_cavography_are_procedure_specific():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    ptc = by_id["8b5f2da3-6e74-4081-ab32-4d7f9a1b3c56"]
    ioc = by_id["9c6a3eb4-7f85-4192-bc43-5e8a0b1c4d67"]
    enteroclysis = by_id["c5d6e7f8-9012-4a34-bc56-d7e8f9012345"]
    svc = by_id["d1e2f3a4-b5c6-4789-8a01-2b3c4d5e6f70"]
    ivc = by_id["e2f3a4b5-c6d7-4890-9a12-3c4d5e6f7081"]
    for item in (ptc, ioc, enteroclysis, svc, ivc):
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
    assert ptc["defaults"] == {}
    for item in (ioc, enteroclysis, svc, ivc):
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]
    ptc_text = " ".join(s["placeholder"] for s in ptc["sections"]).lower()
    assert "coagulación" in ptc_text and "no se colocó drenaje" in ptc_text
    ioc_text = " ".join(s["placeholder"] for s in ioc["sections"]).lower()
    assert "variantes" in ioc_text and "uso selectivo" in ioc_text and "no está establecido" in ioc_text
    enteroclysis_text = " ".join(s["placeholder"] for s in enteroclysis["sections"]).lower()
    assert "distal al píloro" in enteroclysis_text and "uso selectivo" in enteroclysis_text
    assert "no usar como estudio rutinario" in enteroclysis_text
    svc_text = " ".join(s["placeholder"] for s in svc["sections"]).lower()
    assert "ct/ctv o mrv/mra" in svc_text or "ctv o mrv/mra" in svc_text
    assert "venografía por catéter no es estudio inicial rutinario" in svc_text
    assert "colaterales" in svc_text
    ivc_text = " ".join(s["placeholder"] for s in ivc["sections"]).lower()
    assert "duplicación/vci izquierda" in ivc_text and "penetración/perforación" in ivc_text
    assert "cavografía durante el procedimiento" in ivc_text




def test_tanda_185_pleural_cholecystostomy_kyphoplasty_nephrostomy_exchange_tips_revision():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    pleural = by_id["f1a2b3c4-d5e6-4789-a012-4b5c6d7e8f90"]
    chole = by_id["a2b3c4d5-e6f7-4890-b123-5c6d7e8f9012"]
    kypho = by_id["f4b5c6d7-e8f9-4012-ab34-567890abcdef"]
    neph_exchange = by_id["a5c7e9f1-2345-4b67-8c90-d1e2f3a4b5c6"]
    tips_revision = by_id["a7c9e1f3-5b6d-4f80-9a12-c3d5e7f90123"]
    for item in (pleural, chole, kypho, neph_exchange, tips_revision):
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]
    pleural_text = " ".join(s["placeholder"] for s in pleural["sections"]).lower()
    assert "ecografía torácica" in pleural_text and "sello de agua" in pleural_text
    assert "1,5 l" in pleural["sections"][3]["placeholder"].lower()
    assert "no debe trasladarse" in pleural["sections"][3]["placeholder"].lower()
    chole_text = " ".join(s["placeholder"] for s in chole["sections"]).lower()
    assert "transhepática" in chole_text and "transperitoneal" in chole_text
    assert "colangiografía" in chole["sections"][3]["placeholder"].lower()
    assert "4–6 semanas" in chole["sections"][3]["placeholder"]
    kypho_text = " ".join(s["placeholder"] for s in kypho["sections"]).lower()
    assert "coagulopatía no corregible" in kypho_text and "osteomielitis activa" in kypho_text
    assert "detenerse ante fuga" in kypho["sections"][3]["placeholder"].lower()
    neph_text = " ".join(s["placeholder"] for s in neph_exchange["sections"]).lower()
    assert "pyonefrosis" in neph_text and "mantener acceso" in neph_text
    assert "6–8 semanas" in neph_exchange["sections"][3]["placeholder"]
    assert "dentro de 24 h" in neph_exchange["sections"][3]["placeholder"]
    tips_text = " ".join(s["placeholder"] for s in tips_revision["sections"]).lower()
    assert "doppler" in tips_text and "manometría" in tips_text
    assert "menor de 12 mmhg" in tips_text or "ppg <12 mmhg" in tips_text
    assert "menor de 8 mmhg" in tips_text or "gradientes <8 mmhg" in tips_text



def test_tanda_184_renal_mesenteric_celiac_cystography_and_nephrostomy_guardrails():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    renal = by_id["f3a4b5c6-d7e8-4901-ab23-4d5e6f708192"]
    mesenteric = by_id["a4b5c6d7-e8f9-4012-bc34-5e6f708192a3"]
    celiac = by_id["b5c6d7e8-f901-4123-cd45-6f708192a3b4"]
    cystogram = by_id["d9e8f7a6-b5c4-4321-9876-5a4b3c2d1e0f"]
    nephrostomy = by_id["e0f1a2b3-c4d5-4678-9012-3a4b5c6d7e8f"]
    for item in (renal, mesenteric, celiac, cystogram, nephrostomy):
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]
    renal_text = " ".join(s["placeholder"] for s in renal["sections"]).lower()
    assert "no es prueba inicial rutinaria" in renal_text and "gradiente translesional" in renal_text
    mes_text = " ".join(s["placeholder"] for s in mesenteric["sections"]).lower()
    assert ("cta multifásica" in mes_text or "cta multifásica" in mesenteric["sections"][3]["placeholder"].lower()) and "sangrado intermitente" in mes_text
    celiac_text = " ".join(s["placeholder"] for s in celiac["sections"]).lower()
    assert "hepáticas (reemplazadas/accesorias)" in celiac_text and "territorios no opacificados" in celiac_text
    cyst_text = " ".join(s["placeholder"] for s in cystogram["sections"]).lower()
    assert "llenado activo" in cyst_text and "≥300 ml" in cyst_text and "contraste excretado iv" in cyst_text
    assert "intraperitoneal" in cyst_text and "extraperitoneal" in cyst_text
    neph_text = " ".join(s["placeholder"] for s in nephrostomy["sections"]).lower()
    assert "obstrucción infectada" in neph_text and "cáliz objetivo" in neph_text and "no fijar fecha universal" in neph_text


def test_builtin_catalog_has_unique_normalized_active_template_names():
    """Prevent exact-name duplicates across modalities and catalog files."""
    records = [item for _, item in _catalog_records() if item.get("is_active", True) is not False]

    def normalize_name(value):
        import unicodedata

        value = unicodedata.normalize("NFKD", value or "")
        value = "".join(char for char in value if not unicodedata.combining(char))
        return " ".join("".join(char.lower() if char.isalnum() else " " for char in value).split())

    names = [normalize_name(item.get("name")) for item in records]
    assert all(names), "Every active built-in template must have a name"
    assert len(names) == len(set(names)), "Active built-in template names must be unique after normalization"


def test_tanda_186_myelography_cavernosometry_and_lymphangiography_are_procedure_specific():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    ids = ["b8d0f2a4-6c8e-4012-a345-d6e8f0a1b2c3","c9e1f3a5-7d9f-4123-b456-e7f901a2b3c4","f1a0c005-0002-4000-8000-000000000001","f1a0c005-0002-4000-8000-000000000002","f1a0c005-0003-4000-8000-000000000001","f1a0c005-0003-4000-8000-000000000002"]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]

    thoracic = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    lumbar = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    assert "segmento torácico" in thoracic and "región lumbar" in lumbar
    assert "no usar gadolinio intratecal de rutina" in thoracic
    assert "no usar gadolinio intratecal de rutina" in lumbar
    caverno = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    caverno_graphy = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    assert "infrecuente" in caverno and "prueba infrecuente" in caverno_graphy
    assert "vena visible aislada no demuestra" in caverno_graphy
    pedal = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    nodal = " ".join(s["placeholder"] for s in by_id[ids[5]]["sections"]).lower()
    assert "poco utilizada" in pedal and "fugas infrainguinales" in pedal
    assert "guía ecográfica" in nodal and "sistema linfático central" in nodal


def test_tanda_187_aortoiliac_portal_and_biliary_interventions_remain_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "cr"}
    ids = ["f1a0c005-0004-4000-8000-000000000001","f1a0c005-0005-4000-8000-000000000001","76b199d3-c370-4b1c-882d-dde4ed8689f4","e47bdc17-8d07-4f72-b9c6-589ece56341e","4b6088fd-4efa-4a1a-abb6-5904c758f7f2","524ef15e-5750-448e-87b7-f716a6bd8fa4"]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert [item["defaults"][s["label"]]["text"] for s in item["sections"]] == [s["placeholder"] for s in item["sections"]]
    aorto = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    assert "no usar como cribado" in aorto and "runoff" in aorto
    splenic = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    assert "cierre/embolización del trayecto" in splenic and "no equipararla a hvpg" in splenic
    ptbd = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    stent = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    stones = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    exchange = " ".join(s["placeholder"] for s in by_id[ids[5]]["sections"]).lower()
    assert "alternativas consideradas" in ptbd and "no asumir stent" in ptbd
    assert "catéter de drenaje" in stent and "infección biliar activa" in stent
    assert "no declarar aclaramiento completo" in stones and "alternativa seleccionada" in stones
    assert "catéter preexistente" in exchange and "nueva punción" in exchange


def test_tanda_188_removes_shared_legacy_defaults_from_distinct_mr_protocols():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    ids = ["bb399104-2010-442b-9989-c0a3625a9996","c1554187-3913-4a39-8cd6-8e7b2e15c213","51c52205-3e95-4d0d-a329-d997d128b8b5","b04a19ef-8738-423f-a416-57b2ff9d0938","a82bc5f4-8882-4eab-a5e0-833ab3e4d1b1","036d461f-e063-4b59-9619-caf09aacc9a3","cf0ff502-8a6a-4421-ab12-ba65e32dd63d","3500d979-8299-4d00-bbd4-cddf25566354","ce49695b-391b-4e0d-89d6-5700d0d99170","3dcf55f7-c6ca-4920-9ecc-964cfeb2436b","6f73529b-35c7-452c-b396-f690653e64ac","9e3b1235-d09d-46e4-9794-30543d9a45e7","e08dc2c9-200d-4794-b859-f09685cc8548","b6d8f0a2-3456-4c78-9d01-e2f3a4b5c6d7","c7e9f1a3-4567-4d89-a012-f3a4b5c6d7e8","f8b0d2e4-6a8c-4e10-9f32-b4c6d8e0f123"]
    signatures = set()
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert set(item["defaults"]) == {"Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"}
        signature = tuple(item["defaults"][label]["text"] for label in ("Técnica", "Hallazgos", "Impresión Diagnóstica", "Recomendaciones"))
        assert signature not in signatures, item["name"]
        signatures.add(signature)
        assert [item["defaults"][section["label"]]["text"] for section in item["sections"]] == [section["placeholder"] for section in item["sections"]]
    assert len(signatures) == len(ids)


def test_tanda_189_abdominal_ct_protocols_are_distinct_and_phase_limited():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = ["2b33af14-a9ad-49d5-84a3-b1126b2cfa38","6daa2090-f5b8-4e97-9f62-d2b6dfadf55a","88d5ce51-211d-4a48-8543-c471f875b6c7","526d38a7-aef1-41ff-ab28-1436dd9a002a","6cfd1027-fa6d-4674-aacc-01c3269bd83a"]
    names = set()
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}
        assert item["name"] not in names
        names.add(item["name"])
    stone = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    single = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    liver = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    pancreas = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    renal = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "sin contraste iv" in stone and "no concluir ausencia de lesión visceral" in stone
    assert "una fase seleccionada" in single and "no inferir lavado" in single
    assert "li-rads solo si" in liver and "fase portal y tardía" in liver
    assert "fase pancreática" in pancreas and "arteria mesentérica superior" in pancreas
    assert "bosniak solo" in renal and "fase corticomedular" in renal


def test_tanda_190_cardiac_ct_tavi_colonography_and_ct_myelography_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = ["53b6386f-6f3c-47db-ade4-6a5abae6a824","3525bc4e-99fc-4609-8386-9df78b4e2d2a","66a8d05b-a506-4a97-b74a-b4e2bbf748d0","6d2a5247-290e-4dfb-97d1-ce7d36050eb2","d4ee5551-c158-4958-8cc6-725ecf0200ce"]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}
    ccta = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    cac = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    tavi = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    colon = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    myelo = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "cad-rads" in ccta and "score de calcio" in ccta
    assert "agatston" in cac and "no excluye placa no calcificada" in cac
    assert "plano anular" in tavi and "diámetros mínimos" in tavi
    assert "c-rads" in colon and "segmentos no evaluables" in colon
    assert "cortes finos" in myelo and "no es una tc simple de columna" in myelo


def test_tanda_191_spine_and_head_ct_protocols_preserve_distinct_scope():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = ["c8d53135-230d-415d-99cd-4069e4f03986","10e7264a-c7b5-4995-8e98-a5a655ad8dd5","d0ece97e-97e6-4cf3-955e-6a87189c67d8","759e759d-c52a-4048-92ca-3cf1e7d5c075","cf8d1d77-42b2-4917-ac71-f12888030d39"]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}
    trauma = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    degenerative = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    spectral = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    perfusion = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    head = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "sin contraste" in trauma and "no excluye lesión ligamentosa" in trauma
    assert "no imponer grosor fijo" in degenerative and "la rm es preferible" in degenerative
    assert "vnc equivale" in spectral and "mapa aislado" in spectral
    assert "sin retrasar el tratamiento" in perfusion and "curvas truncadas" in perfusion
    assert "tc simple" in head and "angio-tc/venografía-tc" in head


def test_tanda_192_head_maxillofacial_and_neck_ct_protocols_remain_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = ["a80b9f54-8323-4010-a535-6babea61cd23","b74a6a9a-115d-4f28-9f39-d799e1580c8b","39006ba9-430a-4231-bf07-73255a8b3ab9","a9c3708f-bcdd-4b9a-84c5-f097fdfd87e1","619a4de5-eac0-4674-8049-41e6819f102a"]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}
    combined = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    post = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    trauma = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    infection = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    neck = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no realizar ambas fases por rutina" in combined and "rm" in combined
    assert "no añadir fase simple de rutina" in post and "ctv/mrv" in post
    assert "sin contraste iv" in trauma and "contraste iv no mejora detección" in trauma
    assert "realce periférico" in infection and "no añadir fase simple rutinariamente" in infection
    assert "abscesos profundos" in neck and "no es cta" in neck


def test_tanda_193_specialized_joint_enterography_temporal_mediastinal_and_pelvic_ct_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = ["ae3bbcc1-ec01-4775-a696-892037160dd9","60b0d76f-a042-483c-96aa-90f7e269768b","92639c7e-0464-4faf-9590-9a062f546ce9","41744b66-d5f1-4152-a7b0-2b18bcdcf5a8","2b51055a-5838-486c-9e23-359e9ae2beec"]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["order"] for s in item["sections"]] == [0, 1, 2, 3]
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}
    joint = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    enterography = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    temporal = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    mediastinum = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    pelvis = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no existe un paquete universal" in joint and "articulación" in joint
    assert "contraste oral neutro" in enterography and "no declarar normalidad" in enterography
    assert "sin contraste iv" in temporal and "mastoiditis coalescente complicada" in temporal
    assert "no es rutinaria" in mediastinum and "mri torácica" in mediastinum
    assert "una única fase" in pelvis and "no extrapolar hallazgos al abdomen" in pelvis

def test_tanda_194_pelvic_skullbase_sinus_urographic_and_chestwall_ct_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "404ba098-fbe4-4168-9ff7-f87e746b17d1",
        "fa0975c1-e460-4e61-b8c1-f1ddf0c35cad",
        "137ea584-7ecd-43e8-90b0-93cd2ffcc539",
        "658b78f9-395a-4595-a163-0a7a557fa2bd",
        "cae16721-e990-4cd9-9c44-996634bbf8aa",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    pelvis = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    skullbase = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    sinus = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    uro = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    chestwall = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no extender conclusiones fuera del campo adquirido" in pelvis
    assert "no diagnosticar ni excluir microadenoma" in skullbase
    assert "no indicar imagen para rinosinusitis aguda no complicada" in sinus
    assert "estratificada por riesgo" in uro and "cistoscopia" in uro
    assert "reconstrucción 3d solo si aporta" in chestwall

def test_tanda_195_trauma_screening_incidental_nodule_hrct_and_routine_chest_ct_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "67323a6b-6fc2-483b-8174-d6966cff554d",
        "09ec57ae-3d1c-4035-b992-0630996ca8f1",
        "3828ab9d-5ef6-4bc7-b133-d49928c88fbc",
        "007085d3-2add-451e-b107-53f2939a2814",
        "8427e723-1925-4a85-aad6-5ed42a56ad34",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    trauma = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    screening = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    incidental = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    hrct = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    routine = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no concluir ausencia de lesión vascular" in trauma
    assert "lung-rads v2026" in screening and "cribado" in screening
    assert "fleischner 2017" in incidental and "no asignar lung-rads" in incidental
    assert "atrapamiento aéreo" in hrct and "series no adquiridas" in hrct
    assert "no es estudio de cribado de baja dosis" in routine and "hrct" in routine

def test_tanda_196_contrast_oncology_peripheral_and_native_aortic_cta_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "af7826a3-bdcb-4386-8167-d1956bbcc918",
        "9141f885-5762-4b37-84a4-e1e9aef25a50",
        "5c095ef1-59a4-4d2b-8b91-38ef4571b114",
        "dd8a2d08-82af-41cc-9a20-1613700bea82",
        "98e0af4b-721c-4a43-8275-c1b054547599",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    contrast = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    oncology = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    peripheral = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    abdominal = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    thoracic = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no excluir tep" in contrast and "fase venosa" in contrast
    assert "recist 1.1" in oncology and "deauville" in oncology
    assert "no declarar runoff distal" in peripheral and "revascularización" in peripheral
    assert "outer-to-outer" in abdominal and "post-evar" in abdominal
    assert "ecg-gating" in thoracic and "no incluye abdomen/pelvis" in thoracic

def test_tanda_197_cervical_intracranial_pulmonary_pelvic_and_mesenteric_cta_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "e0414a93-5dfb-46ee-ab68-be7dff2f671e",
        "212c4a66-08c3-4d3f-8e4a-e8cfc9aeb114",
        "c3dd6123-8fe4-4c65-b5b0-de9bfd9e78a7",
        "2c4c884b-8d07-4f34-9935-7fa7b198eb9a",
        "9c0f877a-9b6c-440e-8889-319f6777ac59",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    carotid = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    cerebral = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    pe = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    pelvis = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    mesenteric = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "nas cet" not in carotid and "nascet" in carotid
    assert "no calcularlos ni descartarlos en cta aislada" in cerebral
    assert "no excluir tep" in pe and "dímero" in pe
    assert "no declarar permeabilidad distal/runoff" in pelvis
    assert "isquemia mesentérica aguda" in mesenteric and "fase venosa portal" in mesenteric

def test_tanda_198_dental_sinus_tmj_renal_cta_and_cerebral_ctv_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "c6b2a1d4-5e7f-4a8b-9c0d-1e2f3a4b5c6d",
        "d7c3b2e5-6f80-4b9c-a1d2-2f3a4b5c6d7e",
        "e8d4c3f6-7a91-4cad-b2e3-3a4b5c6d7e8f",
        "d8a4b6c2-1f30-4e7a-9b51-6c2d8e0f4a71",
        "f1a0c003-0001-4000-8000-000000000001",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    dental = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    sinus = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    tmj = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    renal = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    ctv = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no es examen de cribado" in dental and "canal mandibular" in dental
    assert "no usar cbct para rinosinusitis aguda" in sinus and "tejidos blandos" in sinus
    assert "mri es preferible" in tmj and "desplazamiento discal" in tmj
    assert "egfr <30" in renal and "no atribuir hipertensión" in renal
    assert "retardo optimizado" in ctv and "fase arterial cta" in ctv

def test_tanda_199_prosthesis_orbits_shoulder_and_elbow_ct_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "f1a0c003-0001-4000-8000-000000000002",
        "f1a0c003-0001-4000-8000-000000000003",
        "f1a0c003-0001-4000-8000-000000000004",
        "f1a0c003-0001-4000-8000-000000000005",
        "f1a0c003-0001-4000-8000-000000000006",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    prosthesis = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    orbit_trauma = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    orbit_infection = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    shoulder = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    elbow = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "radiografías suelen ser la imagen inicial" in prosthesis and "no excluir infección" in prosthesis
    assert "sin contraste iv" in orbit_trauma and "no excluye lesión del globo" in orbit_trauma
    assert "con contraste yodado iv" in orbit_infection and "celulitis postseptal" in orbit_infection
    assert "no usar como estudio inicial rutinario" in shoulder and "manguito" in shoulder
    assert "radiografías constituyen la evaluación inicial" in elbow and "ligamentaria" in elbow

def test_tanda_200_wrist_hand_hip_knee_and_ankle_ct_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "f1a0c003-0001-4000-8000-000000000007",
        "f1a0c003-0001-4000-8000-000000000008",
        "f1a0c003-0001-4000-8000-000000000009",
        "f1a0c003-0001-4000-8000-000000000010",
        "f1a0c003-0001-4000-8000-000000000011",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    wrist = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    hand = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    hip = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    knee = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    ankle = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "tfcc" in wrist and "mri sin contraste" in wrist
    assert "luxofractura cmc" in hand and "fracturas agudas simples" in hand
    assert "mri sin contraste es apropiada" in hip and "pelvis completa" in hip
    assert "meseta tibial" in knee and "meniscal" not in knee
    assert "ottawa ankle rules" in ankle and "estabilidad ligamentaria" in ankle


def test_tanda_201_foot_evar_aortic_trauma_and_abdominopelvic_trauma_ct_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "ct"}
    ids = [
        "f1a0c003-0001-4000-8000-000000000012",
        "f1a0c003-0001-4000-8000-000000000013",
        "f1a0c003-0001-4000-8000-000000000014",
        "5ec0c70c-f899-495e-a4b5-298cad22f917",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    foot = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    evar = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    aortic_trauma = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    abdominopelvic = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    assert "lisfranc" in foot and "estabilidad ligamentaria" in foot
    assert "endofuga" in evar and "volumen" in evar and "fases" in evar
    assert "grado svs" in aortic_trauma and "fase arterial" in aortic_trauma
    assert "fase portovenosa" in abdominopelvic and "contraste oral de rutina" in abdominopelvic


def test_tanda_202_breast_mammography_ductography_and_biopsy_templates_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mg"}
    ids = [
        "09acd410-0fe5-430a-b53e-548a5e32e045",
        "be1fb0a1-1d49-4700-b564-44318ba4a7bc",
        "748df0e9-4e44-49f8-ad9d-1de1f8452923",
        "10238549-36d6-470f-9185-ffaf011ce44d",
        "0772e1c4-0d15-481b-b09f-c4409cdb7c27",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    duct = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    dbt = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    screening = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    cnb = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    post = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no es la prueba inicial" in duct and "secreción patológica" in duct
    assert "2d sintetizadas" in dbt and "no son equivalentes a cem" in dbt
    assert "paciente asintomática" in screening and "bi-rads 0" in screening
    assert "cnb" in cnb and "no vab" in cnb and "concordancia radiológico-patológica" in cnb
    assert "mastectomía total" in post and "cirugía conservadora" in post


def test_tanda_203_cem_diagnostic_views_implants_and_vacuum_biopsy_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mg"}
    ids = [
        "3240b4b3-7ff7-4b4d-b207-05443a62fd54",
        "b13072d2-9142-4a21-b85f-617b2d464c1c",
        "91d25915-31ab-4fbe-a454-c6e96bc172f8",
        "485008db-5b8a-4f75-bd95-aa9143dbf645",
        "16d138f0-9773-4eee-9146-45b87bf8e2e7",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item["defaults"] == {}

    vab = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    diagnostic = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    cem = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    views = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    eklund = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "vab" in vab and "concordancia" in vab and "calcificaciones" in vab
    assert "bi-rads final" in diagnostic and "síntoma" in diagnostic
    assert "recombinadas" in cem and "contraste yodado" in cem and "baja energía" in cem
    assert "adicionales" in views and "estudio diagnóstico de base" in views
    assert "eklund" in eklund and "no es protocolo específico de rotura" in eklund


def test_tanda_204_mr_mrcp_tmj_mandible_hip_and_stroke_protocols_are_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    ids = [
        "c907427e-eb5f-49a6-af4a-13470ca39e1b",
        "b969d09d-d5e5-42f0-bc5a-be309edcc857",
        "f10c7325-3fb9-4035-8797-bca34b975100",
        "4485e17c-dbcc-4cf4-aa77-f9428ba73f7d",
        "3aaa2fdb-814a-4f75-a02c-efb7ce465870",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item.get("defaults", {}) == {}

    mrcp = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    tmj = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    jaw = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    hip = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    stroke = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "t2 fuertemente ponderadas" in mrcp and "no es requisito" in mrcp
    assert "boca cerrada y abierta" in tmj and "t2 cuando" in tmj
    assert "artefacto dental" in jaw and "cbct" in jaw
    assert "no es artro-rm" in hip and "radiografías" in hip
    assert "dwi" in stroke and "no retrasar" in stroke and "no es rutinario" in stroke


def test_tanda_205_csf_dementia_epilepsy_ms_and_tumor_mr_templates_are_safe_and_distinct():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    ids = [
        "bb399104-2010-442b-9989-c0a3625a9996",
        "c1554187-3913-4a39-8cd6-8e7b2e15c213",
        "51c52205-3e95-4d0d-a329-d997d128b8b5",
        "b04a19ef-8738-423f-a416-57b2ff9d0938",
        "a82bc5f4-8882-4eab-a5e0-833ab3e4d1b1",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item.get("defaults", {}) == {}

    csf = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    dementia = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    epilepsy = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    ms = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    tumor = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "contraste de fase" in csf and "no selecciona pacientes" in csf
    assert "no diagnosticar alzheimer" in dementia and "volumetría" in dementia
    assert "harness-mri" in epilepsy and "no es rutinario" in epilepsy
    assert "mcdonald 2024" in ms and "no declarar cumplidos criterios" in ms
    assert "no asignar grado tumoral" in tumor and "rano 2.0" in tumor


def test_tanda_206_routine_contrast_cranial_nerve_elbow_and_postoperative_spine_templates():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    ids = [
        "036d461f-e063-4b59-9619-caf09aacc9a3",
        "8fa79cf2-1624-4aba-84e2-4bf3b6c28d95",
        "44c0ec85-c107-45bd-b0b4-030b11fee599",
        "506e9c61-9356-4a92-8028-69f13c9499b3",
        "a9e1869a-6a0d-4a0e-afdf-8aed9b9adbe6",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item.get("defaults", {}) == {}

    routine = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    contrast = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    nerves = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    elbow = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    postop = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "sin contraste iv" in routine and "no declarar normalidad" in routine
    assert "no se administró" in contrast and "no están implícitas" in contrast
    assert "alta resolución" in nerves and "contraste iv" in nerves
    assert "sin contraste iv de rutina" in elbow and "no indicar reinserción" in elbow
    assert "fibrosis epidural" in postop and "síntomas nuevos/progresivos" in postop


def test_tanda_207_myelopathy_whole_neuraxis_and_segmental_spine_templates():
    by_id = {item["id"]: item for modality, item in _catalog_records() if modality == "mr"}
    ids = [
        "cf0ff502-8a6a-4421-ab12-ba65e32dd63d",
        "3500d979-8299-4d00-bbd4-cddf25566354",
        "52e0d7da-27c5-43b8-9ed9-395056a332ef",
        "64df8672-1a2c-4441-a342-42b5a4f08da2",
        "c7c9ef86-891f-43f3-8bc7-16cf83ceb66a",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert len(item["sections"]) == 4
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])
        assert item.get("defaults", {}) == {}

    myelopathy = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    whole = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    cervical = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    thoracic = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    lumbar = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no implica rm de columna completa de rutina" in myelopathy
    assert "siempre dentro de 24 horas" in whole
    assert "angio-rm" in cervical and "no rutinario" in cervical
    assert "control de fractura en 6–12 semanas" not in thoracic
    assert "sin signos de alarma" in lumbar and "no recomendar fisioterapia" in lumbar


def test_tanda_208_neck_salivary_shoulder_liver_and_mri_breast_biopsy_templates():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "b1b1a340-da92-4ce4-a792-d71325c38e60",
        "f307d2dc-c636-4620-9d54-646beefe0ff5",
        "ce49695b-391b-4e0d-89d6-5700d0d99170",
        "5f57416d-2c33-475f-a855-a62a735ced24",
        "3dcf55f7-c6ca-4920-9ecc-964cfeb2436b",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])

    neck = " ".join(s["placeholder"] for s in by_id[ids[0]]["sections"]).lower()
    salivary = " ".join(s["placeholder"] for s in by_id[ids[1]]["sections"]).lower()
    shoulder = " ".join(s["placeholder"] for s in by_id[ids[2]]["sections"]).lower()
    liver = " ".join(s["placeholder"] for s in by_id[ids[3]]["sections"]).lower()
    breast = " ".join(s["placeholder"] for s in by_id[ids[4]]["sections"]).lower()
    assert "no realizar arm de rutina" in neck
    assert "sialografía-rm" in salivary and "no sustituye evaluación histológica" in salivary
    assert "sin gadolinio intravenoso" in shoulder and "artro-rm es un examen separado" in shoulder
    assert "fase portal venosa" in liver and "no debe confundirse con lavado mayor" in liver
    assert "si persiste no visible, cancelar/no biopsiar" in breast
    assert "localización prequirúrgica posterior es un procedimiento separado" in breast


def test_tanda_209_splits_mri_breast_and_wrist_compound_templates():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    staging = by_id["f55add54-2558-4bbb-9bb1-af9e01b66ef7"]
    response = by_id["f1a0c00b-0001-4000-8000-000000000001"]
    unilateral = by_id["6f73529b-35c7-452c-b396-f690653e64ac"]
    followup = by_id["f1a0c00b-0001-4000-8000-000000000002"]
    wrist_noncontrast = by_id["9e3b1235-d09d-46e4-9794-30543d9a45e7"]
    wrist_contrast = by_id["f1a0c00b-0001-4000-8000-000000000003"]

    assert "estadificación" in staging["name"].lower()
    assert "respuesta" not in staging["name"].lower()
    assert "respuesta" in response["name"].lower()
    assert "neoadyuvante" in response["name"].lower()
    assert "seguimiento" not in unilateral["name"].lower()
    assert "seguimiento" in followup["name"].lower()
    assert "visible solo por rm" in followup["name"].lower()
    assert "sin contraste intravenoso" in wrist_noncontrast["name"].lower()
    assert "sin y con contraste intravenoso" in wrist_contrast["name"].lower()

    for item in [staging, response, unilateral, followup, wrist_noncontrast, wrist_contrast]:
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])

    response_text = " ".join(s["placeholder"] for s in response["sections"]).lower()
    followup_text = " ".join(s["placeholder"] for s in followup["sections"]).lower()
    assert "rm basal pretratamiento" in response_text
    assert "no declarar respuesta patológica completa" in response_text
    assert "no se utiliza para seguimiento de hallazgos birads 3 de mamografía/ecografía" in followup["description"].lower()
    assert "no usar rm para diferir biopsia indicada" in followup_text


def test_tanda_210_pancreas_pelvis_and_prostate_workflows_are_distinct_and_safe():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    pancreas = by_id["657d1962-d0af-4d71-8eab-a8f96bfd49a9"]
    biliary_mrcp = by_id["c907427e-eb5f-49a6-af4a-13470ca39e1b"]
    assert "no es una MRCP biliar primaria" in pancreas["description"]
    assert "no clasificar quistes pancreáticos desde una MRCP no dedicada" in biliary_mrcp["sections"][2]["placeholder"].lower()

    pelvic = by_id["6830aa74-b57d-4c58-a4a5-61936531dfb2"]
    assert pelvic["defaults"] == {}
    assert all(not (section["default_text"] or "").strip() for section in pelvic["sections"])

    mapping = by_id["91b5fb30-208d-430c-88ca-8ba82807d71c"]
    diagnostic = by_id["c98e4348-63e0-4360-b932-505b838aa283"]
    surveillance = by_id["3f084798-38a3-44a8-8009-1abb77f4136b"]
    assert "no es el procedimiento de biopsia" in mapping["description"]
    assert "no es el informe de vigilancia activa" in diagnostic["description"]
    assert "no es el informe diagnóstico inicial" in surveillance["description"]
    active_text = " ".join(section["placeholder"] for section in surveillance["sections"]).lower()
    assert "pi-qual v2 2 o 3" in active_text
    assert "pi-qual ≥4" not in active_text
    assert "pi-qual v2 1" in active_text and "precise x" in active_text
    assert all(item["defaults"] == {} for item in (pancreas, pelvic, mapping, diagnostic, surveillance))


def test_tanda_211_removes_hidden_defaults_and_updates_rectal_staging():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    reviewed_ids = [
        "4bf1d297-3d74-4e36-aa08-f9c8b053c79f",
        "17d55fff-a8a9-451e-bfc4-781fe0308f97",
        "7128d087-e578-4489-9503-2c182bfe2b6a",
        "0782d1bd-cde7-412f-8db1-62e2b879c630",
        "5864373d-9b66-4fa4-8bf1-ac021cb7d168",
    ]
    for template_id in reviewed_ids:
        item = by_id[template_id]
        assert item["defaults"] == {}
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    rectal = by_id[reviewed_ids[0]]
    rectal_text = " ".join(section["placeholder"] for section in rectal["sections"]).lower()
    assert "no se recomienda de rutina" in rectal_text
    assert "no informar categoría intermedia mrf amenazada 1–2 mm" in rectal_text
    assert "cN0/posible cN+/cN+" in rectal_text

    knee = by_id[reviewed_ids[2]]
    assert knee["name"] == "RM de Rodilla sin Contraste Intravenoso"
    assert "artro-rm directa es procedimiento distinto" in knee["sections"][0]["placeholder"].lower()
    assert "no prescribir fisioterapia" in knee["sections"][3]["placeholder"].lower()



def test_tanda_212_ankle_bladder_mra_and_mrv_templates_are_safe_and_distinct():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "e08dc2c9-200d-4794-b859-f09685cc8548",
        "b02c677a-1a08-4248-b73d-53f6461e355c",
        "389df291-578c-4c56-b4d2-2af63faabe43",
        "b02c50d0-b0a1-4183-ac18-f1aa33d05b66",
        "82e2ac30-ed18-4414-8c90-f41848348dfa",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])

    ankle = by_id[ids[0]]
    bladder = by_id[ids[1]]
    cervical = by_id[ids[2]]
    intracranial = by_id[ids[3]]
    mrv = by_id[ids[4]]
    assert ankle["name"] == "RM de Tobillo sin Contraste Intravenoso"
    assert "contraste iv no es rutinario" in ankle["description"].lower()
    assert "sin asignar vi-rads" in bladder["sections"][0]["placeholder"].lower()
    assert "no puntuar" in bladder["sections"][1]["placeholder"].lower()
    assert "extracraneales" in cervical["description"].lower()
    assert "intracraneales" in intracranial["description"].lower()
    assert "ce-mrv" in mrv["sections"][0]["placeholder"].lower()
    assert "no diagnosticar trombosis por asimetría aislada" in mrv["sections"][2]["placeholder"].lower()



def test_tanda_213_runoff_orbits_adrenal_cisternography_and_breast_localization_are_distinct():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "eab5c02a-fe2a-4762-854e-48c97791cd8b",
        "df349bd7-629d-492a-b625-094ed43e031e",
        "f4a5b6c7-d8e9-4f10-a2b3-c4d5e6f70819",
        "f5b6c7d8-e9f0-4a12-b3c4-d5e6f708192a",
        "f6c7d8e9-f012-4a3b-8c5d-6e7f8091a2b3",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [s["id"] for s in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((s["placeholder"] or "").strip() for s in item["sections"])
        assert all(not (s["default_text"] or "").strip() for s in item["sections"])

    runoff = by_id[ids[0]]
    orbits = by_id[ids[1]]
    adrenal = by_id[ids[2]]
    cisternography = by_id[ids[3]]
    localization = by_id[ids[4]]
    assert "revascularización" in runoff["description"].lower()
    assert "t1 fs postgadolinio" in orbits["sections"][0]["placeholder"].lower()
    assert "caída heterogénea no es diagnóstica" in adrenal["sections"][1]["placeholder"].lower()
    assert "no confundir con dsm/ctm para fugas espinales" in cisternography["sections"][3]["placeholder"].lower()
    assert "no es factible" in localization["description"].lower()
    assert "no realizar biopsia" in localization["sections"][0]["placeholder"].lower()


def test_tanda_214_cardiac_mri_splits_acute_mi_and_cleans_hidden_defaults():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    reviewed_ids = [
        "f1a0c002-0001-4000-8000-000000000001",
        "f1a0c002-0001-4000-8000-000000000002",
        "f1a0c002-0001-4000-8000-000000000003",
        "f1a0c002-0001-4000-8000-000000000004",
        "f1a0c002-0001-4000-8000-000000000005",
        "f1a0c002-0001-4000-8000-000000000006",
    ]
    for template_id in reviewed_ids:
        item = by_id[template_id]
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    chronic = by_id[reviewed_ids[0]]
    acute = by_id[reviewed_ids[5]]
    assert "crónica" in chronic["name"].lower()
    assert "infarto agudo" in acute["name"].lower()
    assert "no es el protocolo de caracterización de infarto agudo" in chronic["description"].lower()
    assert "no debe retrasar" in acute["sections"][3]["placeholder"].lower()
    assert "mvo" in acute["sections"][1]["placeholder"].lower()

    stress = by_id[reviewed_ids[1]]
    assert "estrés farmacológico" in stress["description"].lower()
    myocarditis = by_id[reviewed_ids[2]]
    myocarditis_text = " ".join(section["placeholder"] for section in myocarditis["sections"]).lower()
    assert "≥1 marcador t1-based y ≥1 t2-based" in myocarditis_text
    assert "no cumple el criterio combinado" in myocarditis_text

    congenital = by_id[reviewed_ids[4]]
    assert "fontan" in congenital["description"].lower()
    assert "fallot" in congenital["description"].lower()
    assert "no calcularlo si hay shunts múltiples" in congenital["sections"][1]["placeholder"].lower()


def test_tanda_215_renal_mesenteric_hip_and_venous_mrv_are_distinct_and_have_no_hidden_defaults():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "f1a0c002-0002-4000-8000-000000000001",
        "f1a0c002-0002-4000-8000-000000000002",
        "f1a0c002-0002-4000-8000-000000000003",
        "f1a0c002-0001-4000-8000-000000000007",
        "f1a0c002-0001-4000-8000-000000000008",
        "f1a0c002-0002-4000-8000-000000000004",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    renal, mesenteric, hip, central, portal, iliocavo = [by_id[i] for i in ids]
    assert "arterias renales" in renal["description"].lower()
    assert "arterias mesentéricas" in mesenteric["description"].lower()
    assert "no debe retrasar" in mesenteric["sections"][3]["placeholder"].lower()
    assert "contraste intraarticular" in hip["sections"][0]["placeholder"].lower()
    assert "no incluye protocolo iliocavo" in central["description"].lower()
    assert "sistema venoso iliocavo" in iliocavo["name"].lower()
    assert "no asignar relevancia clínica" in iliocavo["sections"][2]["placeholder"].lower()
    assert "budd-chiari" in portal["description"].lower()


def test_tanda_216_gynecologic_mr_templates_have_no_hidden_defaults_and_respect_scoring_limits():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "f1a0c002-0001-4000-8000-000000000009",
        "f1a0c002-0001-4000-8000-000000000010",
        "f1a0c002-0001-4000-8000-000000000011",
        "f1a0c002-0001-4000-8000-000000000012",
        "f1a0c002-0001-4000-8000-000000000013",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])
        assert all((section["placeholder"] or "").strip() for section in item["sections"])

    endometriosis, fibroids, cervix, endometrium, adnexal = [by_id[i] for i in ids]
    assert "enfermedad peritoneal superficial microscópica" in endometriosis["description"].lower()
    assert "zona de unión aislado" in fibroids["sections"][1]["placeholder"].lower()
    assert "evaluación sistémica" in cervix["sections"][2]["placeholder"].lower()
    assert "lvsi" in endometrium["sections"][1]["placeholder"].lower()
    assert "no-dce" in adnexal["sections"][0]["placeholder"].lower()
    assert "sin forzar score" in adnexal["sections"][2]["placeholder"].lower()



def test_tanda_217_mrs_aortic_and_urethral_mr_templates_have_no_hidden_defaults():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "f1a0c002-0001-4000-8000-000000000014",
        "f1a0c002-0001-4000-8000-000000000015",
        "f1a0c002-0001-4000-8000-000000000016",
        "f1a0c002-0003-4000-8000-000000000001",
        "f1a0c002-0003-4000-8000-000000000002",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    tumor, epilepsy, metabolic, aorta, urethra = [by_id[i] for i in ids]
    tumor_text = " ".join(section["placeholder"] for section in tumor["sections"]).lower()
    epilepsy_text = " ".join(section["placeholder"] for section in epilepsy["sections"]).lower()
    metabolic_text = " ".join(section["placeholder"] for section in metabolic["sections"]).lower()
    aorta_text = " ".join(section["placeholder"] for section in aorta["sections"]).lower()
    urethra_text = " ".join(section["placeholder"] for section in urethra["sections"]).lower()
    assert "no establece por sí sola histología" in tumor_text
    assert "zona epileptógena confirmada" in epilepsy_text
    assert "pico aislado" in metabolic_text
    assert "perpendicular al eje central" in aorta_text
    assert "divertículo uretral femenino" in urethra["description"].lower()
    assert "uretra femenina completa" in urethra_text



def test_tanda_218_shoulder_arthrography_and_hand_foot_mri_have_no_hidden_defaults():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "b6d8f0a2-3456-4c78-9d01-e2f3a4b5c6d7",
        "c7e9f1a3-4567-4d89-a012-f3a4b5c6d7e8",
        "f8b0d2e4-6a8c-4e10-9f32-b4c6d8e0f123",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    shoulder, hand, foot = [by_id[i] for i in ids]
    shoulder_text = " ".join(section["placeholder"] for section in shoulder["sections"]).lower()
    hand_text = " ".join(section["placeholder"] for section in hand["sections"]).lower()
    foot_text = " ".join(section["placeholder"] for section in foot["sections"]).lower()
    assert "no es estudio inicial universal" in shoulder["description"].lower()
    assert "confirmación intraarticular" in shoulder_text
    assert "contraste iv no es rutinario" in hand["description"].lower()
    assert "no informar estructuras carpianas no incluidas" in hand_text
    assert "mortaja tibiotalar fuera del campo" in foot_text
    assert "contraste iv no es rutinario" in foot_text



def test_tanda_219_spine_rectal_and_cardiac_mr_templates_have_no_hidden_defaults():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "3dfa4f0a-883f-4c49-9b3a-0b2aec7da327",
        "17e64cc2-38d7-4c3b-8dce-107f5454f8d4",
        "4c1fc7fa-a233-427d-88f4-2c1f0bc00ee7",
        "f1a0c002-0004-4000-8000-000000000001",
        "f1a0c002-0004-4000-8000-000000000002",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    infection, csf_leak, rectal, hcm, arrhythmogenic = [by_id[i] for i in ids]
    infection_text = " ".join(section["placeholder"] for section in infection["sections"]).lower()
    leak_text = " ".join(section["placeholder"] for section in csf_leak["sections"]).lower()
    rectal_text = " ".join(section["placeholder"] for section in rectal["sections"]).lower()
    hcm_text = " ".join(section["placeholder"] for section in hcm["sections"]).lower()
    arrhythmogenic_text = " ".join(section["placeholder"] for section in arrhythmogenic["sections"]).lower()
    assert "no usar solo fase poscontraste" in infection_text
    assert "t2 axial fs" in leak_text
    assert "respuesta casi completa" in rectal_text
    assert "gradiente por rm no sustituye doppler" in hcm_text
    assert "criterio mayor morfofuncional de padua" in arrhythmogenic_text



def test_tanda_220_congenital_and_infiltrative_cardiac_mr_templates_have_no_hidden_defaults():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "f1a0c002-0004-4000-8000-000000000003",
        "f1a0c002-0004-4000-8000-000000000004",
        "f1a0c002-0004-4000-8000-000000000005",
        "f1a0c002-0004-4000-8000-000000000006",
        "f1a0c002-0004-4000-8000-000000000007",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    fontan, tof, iron, amyloid, sarcoid = [by_id[i] for i in ids]
    fontan_text = " ".join(section["placeholder"] for section in fontan["sections"]).lower()
    tof_text = " ".join(section["placeholder"] for section in tof["sections"]).lower()
    iron_text = " ".join(section["placeholder"] for section in iron["sections"]).lower()
    amyloid_text = " ".join(section["placeholder"] for section in amyloid["sections"]).lower()
    sarcoid_text = " ".join(section["placeholder"] for section in sarcoid["sections"]).lower()
    assert "no forzar qp/qs" in fontan_text
    assert "no recomendar reemplazo valvular por un único parámetro" in tof_text
    assert "no extrapolar esos umbrales a 3 t" in iron_text
    assert "no distingue de forma definitiva al de attr" in amyloid_text
    assert "fdg-pet" in sarcoid_text and "cmr normal" in sarcoid_text



def test_tanda_221_abdominal_splenic_and_hip_ultrasound_templates_have_no_hidden_defaults():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "79fe2c44-0d74-4436-ada6-882a2c77bd3a",
        "b4707649-dbb5-4bfe-867c-23ec649e0f6b",
        "11406064-1241-44c1-b396-03e9f7b0f82e",
        "3ba683fb-3c1d-4f14-b453-2d8e95d2fb03",
        "dbbf2b80-3554-4ece-b2b6-2418af1fa90a",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    complete, upper, spleen, adult_hip, infant_hip = [by_id[i] for i in ids]
    assert "ambos riñones" in complete["description"].lower()
    assert "no incluye evaluación sistemática renal" in upper["description"].lower()
    spleen_text = " ".join(section["placeholder"] for section in spleen["sections"]).lower()
    adult_text = " ".join(section["placeholder"] for section in adult_hip["sections"]).lower()
    infant_text = " ".join(section["placeholder"] for section in infant_hip["sections"]).lower()
    assert "no usar índice de área fijo universal" in spleen_text
    assert "nervio ciático en segmento evaluado" in adult_text
    assert "plano coronal estándar" in infant_text
    assert "estrés rutinario en arnés/férula" in infant_text



def test_tanda_222_fetal_tee_tte_and_exercise_echo_templates_have_complete_editable_sections():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "cd424f41-fecb-4f75-84da-4d256d85ba8a",
        "f3c85d00-52ef-4217-8b2b-3677c05e6e67",
        "a3145cbf-86a7-43a4-b4b6-2238c1017e59",
        "7cbc398a-4274-494a-add9-01db9e6a9ade",
        "29d6a746-0be2-425e-8c2b-ef2bc93c2179",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    fetal, tee2d, tee3d, tte, exercise = [by_id[i] for i in ids]
    fetal_text = " ".join(section["placeholder"] for section in fetal["sections"]).lower()
    tee2d_text = " ".join(section["placeholder"] for section in tee2d["sections"]).lower()
    tee3d_text = " ".join(section["placeholder"] for section in tee3d["sections"]).lower()
    tte_text = " ".join(section["placeholder"] for section in tte["sections"]).lower()
    exercise_text = " ".join(section["placeholder"] for section in exercise["sections"]).lower()
    assert "vista de tres vasos-tráquea" in fetal_text
    assert "contraindicaciones esofágicas" in tee2d_text
    assert "múltiples latidos" in tee3d_text or "multibeat" in tee3d_text
    assert "simpson biplano" in tte_text
    assert "no declarar negativo" in exercise_text



def test_tanda_223_dobutamine_fetal_rhythm_pediatric_echo_and_msk_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "c92a3070-ee81-486d-a58d-49cdc9bec784",
        "30cb31e0-b47d-4581-ae3e-57d6c0e6cd4e",
        "99b4d620-11ba-45f8-94b9-4bd64935b63c",
        "6020281f-2216-46ed-bded-c7fe7d13e288",
        "80f19aea-cc0e-4a47-a61d-1aac15272a55",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    dobutamine, fetal_rhythm, pediatric, elbow, neck = [by_id[i] for i in ids]
    dobutamine_text = " ".join(section["placeholder"] for section in dobutamine["sections"]).lower()
    fetal_text = " ".join(section["placeholder"] for section in fetal_rhythm["sections"]).lower()
    pediatric_text = " ".join(section["placeholder"] for section in pediatric["sections"]).lower()
    elbow_text = " ".join(section["placeholder"] for section in elbow["sections"]).lower()
    neck_text = " ".join(section["placeholder"] for section in neck["sections"]).lower()
    assert "dosis bajas" in dobutamine_text and "respuesta bifásica" in dobutamine_text
    assert "relación a:v" in fetal_text and "hidrops" in fetal_text
    assert "no mezclar modelos" in pediatric_text
    assert "nervio cubital" in elbow_text and "flexoextensión" in elbow_text
    assert "no inferir denervación" in neck_text



def test_tanda_224_neurosonography_salivary_shoulder_liver_and_breast_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "ed0d12de-922e-410f-ac8f-3b741cea0bcd",
        "84095270-71de-4483-82dc-c165e1c63f9c",
        "4f65a005-efd0-4006-bdd2-7600ce6f91cd",
        "fa739df3-0f4d-438f-b209-38f1fb0288d3",
        "2fe10fa7-13fe-4518-afbf-6d521b0b84e9",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    neuro, salivary, shoulder, liver, breast = [by_id[i] for i in ids]
    neuro_text = " ".join(section["placeholder"] for section in neuro["sections"]).lower()
    salivary_text = " ".join(section["placeholder"] for section in salivary["sections"]).lower()
    shoulder_text = " ".join(section["placeholder"] for section in shoulder["sections"]).lower()
    liver_text = " ".join(section["placeholder"] for section in liver["sections"]).lower()
    breast_text = " ".join(section["placeholder"] for section in breast["sections"]).lower()
    assert "pvhi" in neuro_text and "ahw" in neuro_text and "tod" in neuro_text
    assert "nivel de obstrucción" in salivary_text
    assert "labrum" in shoulder_text and "subcoracoideo" in shoulder_text
    assert "no traducir automáticamente" in liver_text
    assert "elastografía consignada como complemento" in breast_text



def test_tanda_225_breast_intervention_posttreatment_wrist_and_cervical_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "01c43271-0f58-49cd-bf9e-c5cc17600e79",
        "69cf8295-d09a-4cfd-9ddc-672197ab93c9",
        "5d7ac432-ba7f-43fa-95c7-10f03d0237d7",
        "a8ecebd3-e1d0-41c1-b4d9-d6fb16dd96a9",
        "998ec3da-c8e2-42b2-92ac-7b9a03f03cff",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    biopsy, posttreatment, unilateral, wrist, cervix = [by_id[i] for i in ids]
    biopsy_text = " ".join(section["placeholder"] for section in biopsy["sections"]).lower()
    post_text = " ".join(section["placeholder"] for section in posttreatment["sections"]).lower()
    unilateral_text = " ".join(section["placeholder"] for section in unilateral["sections"]).lower()
    wrist_text = " ".join(section["placeholder"] for section in wrist["sections"]).lower()
    cervix_text = " ".join(section["placeholder"] for section in cervix["sections"]).lower()
    assert "time-out" in biopsy_text and "concordancia radiológico-patológica" in biopsy_text
    assert "necrosis grasa" in post_text and "integridad de implantes" in post_text
    assert "no precargar orientación o ecogenicidad" in unilateral_text
    assert "seis compartimentos extensores" in wrist_text
    assert "menor de ≥3 mediciones válidas" in cervix_text
    assert "≤20 mm antes de 24 semanas" in cervix_text



def test_tanda_226_obstetric_dating_anatomy_growth_twins_and_3d_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "5e70af6b-c85b-40b2-9b62-be876608eb45",
        "a6ab571f-e8c7-4447-8831-4cd7226161cb",
        "de6f2224-be06-4047-b0a8-bd59d8a9d1d1",
        "299f7fb7-e82f-4815-9f4a-b481f881c2cd",
        "e94df098-40a3-4898-8982-45daf1b7d6d8",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    dating, anatomy, third_trimester, twins, three_d = [by_id[i] for i in ids]
    dating_text = " ".join(section["placeholder"] for section in dating["sections"]).lower()
    anatomy_text = " ".join(section["placeholder"] for section in anatomy["sections"]).lower()
    third_text = " ".join(section["placeholder"] for section in third_trimester["sections"]).lower()
    twins_text = " ".join(section["placeholder"] for section in twins["sections"]).lower()
    three_d_text = " ".join(section["placeholder"] for section in three_d["sections"]).lower()
    assert "edad gestacional/edd se asigna por edad embrionaria y transferencia" in dating_text
    assert "no usar diámetro medio del saco como único método" in dating_text
    assert "3 vasos/3vt" in anatomy_text
    assert "no redatar por biometría tardía aislada" in third_text
    assert "no basarse solo en número de masas placentarias" in twins_text
    assert "no sustituye la evaluación 2d" in three_d_text



def test_tanda_227_pancreas_parathyroid_soft_tissue_neck_and_pelvis_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "2900f70a-489d-42ee-b933-aa7fa0b2f45c",
        "16f968de-bd6c-406f-bbdf-763b91136571",
        "27450fa5-f446-486f-bda2-d98c8141d96b",
        "d73d55b1-bad1-4723-8999-5876b372e71f",
        "e723ff39-e244-4b19-923b-99636dc22ed3",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    pancreas, parathyroid, superficial, neck, pelvis = [by_id[i] for i in ids]
    pancreas_text = " ".join(section["placeholder"] for section in pancreas["sections"]).lower()
    parathyroid_text = " ".join(section["placeholder"] for section in parathyroid["sections"]).lower()
    superficial_text = " ".join(section["placeholder"] for section in superficial["sections"]).lower()
    neck_text = " ".join(section["placeholder"] for section in neck["sections"]).lower()
    pelvis_text = " ".join(section["placeholder"] for section in pelvis["sections"]).lower()
    assert "proceso unciforme" in pancreas_text and "no declarar páncreas normal" in pancreas_text
    assert "no confirmar adenoma" in parathyroid_text and "diagnóstico de hiperparatiroidismo es bioquímico" in parathyroid_text
    assert "no asumir lipoma ni benignidad" in superficial_text
    assert "niveles i-vi" in neck_text and "no debe retrasar el estudio seccional" in neck_text
    assert "no asumir vejiga anecoica normal ni ovarios normales" in pelvis_text



def test_tanda_228_penile_renal_knee_adrenal_and_thyroid_ultrasound_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "e2d330c4-2919-43f0-a576-03de3da4e291",
        "195d715b-1c96-4b6c-b00a-c877dd8ee2eb",
        "00793d08-412b-4528-be20-1e672a85e2b8",
        "353d9b48-7efc-4ec7-adcc-8b256e2e11c3",
        "5f0ff94a-dd84-45f9-b714-7ddd6343d569",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    penile, renal, knee, adrenal, thyroid = [by_id[i] for i in ids]
    penile_text = " ".join(section["placeholder"] for section in penile["sections"]).lower()
    renal_text = " ".join(section["placeholder"] for section in renal["sections"]).lower()
    knee_text = " ".join(section["placeholder"] for section in knee["sections"]).lower()
    adrenal_text = " ".join(section["placeholder"] for section in adrenal["sections"]).lower()
    thyroid_text = " ".join(section["placeholder"] for section in thyroid["sections"]).lower()
    assert "ansiedad" in penile_text and "no inferir fuga venosa" in penile_text
    assert "no asignar bosniak" in renal_text
    assert "nervio fibular común" in knee_text and "semimembranoso y gastrocnemio medial" in knee_text
    assert "no usar us negativa para excluir masa" in adrenal_text
    assert "cinco dominios b-mode" in thyroid_text and "tr1–tr5" in thyroid_text



def test_tanda_229_cervical_mapping_ankle_prostate_and_thyroid_elastography_consolidation():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee",
        "6f47d85b-f825-4fe5-b6be-f4a497e4c19a",
        "91d23331-5076-4b8a-b273-6ae745dcf265",
        "2dc050af-b66f-48b8-a3c8-75ffc51b4aad",
        "5f0ff94a-dd84-45f9-b714-7ddd6343d569",
    ]
    assert "9b54072b-0c93-41be-8a81-d78efa33a3b2" not in by_id
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    nodes, ankle, trus, biopsy, thyroid = [by_id[i] for i in ids]
    nodes_text = " ".join(section["placeholder"] for section in nodes["sections"]).lower()
    ankle_text = " ".join(section["placeholder"] for section in ankle["sections"]).lower()
    trus_text = " ".join(section["placeholder"] for section in trus["sections"]).lower()
    biopsy_text = " ".join(section["placeholder"] for section in biopsy["sections"]).lower()
    thyroid_text = " ".join(section["placeholder"] for section in thyroid["sections"]).lower()
    assert "niveles ii–vi" in nodes_text
    assert "anterior, medial, lateral y posterior" in ankle_text
    assert "ápex a base" in trus_text and "no asignar pi-rads" in trus_text
    assert "vía de aguja" in biopsy_text and "transperineal" in biopsy_text and "transrectal" in biopsy_text
    assert "elastografía" in thyroid_text and "no aplicar cortes universales" in thyroid_text



def test_tanda_230_tcd_ivc_dvt_portal_and_aortic_doppler_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "ec84a895-f0d1-4ceb-bb37-3718b4faa763",
        "46b4e3b1-18b4-47d9-b812-f9489d667b24",
        "6e78f5f7-81b9-4db9-9ab4-2dfe5ccf7540",
        "31c80c09-b910-4217-8cf0-022388912062",
        "27197223-6aeb-49b9-8484-5723e14129a7",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    tcd, ivc, dvt, portal, aorta = [by_id[i] for i in ids]
    tcd_text = " ".join(section["placeholder"] for section in tcd["sections"]).lower()
    ivc_text = " ".join(section["placeholder"] for section in ivc["sections"]).lower()
    dvt_text = " ".join(section["placeholder"] for section in dvt["sections"]).lower()
    portal_text = " ".join(section["placeholder"] for section in portal["sections"]).lower()
    aorta_text = " ".join(section["placeholder"] for section in aorta["sections"]).lower()
    assert "estado de alerta/quietud" in tcd_text and "no etiquetar vasoespasmo" in tcd_text
    assert "no inferir presión auricular derecha" in ivc_text
    assert "compresión transversal seriada cada ≤2 cm" in dvt_text
    assert "no estimar gradiente portosistémico invasivo" in portal_text
    assert "externo-externo" in aorta_text and "≥3,0 cm" in aorta_text



def test_tanda_231_vasospasm_carotid_peripheral_arterial_and_scrotal_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "d890fa99-e3ab-431c-ae38-e4cd8566b349",
        "9d0ac14e-7ceb-450c-8d09-120976e097f0",
        "f8bbe9ba-d552-450f-9a75-6af4fc2bdc99",
        "3019a003-6583-41cf-bf65-4e3e8bf189de",
        "82d7daa2-f751-4fce-a535-7d7c9e6ca697",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    vasospasm, carotid, lower, upper, scrotal = [by_id[i] for i in ids]
    vasospasm_text = " ".join(section["placeholder"] for section in vasospasm["sections"]).lower()
    carotid_text = " ".join(section["placeholder"] for section in carotid["sections"]).lower()
    lower_text = " ".join(section["placeholder"] for section in lower["sections"]).lower()
    upper_text = " ".join(section["placeholder"] for section in upper["sections"]).lower()
    scrotal_text = " ".join(section["placeholder"] for section in scrotal["sections"]).lower()
    assert "índice de lindegaard" in vasospasm_text
    assert "iac 2021" in carotid_text and "near-occlusion" in carotid_text
    assert "no compresible >1,40" in lower_text
    assert "hiperemia reactiva" in upper_text
    assert "reflujo >2 s" in scrotal_text and "lambert" in scrotal_text



def test_tanda_232_venous_reflux_upper_limb_biliary_and_transvaginal_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "2f998190-8e21-402e-a71d-d4120b7d3403",
        "00375965-157a-4ffb-a546-b9316f947640",
        "8f6409d9-4998-4ffc-b395-36458bb727af",
        "f1a0c001-0001-4000-8000-000000000001",
        "f1a0c001-0001-4000-8000-000000000002",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    reflux, upper_venous, biliary, gyne, early = [by_id[i] for i in ids]
    reflux_text = " ".join(section["placeholder"] for section in reflux["sections"]).lower()
    upper_text = " ".join(section["placeholder"] for section in upper_venous["sections"]).lower()
    biliary_text = " ".join(section["placeholder"] for section in biliary["sections"]).lower()
    gyne_text = " ".join(section["placeholder"] for section in gyne["sections"]).lower()
    early_text = " ".join(section["placeholder"] for section in early["sections"]).lower()
    assert ">500 ms" in reflux_text and ">1 s" in reflux_text
    assert "braquiocefálica" in upper_text and "no excluir obstrucción central" in upper_text
    assert "ayuno ideal ≥4 h" in biliary_text and "no aplicar 6 mm" in biliary_text
    assert "o-rads us" in gyne_text and "figo" in gyne_text
    assert "crl ≥7 mm" in early_text and "≥11 días" in early_text and "β-hcg discriminatoria" in early_text



def test_tanda_233_renal_mesenteric_neonatal_spine_appendix_and_intussusception_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "f1a0c001-0001-4000-8000-000000000003",
        "f1a0c001-0001-4000-8000-000000000004",
        "f1a0c006-0001-4000-8000-000000000002",
        "f1a0c006-0001-4000-8000-000000000003",
        "f1a0c006-0001-4000-8000-000000000004",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    renal, mesenteric, spine, appendix, intussusception = [by_id[i] for i in ids]
    renal_text = " ".join(section["placeholder"] for section in renal["sections"]).lower()
    mesenteric_text = " ".join(section["placeholder"] for section in mesenteric["sections"]).lower()
    spine_text = " ".join(section["placeholder"] for section in spine["sections"]).lower()
    appendix_text = " ".join(section["placeholder"] for section in appendix["sections"]).lower()
    intussusception_text = " ".join(section["placeholder"] for section in intussusception["sections"]).lower()
    assert "rar ≥3,5" in renal_text and "tardus-parvus" in renal_text
    assert "psv >200 cm/s" in mesenteric_text and "psv >275 cm/s" in mesenteric_text
    assert "filum terminale" in spine_text and ">2,5 cm del ano" in spine_text
    assert "diámetro >6 mm" in appendix_text and "pared >3 mm" in appendix_text
    assert "ileocólica" in intussusception_text and "ileoileal" in intussusception_text



def test_tanda_234_pediatric_emergency_and_transplant_ultrasound_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "a7b8c901-3d2e-4f60-8a10-000000000001",
        "a7b8c901-3d2e-4f60-8a10-000000000002",
        "b8c9d012-4e3f-4a61-9b20-000000000001",
        "b8c9d013-4e3f-4a61-9b20-000000000001",
        "c6d4e2a1-9f73-4b85-a2c1-6e8f0d3b7a91",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    pylorus, pediatric_urinary, scrotal, adnexal, transplant = [by_id[i] for i in ids]
    pylorus_text = " ".join(section["placeholder"] for section in pylorus["sections"]).lower()
    urinary_text = " ".join(section["placeholder"] for section in pediatric_urinary["sections"]).lower()
    scrotal_text = " ".join(section["placeholder"] for section in scrotal["sections"]).lower()
    adnexal_text = " ".join(section["placeholder"] for section in adnexal["sections"]).lower()
    transplant_text = " ".join(section["placeholder"] for section in transplant["sections"]).lower()
    assert "piloroespasmo" in pylorus_text and "umbral aislado" in pylorus_text
    assert "utd [p1/p2/p3" in urinary_text and "nivel hiliar" in urinary_text
    assert "flujo arterial conservado no descarta torsión" in scrotal_text
    assert "irrigación dual" in adnexal_text and "signo del remolino" in adnexal_text
    assert "arterias múltiples" in transplant_text and "no diagnosticar rechazo por ri" in transplant_text



def test_tanda_234_pylorus_pediatric_urinary_torsion_and_transplant_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "a7b8c901-3d2e-4f60-8a10-000000000001",
        "a7b8c901-3d2e-4f60-8a10-000000000002",
        "b8c9d012-4e3f-4a61-9b20-000000000001",
        "b8c9d013-4e3f-4a61-9b20-000000000001",
        "c6d4e2a1-9f73-4b85-a2c1-6e8f0d3b7a91",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    pylorus, urinary, scrotum, adnexa, transplant = [by_id[i] for i in ids]
    pylorus_text = " ".join(section["placeholder"] for section in pylorus["sections"]).lower()
    urinary_text = " ".join(section["placeholder"] for section in urinary["sections"]).lower()
    scrotum_text = " ".join(section["placeholder"] for section in scrotum["sections"]).lower()
    adnexa_text = " ".join(section["placeholder"] for section in adnexa["sections"]).lower()
    transplant_text = " ".join(section["placeholder"] for section in transplant["sections"]).lower()
    assert "piloroespasmo" in pylorus_text and "no basar diagnóstico en una sola medición" in pylorus_text
    assert "utd p1" in urinary_text and "utd p2" in urinary_text and "utd p3" in urinary_text
    assert "signo del remolino" in scrotum_text and "no descarta torsión" in scrotum_text
    assert "no predice viabilidad ovárica" in adnexa_text and "flujo arterial conservado" in adnexa_text
    assert "ri elevado (>0,80) es inespecífico" in transplant_text and "no diagnosticar rechazo" in transplant_text



def test_tanda_235_tips_evar_dialysis_access_and_vein_bypass_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "c6d4e2a2-9f73-4b85-a2c1-6e8f0d3b7a91",
        "e7b6a914-3c82-4d5f-9a61-2f8c7b0d5e43",
        "a64f17c2-8b39-4d51-a2e7-8c6f5b4d3e21",
        "b75a28d3-9c40-4e62-b3f8-9d7e6c5b4a32",
        "c86b39e4-ad51-4f73-c4a9-0e8f7d6c5b43",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    tips, evar, avf, avg, bypass = [by_id[i] for i in ids]
    tips_text = " ".join(section["placeholder"] for section in tips["sections"]).lower()
    evar_text = " ".join(section["placeholder"] for section in evar["sections"]).lower()
    avf_text = " ".join(section["placeholder"] for section in avf["sections"]).lower()
    avg_text = " ".join(section["placeholder"] for section in avg["sections"]).lower()
    bypass_text = " ".join(section["placeholder"] for section in bypass["sections"]).lower()
    assert "gradiente portosistémico invasivo" in tips_text
    assert "perpendicular al eje aórtico" in evar_text and "dentro de 30 días" in evar_text
    assert "no recomienda imagen rutinaria adicional" in avf_text
    assert "no sugiere vigilancia rutinaria adicional" in avg_text
    assert "1–3 meses" in bypass_text and "bypass protésico" in bypass_text



def test_tanda_236_prosthetic_bypass_mapping_dass_and_arterial_tos_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "d97c40f5-be62-4085-d8b1-1f9a0e8d7c65",
        "e18d51a6-3b74-4c90-9d62-7f1a5b3c8e20",
        "2d8b7a61-4c93-4e20-9f15-6a7b8c9d0e31",
        "c4e2b791-6f35-4a82-9d10-3b5c7e8f1a62",
        "4f1d7a92-3c68-4b05-9e21-6a8f2d0c7b43",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    prosthetic, leg_mapping, access_mapping, dass, tos = [by_id[i] for i in ids]
    prosthetic_text = " ".join(section["placeholder"] for section in prosthetic["sections"]).lower()
    leg_text = " ".join(section["placeholder"] for section in leg_mapping["sections"]).lower()
    access_text = " ".join(section["placeholder"] for section in access_mapping["sections"]).lower()
    dass_text = " ".join(section["placeholder"] for section in dass["sections"]).lower()
    tos_text = " ".join(section["placeholder"] for section in tos["sections"]).lower()
    assert "incierta la efectividad" in prosthetic_text and "bypass venoso autólogo" in prosthetic_text
    assert "3 mm" in leg_text and "safena mayor" in leg_text
    assert "diámetro mínimo universal" in access_text and "torniquete" in access_text
    assert "índice dedo-brazo" in dass_text and "flujo retrógrado distal aislado" in dass_text
    assert "compresión posicional aislada" in tos_text and "posición provocadora" in tos_text



def test_tanda_235_bypass_vein_mapping_access_dass_and_tos_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "d97c40f5-be62-4085-d8b1-1f9a0e8d7c65",
        "e18d51a6-3b74-4c90-9d62-7f1a5b3c8e20",
        "2d8b7a61-4c93-4e20-9f15-6a7b8c9d0e31",
        "c4e2b791-6f35-4a82-9d10-3b5c7e8f1a62",
        "4f1d7a92-3c68-4b05-9e21-6a8f2d0c7b43",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    bypass, vein, access, dass, tos = [by_id[i] for i in ids]
    bypass_text = " ".join(section["placeholder"] for section in bypass["sections"]).lower()
    vein_text = " ".join(section["placeholder"] for section in vein["sections"]).lower()
    access_text = " ".join(section["placeholder"] for section in access["sections"]).lower()
    dass_text = " ".join(section["placeholder"] for section in dass["sections"]).lower()
    tos_text = " ".join(section["placeholder"] for section in tos["sections"]).lower()
    assert "no aplicar umbrales de injerto venoso" in bypass_text
    assert "no aplicar diámetro mínimo universal" in vein_text
    assert "no aplicar diámetro mínimo universal" in access_text
    assert "presión digital" in dass_text and "no diagnosticar por presión aislada" in dass_text
    assert "no diagnosticar tos arterial por compresión asintomática aislada" in tos_text



def test_tanda_236_venous_tos_brachial_plexus_and_peripheral_nerve_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "5a2e8c13-7d49-4f60-a3b2-9c1e6d8f4a75",
        "6a8f2d0c-7b43-4f1d-9a21-3c5e7b8d0f42",
        "7b9e3c14-8d52-4a60-b1f7-2e9c6d0a5f83",
        "8c2f4d15-9e63-4b71-a2f8-3d0e7c1b6a94",
        "9d3f7a21-6b84-4c50-8e12-5a7b9c2d4f61",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    venous_tos, plexus, median, ulnar, sciatic = [by_id[i] for i in ids]
    vtos_text = " ".join(section["placeholder"] for section in venous_tos["sections"]).lower()
    plexus_text = " ".join(section["placeholder"] for section in plexus["sections"]).lower()
    median_text = " ".join(section["placeholder"] for section in median["sections"]).lower()
    ulnar_text = " ".join(section["placeholder"] for section in ulnar["sections"]).lower()
    sciatic_text = " ".join(section["placeholder"] for section in sciatic["sections"]).lower()
    assert "no realizar provocación si trombosis aguda" in vtos_text
    assert "raíces intraforaminales" in plexus_text
    assert "12 cm proximal" in median_text and "no aplicar punto de corte" in median_text
    assert "inestabilidad dinámica aislada puede existir en asintomáticos" in ulnar_text
    assert "no evalúa adecuadamente el trayecto intrapélvico" in sciatic_text



def test_tanda_238_fibular_tarsal_morton_radial_and_lateral_femoral_nerve_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "a4e8c219-7d53-4b60-9f12-6c3a8e5d1b74",
        "b5f9d320-8e64-4c71-a023-7d4b9f6e2c85",
        "c6a0e431-9f75-4d82-b134-8e5c0a7f3d96",
        "1d4e7a90-2b61-4f83-9c15-7a2e6d0b4f91",
        "2e5f8b01-3c72-4a94-ad26-8b3f7e1c5a02",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    fibular, tibial, morton, radial, lateral_femoral = [by_id[i] for i in ids]
    fibular_text = " ".join(section["placeholder"] for section in fibular["sections"]).lower()
    tibial_text = " ".join(section["placeholder"] for section in tibial["sections"]).lower()
    morton_text = " ".join(section["placeholder"] for section in morton["sections"]).lower()
    radial_text = " ".join(section["placeholder"] for section in radial["sections"]).lower()
    lfc_text = " ".join(section["placeholder"] for section in lateral_femoral["sections"]).lower()
    assert "corte transversal verdadero" in fibular_text and "ganglión" in fibular_text
    assert "prueba rutinaria inicial" in tibial_text and "umbral universal" in tibial_text
    assert "desplazamiento plantar" in morton_text and "bursa intermetatarsiana dorsal" in morton_text
    assert "arcada de frohse" in radial_text and "corte corto verdadero" in radial_text
    assert "ligamento inguinal" in lfc_text and "puramente sensitivo" in lfc_text



def test_tanda_237_sural_saphenous_sis_hycosy_and_mes_tcd_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "3f6a9c12-4d83-4ba5-be37-9c4a8f2d6b13",
        "4a7b0d23-5e94-4cb6-8f48-0d5b9e3a7c24",
        "ad7b4fc5-8e96-42a3-bd54-6f0a1c2e3b45",
        "be8c5d06-9fa7-43b4-ce65-7a1b2d3e4f56",
        "c6d7e8f9-0123-4a56-bc78-d9e0f1a2b3c4",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    sural, saphenous, sis, hycosy, mes = [by_id[i] for i in ids]
    sural_text = " ".join(section["placeholder"] for section in sural["sections"]).lower()
    saphenous_text = " ".join(section["placeholder"] for section in saphenous["sections"]).lower()
    sis_text = " ".join(section["placeholder"] for section in sis["sections"]).lower()
    hycosy_text = " ".join(section["placeholder"] for section in hycosy["sections"]).lower()
    mes_text = " ".join(section["placeholder"] for section in mes["sections"]).lower()
    assert "safena menor" in sural_text and "no visualización no excluye lesión" in sural_text
    assert "nervio para vasto medial" in saphenous_text
    assert "no inferir permeabilidad tubárica" in sis_text and "excluir embarazo" in sis_text
    assert "al menos una trompa permeable" in hycosy_text and "espasmo tubárico" in hycosy_text
    assert "al menos 30 min" in mes_text and "≥3 db" in mes_text and "confirmación visual y auditiva" in mes_text



def test_tanda_237_sural_saphenous_sis_hycosy_and_microembolic_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "3f6a9c12-4d83-4ba5-be37-9c4a8f2d6b13",
        "4a7b0d23-5e94-4cb6-8f48-0d5b9e3a7c24",
        "ad7b4fc5-8e96-42a3-bd54-6f0a1c2e3b45",
        "be8c5d06-9fa7-43b4-ce65-7a1b2d3e4f56",
        "c6d7e8f9-0123-4a56-bc78-d9e0f1a2b3c4",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    sural, saphenous, sis, hycosy, mes = [by_id[i] for i in ids]
    sural_text = " ".join(section["placeholder"] for section in sural["sections"]).lower()
    saphenous_text = " ".join(section["placeholder"] for section in saphenous["sections"]).lower()
    sis_text = " ".join(section["placeholder"] for section in sis["sections"]).lower()
    hycosy_text = " ".join(section["placeholder"] for section in hycosy["sections"]).lower()
    mes_text = " ".join(section["placeholder"] for section in mes["sections"]).lower()
    assert "superficial al gastrocnemio" in sural_text and "vena safena menor" in sural_text
    assert "rama infrapatelar de origen variable" in saphenous_text
    assert "no evalúa permeabilidad tubárica" in sis_text and "día 10" in sis_text
    assert "ausencia de spill aislada no confirma obstrucción" in hycosy_text
    assert "al menos 30 min" in mes_text and "<300 ms" in mes_text and "chirp/moan" in mes_text



def test_tanda_239_tcd_shunt_implants_soft_tissue_collection_hematoma_and_foreign_body_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "d7e8f901-2345-4b67-8c90-e1f2a3b4c5d6",
        "e8f90123-4567-4c89-9d01-f2a3b4c5d6e7",
        "a1d4f6c8-2b30-4e91-8a72-5c6d7e8f9012",
        "b2e5a7d9-3c41-4f02-9b83-6d7e8f901234",
        "c3f6b8e0-4d52-4013-ac94-7e8f90123456",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    shunt, implant, abscess, hematoma, foreign_body = [by_id[i] for i in ids]
    shunt_text = " ".join(section["placeholder"] for section in shunt["sections"]).lower()
    implant_text = " ".join(section["placeholder"] for section in implant["sections"]).lower()
    abscess_text = " ".join(section["placeholder"] for section in abscess["sections"]).lower()
    hematoma_text = " ".join(section["placeholder"] for section in hematoma["sections"]).lower()
    foreign_text = " ".join(section["placeholder"] for section in foreign_body["sections"]).lower()
    assert "no diagnosticar pfo anatómico" in shunt_text and "valsalva" in shunt_text
    assert "5–6 años" in implant_text and "bia-alcl" in implant_text
    assert "flegmón" in abscess_text and "pseudoaneurisma" in abscess_text
    assert "ecogenicidad aislada" in hematoma_text and "pseudoaneurisma" in hematoma_text
    assert "reverberación" in foreign_text and "estructuras nobles" in foreign_text



def test_tanda_240_hernia_split_and_final_us_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "d4a7c9f1-5e63-4124-bda5-8f9012345678",
        "f1a0c002-0005-4000-8000-000000000001",
        "e5b8d0a2-6f74-4235-ceb6-90123456789a",
        "d8f0a2b4-5678-4e90-b123-a4b5c6d7e8f9",
        "e9f1a3c5-6789-4f01-c234-b5c6d7e8f901",
        "f1a0c006-0001-4000-8000-000000000007",
        "311abde2-3249-4533-b1a7-b035b3282f9d",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    abdominal, groin, ganglion, hand, foot, sickle_tcd, nt = [by_id[i] for i in ids]
    assert "no incluye hernias inguinales/femorales" in abdominal["description"].lower()
    assert "vasos epigástricos inferiores" in groin["description"].lower()
    assert abdominal["id"] != groin["id"]
    ganglion_text = " ".join(section["placeholder"] for section in ganglion["sections"]).lower()
    hand_text = " ".join(section["placeholder"] for section in hand["sections"]).lower()
    foot_text = " ".join(section["placeholder"] for section in foot["sections"]).lower()
    tcd_text = " ".join(section["placeholder"] for section in sickle_tcd["sections"]).lower()
    nt_text = " ".join(section["placeholder"] for section in nt["sections"]).lower()
    assert "no inferir comunicación no demostrada" in ganglion_text
    assert "poleas a1–a5" in hand_text
    assert "no incluir evaluación completa del tobillo" in foot_text
    assert "tammv" in tcd_text and "tamx" in tcd_text and "no usar psv" in tcd_text
    assert "crl 45–84 mm" in nt_text and "tres mediciones" in nt_text



def test_tanda_241_hernia_ganglion_hand_foot_and_sickle_tcd_templates_are_complete():
    by_id = {item["id"]: item for _, item in _catalog_records()}
    ids = [
        "d4a7c9f1-5e63-4124-bda5-8f9012345678",
        "e5b8d0a2-6f74-4235-ceb6-90123456789a",
        "d8f0a2b4-5678-4e90-b123-a4b5c6d7e8f9",
        "e9f1a3c5-6789-4f01-c234-b5c6d7e8f901",
        "f1a0c006-0001-4000-8000-000000000007",
    ]
    for template_id in ids:
        item = by_id[template_id]
        assert item["is_active"] is True
        assert item.get("defaults", {}) == {}
        assert [section["id"] for section in item["sections"]] == EXPECTED_SECTION_IDS
        assert all((section["placeholder"] or "").strip() for section in item["sections"])
        assert all(not (section["default_text"] or "").strip() for section in item["sections"])

    hernia, ganglion, hand, foot, sickle = [by_id[i] for i in ids]
    hernia_text = " ".join(section["placeholder"] for section in hernia["sections"]).lower()
    ganglion_text = " ".join(section["placeholder"] for section in ganglion["sections"]).lower()
    hand_text = " ".join(section["placeholder"] for section in hand["sections"]).lower()
    foot_text = " ".join(section["placeholder"] for section in foot["sections"]).lower()
    sickle_text = " ".join(section["placeholder"] for section in sickle["sections"]).lower()
    assert "vasos epigástricos inferiores" in hernia_text and "de pie" in hernia_text
    assert "comunicación no demostrada" in ganglion_text
    assert "poleas a1–a5" in hand_text and "bandas sagitales" in hand_text
    assert "maniobra de mulder" in foot_text and "bursitis" in foot_text
    assert "170–199" in sickle_text and "tamx ≥185" in sickle_text and "no usar psv" in sickle_text
