"""Conservative, source-backed educational context for common laboratory tests."""

import re

from app.schemas.explanation import (
    MedicalAssociation,
    MedicalEvidenceSource,
    MedicalThreshold,
    ParameterMedicalEducation,
)

_MEDLINE_HB = MedicalEvidenceSource(
    title="MedlinePlus: Hemoglobin Test",
    url="https://medlineplus.gov/lab-tests/hemoglobin-test/",
    publication_or_update="Last updated: 2024-10-27",
    section="What is it used for?; Why do I need a hemoglobin test?",
    population_context="General patient education; reference ranges vary by laboratory, age, race, and sex; no universal threshold",
    evidence_strength="general_information",
)
_MEDLINE_PLATELET = MedicalEvidenceSource(
    title="MedlinePlus: Platelet Tests",
    url="https://medlineplus.gov/lab-tests/platelet-tests/",
    publication_or_update="Last updated: 2024-08-15",
    section="What are platelet tests?; What are they used for?",
    population_context="General patient education; this page does not provide count thresholds",
    evidence_strength="general_information",
)
_NIDDK_A1C = MedicalEvidenceSource(
    title="NIDDK: The A1C Test & Diabetes",
    url="https://www.niddk.nih.gov/health-information/diagnostic-tests/a1c-test",
    publication_or_update="Last reviewed: 2018-04-20",
    section="A1C results and what the numbers mean",
    population_context="Diagnosis of type 2 diabetes/prediabetes; NGSP-certified laboratory method; confirmation guidance applies",
    evidence_strength="guideline",
)
_MEDLINE_RBC = MedicalEvidenceSource(
    title="MedlinePlus: Red Blood Cell (RBC) Count",
    url="https://medlineplus.gov/lab-tests/red-blood-cell-rbc-count/",
    publication_or_update="Last updated: 2024-10-07",
    section="What is it?; Why do I need a red blood cell count?",
    population_context="General patient education; no universal numeric threshold supplied",
    evidence_strength="general_information",
)
_MEDLINE_WBC = MedicalEvidenceSource(
    title="MedlinePlus: White Blood Count (WBC)",
    url="https://medlineplus.gov/lab-tests/white-blood-count-wbc/",
    publication_or_update="Last updated: 2024-08-06",
    section="What is it?; What is it used for?",
    population_context="General patient education; a WBC result alone cannot confirm a diagnosis",
    evidence_strength="general_information",
)
_MEDLINE_HCT = MedicalEvidenceSource(
    title="MedlinePlus: Hematocrit Test",
    url="https://medlineplus.gov/lab-tests/hematocrit-test/",
    publication_or_update="Last updated: 2024-11-25",
    section="What is it?; What is it used for?",
    population_context="General patient education; no universal numeric threshold supplied",
    evidence_strength="general_information",
)
_MEDLINE_MCV = MedicalEvidenceSource(
    title="MedlinePlus: MCV (Mean Corpuscular Volume)",
    url="https://medlineplus.gov/lab-tests/mcv-mean-corpuscular-volume/",
    publication_or_update="Last updated: 2024-12-02",
    section="What is an MCV blood test?; What is it used for?",
    population_context="General patient education; interpreted with other CBC results",
    evidence_strength="general_information",
)
_MEDLINE_CREATININE = MedicalEvidenceSource(
    title="MedlinePlus: Creatinine Test",
    url="https://medlineplus.gov/lab-tests/creatinine-test/",
    publication_or_update="Last updated: 2023-12-05",
    section="What is a creatinine test?; What is it used for?",
    population_context="General patient education; creatinine is affected by muscle amount, food, age, and activity",
    evidence_strength="general_information",
)
_MEDLINE_EGFR = MedicalEvidenceSource(
    title="MedlinePlus: Estimated GFR and GFR Tests",
    url="https://medlineplus.gov/lab-tests/estimated-glomerular-filtration-rate-egfr-and-gfr-tests/",
    publication_or_update="Last updated: 2026-09-30",
    section="What are eGFR and GFR tests?; What is it used for?",
    population_context="General patient education; eGFR is an estimate based on a calculation",
    evidence_strength="general_information",
)
_MEDLINE_LIVER = MedicalEvidenceSource(
    title="MedlinePlus: Liver Function Tests",
    url="https://medlineplus.gov/lab-tests/liver-function-tests/",
    publication_or_update="Last updated: 2023-12-05",
    section="What are liver function tests?; What do the results mean?",
    population_context="General patient education; abnormal patterns alone usually cannot diagnose a specific disease",
    evidence_strength="general_information",
)
_MEDLINE_CMP = MedicalEvidenceSource(
    title="MedlinePlus: Comprehensive Metabolic Panel",
    url="https://medlineplus.gov/lab-tests/comprehensive-metabolic-panel-cmp/",
    publication_or_update="Last updated: 2023-12-04",
    section="What is a CMP?; What is it used for?",
    population_context="General patient education; individual results require their own laboratory intervals",
    evidence_strength="general_information",
)
_MEDLINE_LIPIDS = MedicalEvidenceSource(
    title="MedlinePlus: Cholesterol Levels",
    url="https://medlineplus.gov/lab-tests/cholesterol-levels/",
    publication_or_update="Last updated: 2024-10-15",
    section="What is a cholesterol test?; What is it used for?",
    population_context="General patient education; cardiovascular risk depends on individual factors",
    evidence_strength="general_information",
)
_MEDLINE_TSH = MedicalEvidenceSource(
    title="MedlinePlus: TSH (Thyroid-stimulating hormone) Test",
    url="https://medlineplus.gov/lab-tests/tsh-thyroid-stimulating-hormone-test/",
    publication_or_update="Last updated: 2024-10-30",
    section="What is a TSH Test?; What is it used for?",
    population_context="General patient education; TSH alone does not identify the cause of a thyroid problem",
    evidence_strength="general_information",
)
_MEDLINE_GLUCOSE = MedicalEvidenceSource(
    title="MedlinePlus: Blood Glucose Test",
    url="https://medlineplus.gov/lab-tests/blood-glucose-test/",
    publication_or_update="Last updated: 2024-12-30",
    section="What is a blood glucose test?",
    population_context="General patient education; interpretation depends on test type and context",
    evidence_strength="general_information",
)
_MEDLINE_IRON = MedicalEvidenceSource(
    title="MedlinePlus: Iron Tests",
    url="https://medlineplus.gov/lab-tests/iron-tests/",
    publication_or_update="Last updated: 2024-04-10",
    section="What are iron tests?; What do the results mean?",
    population_context="General patient education; interpretation considers symptoms, age, medical history, and other tests",
    evidence_strength="general_information",
)
_MEDLINE_FERRITIN = MedicalEvidenceSource(
    title="MedlinePlus: Ferritin Blood Test",
    url="https://medlineplus.gov/lab-tests/ferritin-blood-test/",
    publication_or_update="Last updated: 2025-03-18",
    section="What is it used for?; What do the results mean?",
    population_context="General patient education; ferritin can be affected by iron stores and other health conditions",
    evidence_strength="general_information",
)
_MEDLINE_DIFFERENTIAL = MedicalEvidenceSource(
    title="MedlinePlus: Blood Differential",
    url="https://medlineplus.gov/lab-tests/blood-differential/",
    publication_or_update="Last updated: 2024-10-09",
    section="What is a blood differential test?; What do the results mean?",
    population_context="General patient education; differential results are interpreted with symptoms and other blood tests",
    evidence_strength="general_information",
)
_MEDLINE_URINALYSIS = MedicalEvidenceSource(
    title="MedlinePlus: Urinalysis",
    url="https://medlineplus.gov/urinalysis.html",
    publication_or_update="Last updated: 2024-10-09",
    section="Summary",
    population_context="General patient education; urinalysis contains multiple distinct observations and tests",
    evidence_strength="general_information",
)
_MEDLINE_URINE_BLOOD = MedicalEvidenceSource(
    title="MedlinePlus: Blood in Urine",
    url="https://medlineplus.gov/lab-tests/blood-in-urine/",
    publication_or_update="Last updated: 2024-10-31",
    section="What do the results mean?",
    population_context="General patient education; blood in urine may be visible or detected microscopically",
    evidence_strength="general_information",
)
_MEDLINE_URINE_PROTEIN = MedicalEvidenceSource(
    title="MedlinePlus: Protein in Urine",
    url="https://medlineplus.gov/lab-tests/protein-in-urine/",
    publication_or_update="Last updated: 2024-12-02",
    section="What do the results mean?",
    population_context="General patient education; a temporary high result differs from persistently high protein",
    evidence_strength="general_information",
)
_MEDLINE_URINE_NITRITES = MedicalEvidenceSource(
    title="MedlinePlus: Nitrites in Urine",
    url="https://medlineplus.gov/lab-tests/nitrites-in-urine/",
    publication_or_update="Last updated: 2024-11-05",
    section="What do the results mean?",
    population_context="General patient education; negative nitrites do not exclude every urinary infection",
    evidence_strength="general_information",
)
_MEDLINE_URINE_BILIRUBIN = MedicalEvidenceSource(
    title="MedlinePlus: Bilirubin in Urine",
    url="https://medlineplus.gov/lab-tests/bilirubin-in-urine/",
    publication_or_update="Last updated: 2024-12-02",
    section="What do the results mean?",
    population_context="General patient education; urine bilirubin is one measure of liver health",
    evidence_strength="general_information",
)
_MEDLINE_URINE_PH = MedicalEvidenceSource(
    title="MedlinePlus: Urine pH Test",
    url="https://medlineplus.gov/ency/article/003583.htm",
    publication_or_update="Last reviewed: 2025-07-13",
    section="Why the test is performed; Normal results; What abnormal results mean",
    population_context="General patient education; MedlinePlus notes that laboratory reference values may vary",
    evidence_strength="general_information",
)
_MEDLINE_LEUKOCYTE_ESTERASE = MedicalEvidenceSource(
    title="MedlinePlus: Leukocyte Esterase Urine Test",
    url="https://medlineplus.gov/ency/article/003584.htm",
    publication_or_update="Last reviewed: 2025-07-13",
    section="Why the test is performed; What abnormal results mean",
    population_context="General patient education; dipstick screening for white blood cells, not a microscopic cell-count threshold",
    evidence_strength="general_information",
)
_STERILE_PYURIA_REVIEW = MedicalEvidenceSource(
    title="British Journal of General Practice: Sterile pyuria: a practical management guide",
    url="https://pmc.ncbi.nlm.nih.gov/articles/PMC4758505/",
    publication_or_update="Published: 2016-02-26",
    section="Introduction; Infectious causes; Non-infectious causes",
    population_context="Clinical review of sterile pyuria; definitions are not agreed, and its typical microscopy threshold applies only without a positive urine culture",
    evidence_strength="limited",
)


def _unavailable(parameter: str) -> ParameterMedicalEducation:
    return ParameterMedicalEducation(
        purpose=f"This test reports the laboratory measurement '{parameter}'.",
        why_tested="The report does not include verified medical context for this parameter.",
        lower_levels="No parameter-specific lower-level association is provided because it could not be verified.",
        higher_levels="No parameter-specific higher-level association is provided because it could not be verified.",
        cannot_establish="A laboratory result alone cannot establish a diagnosis or its cause.",
        verification_status="unavailable",
    )


_URINE_ANALYTE_RE = re.compile(
    r"\b(?:urine|urinalysis|urinary|pus\s+cells?|pyuria|leukocyte\s+esterase|"
    r"specific\s+gravity)\b",
    re.I,
)
_WHITE_CELL_ANALYTE_RE = re.compile(
    r"\b(?:wbc|white\s+blood\s+cells?|leukocyte\s+count|tlc|pus\s+cells?)\b",
    re.I,
)
_BLOOD_CELL_UNIT_RE = re.compile(
    r"(?:(?:x\s*)?10\^?\d+\s*/\s*(?:[µμu]?l|cmm|mm3|cu\.?\s*mm)|"
    r"k\s*/\s*[µμu]l|"
    r"cells?\s*/\s*(?:[µμu]l|cmm|mm3|cu\.?\s*mm))",
    re.I,
)
_URINE_CELL_UNIT_RE = re.compile(r"(?:/hpf|per\s+hpf|high.power.field)", re.I)

_BLOOD_CLINICAL_ANALYTE_RE = re.compile(
    r"\b(?:hemoglobin|haemoglobin|\bhgb\b|\bhb\b|rbc|red\s+blood\s+cells?|"
    r"platelets?|plt|hematocrit|haematocrit|\bhct\b|\bpcv\b|packed\s+cell\s+volume|"
    r"\bmcv\b|\bmchc?\b|\brdw\b|\besr\b|"
    r"hba1c|glycated\s+hemoglobin|glycosylated\s+hemoglobin|"
    r"creatinine|bun|blood\s+urea(?:\s+nitrogen)?|egfr|"
    r"\balt\b|\bsgpt\b|\bast\b|\bsgot\b|\bggt\b|\balp\b|alkaline\s+phosphatase|"
    r"bilirubin(?:,\s*(?:total|direct|indirect))?|"
    r"(?:total\s+|hdl\s+|ldl\s+|vldl\s+)?cholesterol|triglycerides?|"
    r"\btsh\b|thyroid\s+stimulating\s+hormone|(?:free\s+)?t[34]\b|thyroxine|triiodothyronine|"
    r"ferritin|transferrin|tibc)\b",
    re.I,
)
_BLOOD_SECTION_CONTEXT_RE = re.compile(
    r"\b(?:complete\s+blood\s+count|cbc|ha?ematology|red\s+cell\s+indices|"
    r"differential\s+leukocyte|lipid\s+profile|thyroid\s+profile|liver\s+function|\blft\b)\b",
    re.I,
)
_URINE_SECTION_CONTEXT_RE = re.compile(
    r"\b(?:urinalysis|urine\s+(?:routine|examination|microscopy|culture))\b",
    re.I,
)
_SPECIMEN_TOKEN_MAP: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b(?:urine|urinalysis|urinary|midstream\s+urine|spot\s+urine)\b", re.I), "urine"),
    (re.compile(r"\b(?:blood|serum|plasma|whole\s+blood|edta|venous|arterial)\b", re.I), "blood"),
    (re.compile(r"\b(?:stool|fecal|sputum|saliva|csf|swab|tissue|biopsy)\b", re.I), "other"),
)


def _extract_unambiguous_specimen_from_text(text: str | None) -> str | None:
    """Return specimen compartment if text mentions exactly one verified compartment."""
    if not text:
        return None
    found: set[str] = set()
    for pat, compartment in _SPECIMEN_TOKEN_MAP:
        if pat.search(text):
            found.add(compartment)
    if len(found) == 1:
        return next(iter(found))
    return None


def resolve_specimen_context(
    parameter: str,
    unit: str | None = None,
    *,
    remarks: str | None = None,
    section_context: str | None = None,
    report_specimen: str | None = None,
) -> str:
    """
    Resolve verified specimen context without guessing ambiguous parameters.

    Explicit parameter-level cues take precedence over row remarks, section/panel
    context, blood/urine cell units, inherently compartment-specific analytes, and
    lastly an unambiguous report-level Specimen declaration.
    """
    if _URINE_ANALYTE_RE.search(parameter):
        return "urine"
    if re.search(r"\b(?:blood|serum|plasma)\b", parameter, re.I):
        return "blood"

    # Explicit per-row remarks (e.g., "Specimen: Urine" or "Specimen: Serum")
    remarks_spec = _extract_unambiguous_specimen_from_text(remarks)
    if remarks_spec is not None:
        return remarks_spec

    # White-cell / leukocyte counts stay ambiguous unless unit, section, or specimen proves blood vs urine
    if _WHITE_CELL_ANALYTE_RE.search(parameter):
        if unit and _URINE_CELL_UNIT_RE.search(unit):
            return "urine"
        if unit and _BLOOD_CELL_UNIT_RE.search(unit):
            return "blood"
        if section_context:
            if _URINE_SECTION_CONTEXT_RE.search(section_context):
                return "urine"
            if _BLOOD_SECTION_CONTEXT_RE.search(section_context):
                return "blood"
        rep_spec = _extract_unambiguous_specimen_from_text(report_specimen)
        if rep_spec in {"blood", "urine"}:
            return rep_spec
        return "unknown"

    if section_context:
        if _URINE_SECTION_CONTEXT_RE.search(section_context):
            return "urine"
        if _BLOOD_SECTION_CONTEXT_RE.search(section_context):
            return "blood"

    if _BLOOD_CLINICAL_ANALYTE_RE.search(parameter):
        return "blood"

    if re.search(
        r"\b(?:urine\s+(?:protein|ph)|protein\s*,?\s*urine|ph\s+of\s+urine)\b",
        parameter,
        re.I,
    ):
        return "urine"

    rep_spec = _extract_unambiguous_specimen_from_text(report_specimen)
    if rep_spec is not None:
        return rep_spec
    return "unknown"


def _infer_specimen_context(
    parameter: str,
    unit: str | None = None,
    *,
    remarks: str | None = None,
    section_context: str | None = None,
    report_specimen: str | None = None,
) -> str:
    return resolve_specimen_context(
        parameter,
        unit=unit,
        remarks=remarks,
        section_context=section_context,
        report_specimen=report_specimen,
    )


def _lookup_medical_education(parameter: str) -> ParameterMedicalEducation:
    """Return only educational claims and thresholds supported by registered sources."""
    name = parameter.casefold()
    if re.search(r"\b(?:hemoglobin|haemoglobin|hgb|hb)\b", name):
        return ParameterMedicalEducation(
            purpose="Hemoglobin is an iron-rich protein in red blood cells that carries oxygen from the lungs to the body.",
            why_tested="The test is often used to check for anemia and is commonly included in a complete blood count.",
            lower_levels="Lower hemoglobin may be associated with anemia; the result does not identify its cause.",
            higher_levels="Higher hemoglobin may be a sign of lung disease, heart disease, polycythemia vera, or sleep apnea; it does not identify the cause.",
            possible_lower_associations=[
                MedicalAssociation(
                    statement="Anemia, a low-hemoglobin state, can be associated with weakness, dizziness, and cold hands or feet.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_HB],
                ),
                MedicalAssociation(
                    statement="Low hemoglobin may be a sign of anemia, thalassemia, iron deficiency, liver disease, cancer, blood loss, or nutrient deficiency.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_HB],
                ),
            ],
            possible_higher_associations=[
                MedicalAssociation(
                    statement="High hemoglobin may be a sign of lung disease, heart disease, polycythemia vera, or sleep apnea.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_HB],
                ),
            ],
            influencing_factors=[
                "Laboratory, age, race, and sex reference-range differences",
                "Diet",
                "Activity level",
                "Certain medicines",
                "Dehydration",
                "Smoking",
                "Genetic conditions",
                "Living at a higher altitude",
            ],
            cannot_establish="Hemoglobin alone cannot diagnose anemia or determine its cause; use the laboratory interval and clinical context.",
            verification_status="partially_verified",
            sources=[_MEDLINE_HB],
        )

    if re.search(r"\b(?:platelets?|plt|thrombocytes?)\b", name):
        return ParameterMedicalEducation(
            purpose="Platelets are small blood components that help blood clot.",
            why_tested="A platelet count is commonly included in a complete blood count and may be used when assessing bleeding or clotting conditions.",
            lower_levels="A lower-than-normal count is called thrombocytopenia and may be associated with increased bleeding after injury.",
            higher_levels="A higher-than-normal count is called thrombocytosis and may be associated with excess clot formation.",
            possible_lower_associations=[
                MedicalAssociation(
                    statement="A lower platelet count can be associated with bleeding more than expected after a cut or injury.",
                    association_type="functional_effect",
                    sources=[_MEDLINE_PLATELET],
                ),
            ],
            possible_higher_associations=[
                MedicalAssociation(
                    statement="A higher platelet count can be associated with excess clotting; clots can block blood flow.",
                    association_type="risk_association",
                    sources=[_MEDLINE_PLATELET],
                ),
            ],
            cannot_establish="A platelet count alone cannot identify the cause or determine an individual's bleeding or clotting risk.",
            verification_status="partially_verified",
            sources=[_MEDLINE_PLATELET],
        )

    if re.search(
        r"\b(?:pus cells?|pyuria|urine wbc|wbc in urine|urine white blood cells?|"
        r"white blood cells? in urine|urine leukocytes?)\b",
        name,
    ):
        return ParameterMedicalEducation(
            purpose="Urine microscopy can count white blood cells, often called pus cells; a dipstick leukocyte-esterase test screens for a related marker.",
            why_tested="Urine white blood cells are assessed as part of urinalysis when checking for urinary-tract inflammation or possible infection.",
            lower_levels="No universal low-count interpretation is verified here; use the reference interval and measurement method printed by the laboratory.",
            higher_levels="More white blood cells in urine can occur with a urinary infection, but pyuria can also have other causes and does not identify one.",
            possible_higher_associations=[
                MedicalAssociation(
                    statement="Urinary tract infections are a common association, but pyuria alone does not establish that an infection is present.",
                    association_type="possible_cause",
                    sources=[_STERILE_PYURIA_REVIEW],
                ),
                MedicalAssociation(
                    statement="Other reported associations include sexually transmitted, viral, fungal, or parasitic infections, kidney stones, some medicines, and other conditions.",
                    association_type="possible_cause",
                    sources=[_STERILE_PYURIA_REVIEW],
                ),
            ],
            associated_symptoms=[
                MedicalAssociation(
                    statement="Urinary white cells may occur with lower urinary symptoms; the cell count alone does not establish which symptoms or cause apply.",
                    association_type="symptom_association",
                    sources=[_STERILE_PYURIA_REVIEW],
                ),
            ],
            influencing_factors=[
                "The laboratory method and its printed reference interval",
                "Sample collection; clean-catch collection helps reduce contamination",
                "Vaginal secretions can affect leukocyte-esterase screening results",
            ],
            cannot_establish="A urine white-cell result alone cannot confirm a urinary infection or identify its cause; microscopy, culture, symptoms, and context may matter.",
            verification_status="partially_verified",
            thresholds=[
                MedicalThreshold(
                    label="Typical definition discussed for sterile pyuria; not a universal reference interval",
                    value=">5–8 leukocytes/HPF",
                    threshold_type="other",
                    population_context="A 2016 clinical review describes this as a typical microscopy finding only when urine culture is negative; the review states there is no agreed definition",
                    source_title=_STERILE_PYURIA_REVIEW.title,
                    source_url=_STERILE_PYURIA_REVIEW.url,
                    publication_or_update=_STERILE_PYURIA_REVIEW.publication_or_update,
                )
            ],
            sources=[_MEDLINE_LEUKOCYTE_ESTERASE, _STERILE_PYURIA_REVIEW],
        )

    cell_roles = {
        "neutrophil": "Neutrophils are white blood cells that help defend against bacteria, viruses, and other germs.",
        "lymphocyte": "Lymphocytes include B and T cells that help fight invading germs and infected cells.",
        "monocyte": "Monocytes help kill germs, support immune responses, and clear away dead cells.",
        "eosinophil": "Eosinophils help defend against parasites and infections and are involved in allergies and inflammation.",
        "basophil": "Basophils release enzymes during allergic reactions and asthma attacks.",
    }
    if re.search(
        r"\b(?:blood differential|wbc differential|white blood cell differential|"
        r"leukocyte differential|cbc with differential)\b",
        name,
    ) or any(cell in name for cell in cell_roles):
        purpose = next(
            (role for cell, role in cell_roles.items() if cell in name),
            "A blood differential measures the amount or percentage of each type of white blood cell.",
        )
        return ParameterMedicalEducation(
            purpose=purpose,
            why_tested="It can help assess or monitor infection, immune-system conditions, and some blood cancers.",
            lower_levels="A cell-specific lower result could not be verified from this general differential-test source.",
            higher_levels="A cell-specific higher result could not be verified from this general differential-test source.",
            associated_symptoms=[
                MedicalAssociation(
                    statement="Symptoms that may prompt a differential include unusual tiredness or weakness and unexplained bruising.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_DIFFERENTIAL],
                ),
            ],
            influencing_factors=[
                "Physical injury or extreme stress",
                "Smoking",
                "Alcohol use",
                "Symptoms, medical history, and other blood tests",
            ],
            cannot_establish="A differential alone cannot diagnose the cause of an abnormal cell count.",
            verification_status="partially_verified",
            sources=[_MEDLINE_DIFFERENTIAL],
        )

    if re.search(r"\b(?:rbc|red blood cell|erythrocyte)\b", name):
        return ParameterMedicalEducation(
            purpose="Red blood cells contain hemoglobin and carry oxygen from the lungs to body cells.",
            why_tested="RBC count is usually part of a CBC and can help assess red-cell disorders.",
            lower_levels="A low RBC count may occur with anemia; the count alone cannot identify the cause.",
            higher_levels="A high RBC count can be a sign of an illness; a specific cause cannot be established from this count alone.",
            associated_symptoms=[
                MedicalAssociation(
                    statement="Low counts may be associated with shortness of breath, weakness or fatigue, headache, dizziness, heartbeat-rhythm problems, or pale skin.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_RBC],
                ),
                MedicalAssociation(
                    statement="High counts may be associated with headache, dizziness, or vision problems.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_RBC],
                ),
            ],
            cannot_establish="An RBC count alone cannot confirm a diagnosis; it is interpreted with other tests and clinical context.",
            verification_status="partially_verified",
            sources=[_MEDLINE_RBC],
        )

    if re.search(r"\b(?:wbc|white blood cell count|leukocyte count|total leukocyte count|tlc)\b", name):
        return ParameterMedicalEducation(
            purpose="WBC count measures white blood cells, which help the immune system respond to infection and other disease.",
            why_tested="A WBC count helps assess or monitor conditions associated with high or low white-cell counts.",
            lower_levels="Lower counts may be associated with immune-system conditions, some cancers, or certain medicines such as chemotherapy.",
            higher_levels="Higher counts may be associated with bacterial or viral infections, autoimmune or inflammatory disease, or allergic reactions.",
            possible_lower_associations=[
                MedicalAssociation(
                    statement="Some immune-system conditions, cancers, liver or spleen diseases, and medicines can be associated with a low count.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_WBC],
                ),
            ],
            possible_higher_associations=[
                MedicalAssociation(
                    statement="Infections, autoimmune or inflammatory conditions, cancers, and allergic reactions can be associated with a high count.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_WBC],
                ),
            ],
            cannot_establish="A WBC count alone cannot confirm a diagnosis; it is usually considered with other tests.",
            verification_status="partially_verified",
            sources=[_MEDLINE_WBC],
        )

    if re.search(r"\b(?:urine\s+ph|ph\s+of\s+urine|urine acidity)\b|\Aph\Z", name):
        return ParameterMedicalEducation(
            purpose="Urine pH measures how acidic or alkaline a urine sample is.",
            why_tested="It may help assess urine-acidity changes, kidney-stone risk, or certain metabolic conditions.",
            lower_levels="A lower urine pH may be associated with diarrhea, metabolic acidosis, or starvation; the result alone does not identify a cause.",
            higher_levels="A higher urine pH may be associated with a urinary infection, vomiting, kidney failure, or renal tubular acidosis.",
            possible_lower_associations=[
                MedicalAssociation(
                    statement="MedlinePlus lists diarrhea, excess acid in body fluids, and starvation as possible associations with a low urine pH.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_PH],
                ),
            ],
            possible_higher_associations=[
                MedicalAssociation(
                    statement="MedlinePlus lists urinary tract infection, vomiting, kidney failure, and renal tubular acidosis as possible associations with a high urine pH.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_PH],
                ),
            ],
            influencing_factors=[
                "Diet: fruits and vegetables may raise pH, while fish, meat, or cheese may lower it",
                "Some medicines can affect the result",
                "Laboratory methods and reference values can vary",
            ],
            thresholds=[
                MedicalThreshold(
                    label="Commonly reported urine pH reference values",
                    value="4.6-8.0",
                    threshold_type="reference_interval",
                    population_context="General patient education; MedlinePlus says laboratory ranges may vary; this is not a diagnostic criterion",
                    source_title=_MEDLINE_URINE_PH.title,
                    source_url=_MEDLINE_URINE_PH.url,
                    publication_or_update=_MEDLINE_URINE_PH.publication_or_update,
                )
            ],
            cannot_establish="Urine pH alone cannot diagnose a kidney stone, infection, or metabolic condition or establish its cause.",
            verification_status="partially_verified",
            sources=[_MEDLINE_URINE_PH],
        )

    if re.search(r"\b(?:hematocrit|haematocrit|hct|pcv|packed cell volume)\b", name):
        return ParameterMedicalEducation(
            purpose="Hematocrit measures the percentage of blood made up of red blood cells.",
            why_tested="It is often included in a CBC to check general health or monitor and assess blood disorders.",
            lower_levels="A low hematocrit can be a sign of anemia or another condition affecting blood.",
            higher_levels="A high hematocrit can be a sign of dehydration, a blood disorder, or another medical condition.",
            associated_symptoms=[
                MedicalAssociation(
                    statement="Anemia-related symptoms may include shortness of breath, weakness or fatigue, headache, dizziness, or heartbeat-rhythm problems.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_HCT],
                ),
            ],
            cannot_establish="Hematocrit alone cannot identify the cause; patterns across the CBC may be needed.",
            verification_status="partially_verified",
            sources=[_MEDLINE_HCT],
        )

    if re.search(r"\b(?:mcv|mean corpuscular volume|mean cell volume)\b", name):
        return ParameterMedicalEducation(
            purpose="MCV measures the average size of red blood cells.",
            why_tested="MCV is often part of a CBC and helps classify red-cell patterns alongside other tests.",
            lower_levels="Smaller-than-usual red cells may be associated with some forms of anemia or other conditions.",
            higher_levels="Larger-than-usual red cells may be associated with some forms of anemia, vitamin deficiencies, or other conditions.",
            associated_symptoms=[
                MedicalAssociation(
                    statement="Symptoms associated with anemia may include shortness of breath, weakness or fatigue, headache, dizziness, or heartbeat-rhythm problems.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_MCV],
                ),
            ],
            cannot_establish="MCV alone cannot diagnose the type or cause of anemia; it is interpreted with other CBC results.",
            verification_status="partially_verified",
            sources=[_MEDLINE_MCV],
        )

    if re.search(r"\b(?:egfr|estimated gfr|glomerular filtration rate)\b", name):
        return ParameterMedicalEducation(
            purpose="eGFR estimates how well the kidneys filter waste from blood.",
            why_tested="It is used to screen, help assess, and monitor kidney filtering function.",
            lower_levels="A slower filtering rate may be a sign that kidney disease has damaged the kidneys.",
            higher_levels="A high eGFR does not by itself establish a disease; no universal interpretation is provided here.",
            influencing_factors=["The eGFR formula", "age", "weight", "height", "sex", "creatinine production"],
            cannot_establish="One eGFR result alone cannot confirm kidney disease or identify its cause.",
            verification_status="partially_verified",
            sources=[_MEDLINE_EGFR],
        )

    if re.search(r"\b(?:creatinine|serum creatinine)\b", name):
        return ParameterMedicalEducation(
            purpose="Creatinine is a muscle-related waste product that kidneys filter from blood into urine.",
            why_tested="Creatinine is used to check and monitor kidney health, often alongside eGFR or other measurements.",
            lower_levels="A lower creatinine value can reflect differences in muscle amount, food, age, or activity; it does not by itself identify a disease.",
            higher_levels="Creatinine can build up in blood when kidney filtering is impaired, but a result alone cannot confirm kidney disease.",
            influencing_factors=["Muscle amount", "food", "age", "physical activity", "the eGFR calculation"],
            cannot_establish="Creatinine alone is not the best measure of kidney filtration and cannot diagnose the cause of an abnormal result.",
            verification_status="partially_verified",
            sources=[_MEDLINE_CREATININE],
        )

    if re.search(
        r"\b(?:blood in urine|urine blood|hematuria|urine rbc|rbc in urine)\b|"
        r"\b(?:blood|rbc|red blood cells?)\b.*\burine\b|"
        r"\burine\b.*\b(?:blood|rbc|red blood cells?)\b",
        name,
    ):
        return ParameterMedicalEducation(
            purpose="A urinalysis can detect blood cells in urine, including amounts too small to see.",
            why_tested="This test can help check urinary-tract, kidney, and liver health or investigate urinary symptoms.",
            lower_levels="This is generally reported as detected or not detected; no universal low-level threshold is provided here.",
            higher_levels="Detected blood can have many causes and may need follow-up testing; the result alone does not identify a cause.",
            possible_higher_associations=[
                MedicalAssociation(
                    statement="Possible causes include infection, kidney or bladder stones, injury, inflammation, some medicines, intense exercise, sexual activity, or menstruation.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_BLOOD],
                ),
                MedicalAssociation(
                    statement="Blood in urine can sometimes be associated with kidney, bladder, or prostate disease, but this finding alone does not establish any of them.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_BLOOD],
                ),
            ],
            associated_symptoms=[
                MedicalAssociation(
                    statement="Symptoms that may prompt testing include painful or frequent urination, back pain, or abdominal pain.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_URINE_BLOOD],
                ),
            ],
            influencing_factors=[
                "Some medicines and foods can change urine color",
                "Intense exercise or sexual activity",
                "Menstruation or other blood contaminating the sample",
            ],
            cannot_establish="A positive urine-blood result cannot determine the cause; additional tests and clinical context may be needed.",
            verification_status="partially_verified",
            sources=[_MEDLINE_URINE_BLOOD],
        )

    if re.search(
        r"\bproteinuria\b|\bprotein\b.*\burine\b|\burine\b.*\bprotein\b",
        name,
    ):
        return ParameterMedicalEducation(
            purpose="A urine protein test measures how much protein is present; normally, urine contains very little protein.",
            why_tested="It can be part of urinalysis or help detect and monitor kidney damage.",
            lower_levels="A negative result means the sample did not contain too much protein at the time of testing.",
            higher_levels="A large or persistently high result may indicate kidney disease or kidney damage, but does not identify its cause.",
            possible_higher_associations=[
                MedicalAssociation(
                    statement="Persistently high urine protein may be a sign of kidney disease or kidney damage from another condition.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_PROTEIN],
                ),
                MedicalAssociation(
                    statement="A temporary high result can occur with strenuous exercise, dehydration, diet, stress, or pregnancy.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_PROTEIN],
                ),
            ],
            associated_symptoms=[
                MedicalAssociation(
                    statement="Later-stage kidney disease may be associated with swelling, fatigue, changes in urination, bloody or foamy urine, appetite or weight loss, muscle cramps, nausea, shortness of breath, sleep problems, or trouble thinking clearly.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_URINE_PROTEIN],
                ),
            ],
            influencing_factors=[
                "Strenuous exercise",
                "Dehydration",
                "Diet or stress",
                "Pregnancy",
                "Whether protein remains high over time",
            ],
            cannot_establish="One urine protein result cannot diagnose kidney disease or identify the cause; persistent results and other tests matter.",
            verification_status="partially_verified",
            sources=[_MEDLINE_URINE_PROTEIN],
        )

    if re.search(r"\b(?:nitrites? in urine|urine nitrites?|nitrite|nitrites)\b", name):
        return ParameterMedicalEducation(
            purpose="The test checks whether nitrites are present in urine; some bacteria convert normal urine nitrates into nitrites.",
            why_tested="It is part of some urinalysis tests and can help assess for a urinary tract infection.",
            lower_levels="A negative nitrite result does not rule out infection because some bacteria do not make nitrites.",
            higher_levels="Nitrites detected in urine may indicate a urinary tract infection, but do not diagnose one by themselves.",
            possible_higher_associations=[
                MedicalAssociation(
                    statement="Nitrites in urine may be associated with a urinary tract infection; interpretation also considers other urinalysis findings and symptoms.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_NITRITES],
                ),
            ],
            associated_symptoms=[
                MedicalAssociation(
                    statement="Urinary-infection symptoms may include frequent urges to urinate, pain or burning during urination, dark or cloudy urine, or fever.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_URINE_NITRITES],
                ),
            ],
            influencing_factors=[
                "Whether the bacteria present convert nitrates to nitrites",
                "Other urinalysis findings, including urine white blood cells",
            ],
            cannot_establish="A positive or negative nitrite result alone cannot confirm or exclude a urinary tract infection.",
            verification_status="partially_verified",
            sources=[_MEDLINE_URINE_NITRITES],
        )

    if re.search(
        r"\bbilirubinuria\b|\bbilirubin\b.*\burine\b|\burine\b.*\bbilirubin\b",
        name,
    ):
        return ParameterMedicalEducation(
            purpose="A urine bilirubin test checks for bilirubin, a yellow substance produced when red blood cells break down and processed by the liver.",
            why_tested="It is often part of urinalysis and can provide one piece of information about liver or bile-duct health.",
            lower_levels="Bilirubin is normally not found in urine; a result with none detected does not by itself assess all liver functions.",
            higher_levels="Bilirubin detected in urine may be an early sign of a liver condition or a problem with bile flow.",
            possible_higher_associations=[
                MedicalAssociation(
                    statement="Bilirubin in urine may be associated with liver disease, including hepatitis or cirrhosis, or a bile-duct blockage.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_URINE_BILIRUBIN],
                ),
            ],
            associated_symptoms=[
                MedicalAssociation(
                    statement="Symptoms that may prompt testing include nausea, fatigue, weakness, jaundice, abdominal swelling or pain, dark urine, pale stool, or itching.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_URINE_BILIRUBIN],
                ),
            ],
            influencing_factors=["Some medicines and supplements may affect results"],
            cannot_establish="Urine bilirubin is only one measure of liver health and cannot diagnose a specific liver or bile-duct condition.",
            verification_status="partially_verified",
            sources=[_MEDLINE_URINE_BILIRUBIN],
        )

    if re.search(r"\b(?:urinalysis|urine analysis|urine test)\b", name):
        return ParameterMedicalEducation(
            purpose="Urinalysis examines urine appearance and may measure pH, blood, protein, glucose, ketones, bilirubin, cells, crystals, casts, and germs.",
            why_tested="It is commonly used to check general health and may help assess urinary infections, kidney problems, or diabetes.",
            lower_levels="A urinalysis is a group of different tests, so there is no single lower-level interpretation for the panel.",
            higher_levels="Interpretation depends on which component is abnormal; the panel alone does not identify a diagnosis.",
            cannot_establish="A urinalysis panel cannot establish a specific diagnosis without the individual results and clinical context.",
            verification_status="partially_verified",
            sources=[_MEDLINE_URINALYSIS],
        )

    if re.search(r"\b(?:alt|sgpt|ast|sgot|bilirubin|alkaline phosphatase|ggt|alp|liver function)\b", name):
        return ParameterMedicalEducation(
            purpose="Liver panels measure proteins, enzymes, pigments, and clotting markers related to the liver.",
            why_tested="They help assess possible liver damage, follow known liver disease, or monitor medicine effects.",
            lower_levels="A low result's meaning depends on which liver test is measured; no general low-level interpretation is verified here.",
            higher_levels="Abnormal liver-test patterns may point to liver disease or injury, but tests alone usually cannot diagnose a specific disease.",
            associated_symptoms=[
                MedicalAssociation(
                    statement="Symptoms that may prompt liver testing include nausea, fatigue, weakness, jaundice, abdominal swelling or pain, ankle swelling, dark urine, pale stool, or itching.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_LIVER],
                ),
            ],
            influencing_factors=["Which marker is measured", "fasting instructions", "medicines", "the pattern across the liver panel"],
            cannot_establish="A single liver marker cannot diagnose a specific liver condition; interpretation uses patterns across tests and clinical context.",
            verification_status="partially_verified",
            sources=[_MEDLINE_LIVER],
        )

    if re.search(r"\b(?:ldl|hdl|cholesterol|triglycerides?|lipid profile|lipid panel|vldl)\b", name):
        if "ldl" in name:
            higher_text = "High LDL is associated with increased coronary and other heart-disease risk."
        elif "triglyceride" in name:
            higher_text = "High triglycerides may increase heart-disease risk."
        elif "hdl" in name:
            higher_text = "Higher HDL may help reduce heart-attack or stroke risk."
        else:
            higher_text = "The significance of a high result depends on which lipid is measured."
        return ParameterMedicalEducation(
            purpose="Lipid tests measure cholesterol and triglycerides carried in blood.",
            why_tested="Results provide information used with other factors to estimate heart-disease risk.",
            lower_levels="The significance of a lower result depends on the lipid measured and the person's overall context; no universal threshold is supplied here.",
            higher_levels=higher_text,
            possible_higher_associations=[
                MedicalAssociation(
                    statement=higher_text + " This is a risk association, not a diagnosis.",
                    association_type="risk_association",
                    sources=[_MEDLINE_LIPIDS],
                ),
            ],
            influencing_factors=["Age", "risk factors", "family history", "the particular lipid measured"],
            cannot_establish="A lipid result alone cannot diagnose heart disease or set an individual treatment target.",
            verification_status="partially_verified",
            sources=[_MEDLINE_LIPIDS],
        )

    if re.search(r"\b(?:glucose|blood sugar)\b", name):
        return ParameterMedicalEducation(
            purpose="Blood glucose measures sugar in the blood; glucose is the body's main energy source.",
            why_tested="Blood glucose testing checks for high or low blood sugar and may help assess related health conditions.",
            lower_levels="Low blood glucose may be associated with diabetes medicines; in people without diabetes it is less common and can have medicine- or illness-related causes.",
            higher_levels="High blood glucose may be associated with prediabetes, diabetes, pancreas or adrenal conditions, or side effects of certain medicines.",
            possible_lower_associations=[
                MedicalAssociation(
                    statement="Low blood glucose is often associated with certain diabetes medicines; it may also occur with some medicines or kidney or liver diseases.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_GLUCOSE],
                ),
            ],
            possible_higher_associations=[
                MedicalAssociation(
                    statement="High blood glucose may be associated with prediabetes, diabetes, pancreas or adrenal conditions, or certain medicines.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_GLUCOSE],
                ),
            ],
            cannot_establish="A glucose result alone cannot diagnose its cause; fasting status and the specific test matter.",
            verification_status="partially_verified",
            sources=[_MEDLINE_GLUCOSE],
        )

    if re.search(r"\b(?:tsh|thyroid stimulating hormone|thyrotropin|thyroid hormone|t3|t4|thyroxine|triiodothyronine)\b", name):
        return ParameterMedicalEducation(
            purpose="TSH is a pituitary hormone that signals the thyroid; thyroid hormones help regulate how the body uses energy.",
            why_tested="TSH testing checks how the thyroid is working and can help assess too much or too little thyroid hormone.",
            lower_levels="A low TSH may be a sign of a thyroid problem, but TSH alone cannot show its cause.",
            higher_levels="A high TSH may be a sign of a thyroid problem, but TSH alone cannot show its cause.",
            cannot_establish="One thyroid result cannot identify the cause; TSH is interpreted with thyroid hormone tests and clinical context.",
            verification_status="partially_verified",
            sources=[_MEDLINE_TSH],
        )

    if re.search(r"\b(?:ferritin|serum ferritin)\b", name):
        return ParameterMedicalEducation(
            purpose="Ferritin is a protein that stores iron; a blood test estimates the body's stored iron.",
            why_tested="It helps assess iron stores and may be used with other tests to investigate or monitor iron-related conditions.",
            lower_levels="Lower ferritin may be associated with iron deficiency anemia or another condition related to low iron.",
            higher_levels="Higher ferritin may be associated with excess iron, inflammation, infection, surgery, or other health conditions.",
            possible_lower_associations=[
                MedicalAssociation(
                    statement="Low ferritin may be associated with iron deficiency anemia or another low-iron condition.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_FERRITIN],
                ),
            ],
            possible_higher_associations=[
                MedicalAssociation(
                    statement="Higher ferritin may be associated with iron overload, inflammation, autoimmune disease, liver disease, cancer, obesity, alcohol use disorder, or hyperthyroidism.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_FERRITIN],
                ),
            ],
            associated_symptoms=[
                MedicalAssociation(
                    statement="Low-iron symptoms may include shortness of breath, fatigue, dizziness, irregular heartbeat, pale skin, or restless legs.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_FERRITIN],
                ),
                MedicalAssociation(
                    statement="Symptoms of excess iron may include fatigue, joint or abdominal pain, sexual difficulties, or skin-color changes.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_FERRITIN],
                ),
            ],
            influencing_factors=[
                "Inflammation, infection, or surgery",
                "Certain medicines",
                "Liver disease and other health conditions",
            ],
            cannot_establish="Ferritin alone cannot identify why a result is high or low; interpretation uses other tests and clinical context.",
            verification_status="partially_verified",
            sources=[_MEDLINE_FERRITIN],
        )

    if re.search(r"\b(?:tibc|total iron[- ]binding capacity|transferrin)\b", name):
        purpose = (
            "Transferrin is a protein that carries iron through the blood."
            if "transferrin" in name
            else "Total iron-binding capacity measures how well iron attaches to transferrin and other blood proteins."
        )
        return ParameterMedicalEducation(
            purpose=purpose,
            why_tested="This test is part of an iron panel used to assess iron levels with other results.",
            lower_levels="A parameter-specific lower-level meaning could not be verified from the consulted source.",
            higher_levels="A parameter-specific higher-level meaning could not be verified from the consulted source.",
            cannot_establish="This result alone cannot establish an iron-related diagnosis or its cause.",
            verification_status="partially_verified",
            sources=[_MEDLINE_IRON],
        )

    if re.search(r"\b(?:serum iron|serum fe|iron)\b", name):
        return ParameterMedicalEducation(
            purpose="A serum iron test measures iron in the blood; related tests measure iron transport or storage.",
            why_tested="Iron tests help assess low or high iron levels and may be ordered with other blood tests.",
            lower_levels="Low iron test results may be associated with iron-deficiency anemia, other anemia, or thalassemia.",
            higher_levels="High iron test results may be associated with hemochromatosis, lead poisoning, or liver disease.",
            possible_lower_associations=[
                MedicalAssociation(
                    statement="Low iron results may be associated with iron-deficiency anemia, other anemia, or thalassemia.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_IRON],
                ),
            ],
            possible_higher_associations=[
                MedicalAssociation(
                    statement="High iron results may be associated with hemochromatosis, lead poisoning, or liver disease.",
                    association_type="possible_cause",
                    sources=[_MEDLINE_IRON],
                ),
            ],
            associated_symptoms=[
                MedicalAssociation(
                    statement="Symptoms that may prompt evaluation for low iron include fatigue, dizziness, shortness of breath, or irregular heartbeat.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_IRON],
                ),
                MedicalAssociation(
                    statement="Symptoms that may prompt evaluation for high iron include fatigue, joint or abdominal pain, sexual difficulties, or skin-color changes.",
                    association_type="symptom_association",
                    sources=[_MEDLINE_IRON],
                ),
            ],
            influencing_factors=[
                "Iron levels vary during the day and may be higher in the morning",
                "Age, sex, and diet",
                "Some medicines, including birth control pills and estrogen",
                "Menstrual cycles",
            ],
            cannot_establish="An iron result alone cannot diagnose a condition; interpretation considers symptoms, history, and other tests.",
            verification_status="partially_verified",
            sources=[_MEDLINE_IRON],
        )

    if re.search(r"\b(?:sodium|potassium|chloride|bicarbonate|calcium|electrolyte|albumin|total protein|bun|blood urea nitrogen)\b", name):
        return ParameterMedicalEducation(
            purpose="This is one of the substances measured in a metabolic panel; its role depends on the specific analyte.",
            why_tested="A metabolic panel helps review metabolism, kidney and liver health, glucose, proteins, and fluid/electrolyte balance.",
            lower_levels="The meaning of a lower result depends on the exact analyte; a general cause or threshold could not be verified from the panel source.",
            higher_levels="The meaning of a higher result depends on the exact analyte; a general cause or threshold could not be verified from the panel source.",
            cannot_establish="A panel result alone cannot establish a diagnosis; use the analyte-specific laboratory interval and clinical context.",
            verification_status="partially_verified",
            sources=[_MEDLINE_CMP],
        )

    if re.search(r"\b(?:hba1c|glycated hemoglobin|glycosylated hemoglobin|a1c)\b", name):
        return ParameterMedicalEducation(
            purpose="A1C measures glucose attached to hemoglobin and reflects average blood glucose over about three months.",
            why_tested="A1C can help identify prediabetes or type 2 diabetes and is also used to monitor diabetes.",
            lower_levels="NIDDK describes A1C categories below 5.7% as normal for type 2 diabetes/prediabetes assessment; this is not a universal target for every context.",
            higher_levels="NIDDK categories are 5.7–6.4% for prediabetes and 6.5% or above for diabetes; a diagnostic result generally needs confirmation.",
            thresholds=[
                MedicalThreshold(
                    label="Normal category",
                    value="<5.7",
                    unit="%",
                    threshold_type="diagnostic_criterion",
                    population_context="Type 2 diabetes/prediabetes assessment using an NGSP-certified laboratory method",
                    source_title=_NIDDK_A1C.title,
                    source_url=_NIDDK_A1C.url,
                    publication_or_update=_NIDDK_A1C.publication_or_update,
                ),
                MedicalThreshold(
                    label="Prediabetes category",
                    value="5.7–6.4",
                    unit="%",
                    threshold_type="diagnostic_criterion",
                    population_context="Type 2 diabetes/prediabetes assessment using an NGSP-certified laboratory method",
                    source_title=_NIDDK_A1C.title,
                    source_url=_NIDDK_A1C.url,
                    publication_or_update=_NIDDK_A1C.publication_or_update,
                ),
                MedicalThreshold(
                    label="Diabetes category",
                    value=">=6.5",
                    unit="%",
                    threshold_type="diagnostic_criterion",
                    population_context="Type 2 diabetes assessment using an NGSP-certified laboratory method; confirm when there are no clear symptoms",
                    source_title=_NIDDK_A1C.title,
                    source_url=_NIDDK_A1C.url,
                    publication_or_update=_NIDDK_A1C.publication_or_update,
                ),
            ],
            influencing_factors=["Some conditions can affect A1C accuracy; see the linked NIDDK page's affected-results section."],
            cannot_establish="An A1C result may need confirmation and is not used to diagnose type 1 or gestational diabetes.",
            verification_status="verified",
            sources=[_NIDDK_A1C],
        )

    return _unavailable(parameter)


def lookup_medical_education(
    parameter: str,
    unit: str | None = None,
    *,
    remarks: str | None = None,
    section_context: str | None = None,
    report_specimen: str | None = None,
) -> ParameterMedicalEducation:
    specimen_context = _infer_specimen_context(
        parameter,
        unit,
        remarks=remarks,
        section_context=section_context,
        report_specimen=report_specimen,
    )
    if (
        specimen_context == "unknown"
        and _WHITE_CELL_ANALYTE_RE.search(parameter)
    ):
        education = _unavailable(parameter)
    elif specimen_context == "urine" and _WHITE_CELL_ANALYTE_RE.search(parameter):
        education = _lookup_medical_education("Urine WBC")
    else:
        education = _lookup_medical_education(parameter)
    return education.model_copy(
        update={
            "parameter_key": parameter.strip().lower(),
            "specimen_context": specimen_context,
        }
    )


def with_report_context(education: ParameterMedicalEducation, result: str | None,
                        unit: str | None, reference_range: str | None,
                        classification: str) -> str:
    """Summarize only extracted facts and the deterministic report-range classification."""
    observed = "not reported" if result is None else result
    observed_unit = f" {unit}" if unit else ""
    if reference_range:
        comparison = f" The report lists reference interval {reference_range}."
    else:
        comparison = " The report does not list a reference interval."
    return (
        f"Your report lists {observed}{observed_unit}; its report-based status is "
        f"{classification.replace('_', ' ')}.{comparison} "
        f"{education.cannot_establish}"
    )
