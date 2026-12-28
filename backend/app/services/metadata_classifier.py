"""Separates report metadata from laboratory parameters and normalizes parameter names."""

import re
from app.services.text_normalizer import normalize_inline_text

METADATA_KEY_MAP: dict[str, str] = {
    "report id": "report_id",
    "report no": "report_id",
    "report number": "report_id",
    "report #": "report_id",
    "accession": "accession_number",
    "accession no": "accession_number",
    "accession number": "accession_number",
    "accession id": "accession_number",
    "sample id": "sample_id",
    "sample no": "sample_id",
    "specimen id": "sample_id",
    "specimen": "specimen",
    "specimen type": "specimen",
    "sample type": "specimen",
    "lab id": "lab_id",
    "lab no": "lab_id",
    "patient": "patient_name",
    "patient name": "patient_name",
    "test patient": "patient_name",
    "name": "patient_name",
    "patient id": "patient_id",
    "test id": "patient_id",
    "uhid": "patient_id",
    "mrn": "patient_id",
    "registration no": "patient_id",
    "reg no": "patient_id",
    "reg. no": "patient_id",
    "registration id": "patient_id",
    "registration number": "patient_id",
    "client id": "patient_id",
    "age": "age",
    "sex": "sex",
    "gender": "gender",
    "age / sex": "age_sex",
    "age/sex": "age_sex",
    "dob": "date_of_birth",
    "date of birth": "date_of_birth",
    "date": "report_date",
    "report date": "report_date",
    "reported": "report_date",
    "reported date": "report_date",
    "reported on": "report_date",
    "printed on": "printed_date",
    "collection date": "collection_date",
    "collected": "collection_date",
    "collected date": "collection_date",
    "collected on": "collection_date",
    "collection time": "collection_time",
    "sample date": "collection_date",
    "received": "received_date",
    "received date": "received_date",
    "received on": "received_date",
    "specimen source": "specimen",
    "doctor": "doctor_name",
    "doctor name": "doctor_name",
    "physician": "doctor_name",
    "referring physician": "referred_by",
    "referring doctor": "referred_by",
    "referring clinician": "referred_by",
    "referred by": "referred_by",
    "ref. by": "referred_by",
    "ref by": "referred_by",
    "ordering physician": "doctor_name",
    "ordering unit": "ordering_unit",
    "verified by": "verified_by",
    "authorized by": "authorized_by",
    "authorized signatory": "authorized_by",
    "reviewed by": "reviewed_by",
    "reviewed date": "reviewed_date",
    "pathologist": "pathologist",
    "signature": "signature",
    "end of report": "administrative_note",
    "laboratory": "laboratory_name",
    "laboratory name": "laboratory_name",
    "lab name": "laboratory_name",
    "lab": "laboratory_name",
    "hospital": "facility_name",
    "clinic": "facility_name",
    "department": "department",
    "report status": "report_status",
    "status": "report_status",
    "method": "method",
    "methodology": "method",
    "investigations": "investigations",
    "daily case number": "case_number",
    "fasting": "fasting_status",
    "fasting status": "fasting_status",
    "tat": "turnaround_time",
    "turnaround time": "turnaround_time",
    "address": "address",
    "phone": "phone",
    "contact": "phone",
    "email": "email",
    "page": "page",
    "page no": "page",
    "order id": "order_id",
    "visit id": "visit_id",
    "bill no": "bill_number",
    "invoice no": "invoice_number",
    "purpose": "note",
    "disclaimer": "disclaimer",
    "note": "note",
    "notes": "note",
    "comment": "note",
    "comments": "note",
}

METADATA_PREFIX_TOKENS = (
    "report id",
    "report no",
    "report number",
    "sample id",
    "specimen id",
    "patient id",
    "patient name",
    "collection date",
    "report date",
    "received date",
    "report status",
    "referred by",
    "doctor",
    "physician",
    "laboratory",
    "accession",
    "uhid",
    "mrn",
)

PARAMETER_CANONICAL_ALIASES: dict[str, str] = {
    "hb": "Hemoglobin",
    "hgb": "Hemoglobin",
    "haemoglobin": "Hemoglobin",
    "hemoglobin": "Hemoglobin",
    "wbc": "White Blood Cell Count (WBC)",
    "total wbc": "White Blood Cell Count (WBC)",
    "tlc": "Total Leukocyte Count (TLC)",
    "rbc": "Red Blood Cell Count (RBC)",
    "plt": "Platelet Count",
    "platelets": "Platelet Count",
    "pcv": "Packed Cell Volume (Hematocrit)",
    "hct": "Hematocrit",
    "mcv": "Mean Corpuscular Volume (MCV)",
    "mch": "Mean Corpuscular Hemoglobin (MCH)",
    "mchc": "Mean Corpuscular Hemoglobin Concentration (MCHC)",
    "rdw": "Red Cell Distribution Width (RDW)",
    "esr": "Erythrocyte Sedimentation Rate (ESR)",
    "fbs": "Fasting Blood Glucose",
    "fasting glucose": "Fasting Blood Glucose",
    "fasting blood sugar": "Fasting Blood Glucose",
    "rbs": "Random Blood Glucose",
    "ppbs": "Postprandial Blood Glucose",
    "hba1c": "Glycated Hemoglobin (HbA1c)",
    "tsh": "Thyroid Stimulating Hormone (TSH)",
    "ft3": "Free Triiodothyronine (Free T3)",
    "ft4": "Free Thyroxine (Free T4)",
    "alt": "Alanine Aminotransferase (ALT / SGPT)",
    "sgpt": "Alanine Aminotransferase (ALT / SGPT)",
    "ast": "Aspartate Aminotransferase (AST / SGOT)",
    "sgot": "Aspartate Aminotransferase (AST / SGOT)",
    "alp": "Alkaline Phosphatase (ALP)",
    "bun": "Blood Urea Nitrogen (BUN)",
    "crp": "C-Reactive Protein (CRP)",
    "ldl": "Low-Density Lipoprotein (LDL Cholesterol)",
    "hdl": "High-Density Lipoprotein (HDL Cholesterol)",
    "vldl": "Very Low-Density Lipoprotein (VLDL Cholesterol)",
    "tg": "Triglycerides",
    "egfr": "Estimated Glomerular Filtration Rate (eGFR)",
    "vit d": "Vitamin D (25-Hydroxy)",
    "vitamin d": "Vitamin D (25-Hydroxy)",
    "b12": "Vitamin B12",
}

_SECTION_HEADING_KEYWORDS = {
    "complete blood count",
    "cbc",
    "liver function test",
    "liver function tests",
    "lft",
    "renal function test",
    "kidney function test",
    "kft",
    "rft",
    "lipid profile",
    "thyroid profile",
    "thyroid function test",
    "biochemistry",
    "hematology",
    "haematology",
    "serology",
    "urinalysis",
    "urine examination",
    "electrolytes",
    "metabolic panel",
    "patient details",
    "patient information",
    "report details",
    "specimen details",
    "differential leukocyte count",
    "red cell indices",
    "coagulation profile",
    "urine microscopy",
    "electrolyte panel",
    "end of report",
    "administrative notes",
    "microbiology",
    "bacteriology",
    "mycology",
    "parasitology",
    "culture and sensitivity",
    "culture & sensitivity",
    "antibiotic sensitivity",
    "antimicrobial susceptibility",
    "susceptibility testing",
    "histopathology",
    "surgical pathology",
    "cytopathology",
    "cytology",
    "radiology",
    "imaging",
    "clinical summary",
    "clinical notes",
    "peripheral smear",
    "endocrinology",
    "clinical pathology",
    "renal function",
    "electrolytes",
    "narrative-only addendum",
    "patient & request details",
    "report information",
    "additional tests",
    "laboratory comments",
    "comments and administrative notes",
    "macroscopic examination",
    "chemical examination",
    "microscopic examination",
    "end of report",
}

MICROBIOLOGY_SECTION_KEYWORDS = {
    "microbiology",
    "bacteriology",
    "mycology",
    "culture and sensitivity",
    "culture & sensitivity",
    "antibiotic sensitivity",
    "antimicrobial susceptibility",
}

MICROBIOLOGY_NARRATIVE_LABELS = {
    "date of sample collection",
    "date of reporting",
    "sample type",
    "specimen",
    "specimen type",
    "organism isolated",
    "organism",
    "colony count",
    "culture",
    "culture report",
    "culture result",
    "culture status",
    "anaerobic culture",
    "anaerobic culture result",
    "aerobic culture",
    "aerobic culture result",
    "incubation",
    "gram stain",
    "wet mount",
    "koh mount",
    "afb stain",
    "stain",
    "microscopy",
    "growth",
}


NARRATIVE_SECTION_KEYWORDS = {
    "microbiology",
    "bacteriology",
    "mycology",
    "parasitology",
    "culture and sensitivity",
    "culture & sensitivity",
    "antibiotic sensitivity",
    "antimicrobial susceptibility",
    "susceptibility testing",
    "histopathology",
    "cytopathology",
    "cytology",
    "surgical pathology",
    "biopsy",
    "radiology",
    "imaging",
    "ultrasonography",
    "ultrasound",
    "clinical summary",
    "clinical notes",
    "clinical impression",
    "microscopy",
    "urine microscopy",
    "peripheral smear",
    "impression",
    "laboratory comments",
    "comments and administrative notes",
}

CLINICAL_NARRATIVE_LABELS = MICROBIOLOGY_NARRATIVE_LABELS | {
    "clinical history",
    "clinical notes",
    "clinical correlation",
    "sample integrity",
    "specimen integrity",
    "repeat sample",
    "repeat sample required",
    "specimen adequacy",
    "specimen condition",
    "gross examination",
    "gross description",
    "macroscopic",
    "microscopic examination",
    "microscopic description",
    "microscopic findings",
    "impression",
    "conclusion",
    "diagnosis",
    "comments",
    "recommendation",
    "recommendations",
    "interpretation",
    "findings",
    "morphology",
    "rbc morphology",
    "wbc morphology",
    "platelet morphology",
    "peripheral smear",
    "peripheral blood smear",
}


def is_microbiology_section(text: str | None) -> bool:
    if not text:
        return False
    norm = normalize_inline_text(text).lower().rstrip(":").strip()
    return any(k in norm for k in MICROBIOLOGY_SECTION_KEYWORDS)


def is_narrative_section(text: str | None) -> bool:
    """Return True when the active section primarily holds narrative/descriptive clinical reports."""
    if not text:
        return False
    norm = normalize_inline_text(text).lower().rstrip(":").strip()
    return any(k in norm for k in NARRATIVE_SECTION_KEYWORDS)


def is_template_placeholder(text: str | None) -> bool:
    if not text:
        return False
    norm = normalize_inline_text(text)
    if re.search(r"_{3,}|<\s*_{2,}\s*>|\[\s*(?:blank|pending|tbd|enter[^]]*)\s*\]", norm, re.IGNORECASE):
        return True
    return False


_INSTRUCTION_OR_PROTOCOL_RE = re.compile(
    r"^(?:note\s*:|please\s+|correlate\s+clinically|kindly\s+correlate|specimen\s+should|incubat(?:ed|ion)\s+at\b|for\s+in[\s\-]?vitro|method\s*:|pre[\-\s]?printed\s+instruction\b|interpretive\s+(?:comment|note)\s*:|susceptibility\s+legend\s*:)",
    re.IGNORECASE,
)


def is_instruction_or_protocol_boilerplate(text: str | None) -> bool:
    """Detect procedural instructions or standalone protocol sentences rather than patient findings."""
    if not text:
        return False
    norm = normalize_inline_text(text)
    if _INSTRUCTION_OR_PROTOCOL_RE.match(norm):
        return True
    lower = norm.lower()
    if any(
        phrase in lower
        for phrase in (
            "correlate clinically",
            "clinical correlation",
            "pre-printed instruction",
            "do not infer",
            "reproduced as printed",
            "preserve as reported",
            "fictional, created only for software",
            "not a medical record",
            "must not be used for clinical decisions",
            "not ai-generated",
            "fixture design:",
            "not formatted as a table",
            "extract each analyte",
            "intentionally repeats table values",
            "are not supplied",
            "does not include a flag",
            "does not state a result flag",
            "no reference interval is printed",
            "values below are fictional",
            "this field is intentionally blank",
            "expected extraction",
            "without adding clinical interpretation",
            "qualified healthcare professional",
            "generated for software testing",
            "qa fixture only",
        )
    ):
        return True
    return False


_NON_METADATA_PHRASE_WORDS = {
    "reference",
    "interval",
    "range",
    "flag",
    "result",
    "results",
    "value",
    "values",
    "level",
    "levels",
    "comment",
    "comments",
    "finding",
    "findings",
    "error",
    "rule",
    "rules",
}


def classify_metadata_key(label: str) -> str | None:
    """Return canonical metadata field key if label represents report metadata, else None."""
    norm = normalize_inline_text(label).lower().rstrip(":").strip()
    if not norm:
        return None
    if norm in METADATA_KEY_MAP:
        return METADATA_KEY_MAP[norm]
    words = set(norm.split())
    if words & _NON_METADATA_PHRASE_WORDS:
        return None
    for prefix in METADATA_PREFIX_TOKENS:
        if norm == prefix or norm.startswith(f"{prefix} "):
            return METADATA_KEY_MAP.get(prefix, prefix.replace(" ", "_"))
    return None


def is_metadata_label(label: str) -> bool:
    return classify_metadata_key(label) is not None


def is_section_heading(text: str) -> bool:
    """Detect section headers without falsely rejecting ALL-CAPS parameter names."""
    norm_raw = normalize_inline_text(text)
    stripped = re.sub(r"^\d+(?:\.\d+)?[.)]\s+", "", norm_raw).strip()
    norm = stripped.lower().rstrip(":").strip()
    if not norm:
        return False
    if norm in _SECTION_HEADING_KEYWORDS:
        return True
    if norm in PARAMETER_CANONICAL_ALIASES:
        return False
    if re.match(r"^\d+(?:\.\d+)?[.)]\s+", norm_raw) and ":" not in stripped and not re.search(r"\d", stripped) and len(stripped.split()) <= 9:
        return True
    if norm.startswith(("department of ", "section:", "section -", "part ", "panel:")):
        return True
    if "—" in stripped or " - " in stripped:
        head_part = re.split(r"\s+[—\-]\s+", norm, maxsplit=1)[0].strip()
        if head_part in _SECTION_HEADING_KEYWORDS or head_part in {
            "clinical pathology",
            "endocrinology",
            "renal function & electrolytes",
            "haematology",
            "hematology",
            "biochemistry",
            "microbiology",
        }:
            return True
    if norm.endswith(
        (
            " panel",
            " profile",
            " department",
            " examination",
            " details",
            " information",
            " section",
            " indices",
            " addendum",
            " electrolytes",
            " microscopy",
            " susceptibility",
            " notes",
            " comments",
            " results",
        )
    ) and len(norm.split()) <= 8:
        return True
    return False


def is_likely_allcaps_banner(text: str) -> bool:
    """Detect standalone ALL-CAPS sub-banners (including numbered section titles)."""
    norm = re.sub(r"^\d+(?:\.\d+)?[.)]\s+", "", normalize_inline_text(text)).strip()
    if not norm or norm.lower().rstrip(":") in PARAMETER_CANONICAL_ALIASES:
        return False
    return (
        norm.isupper()
        and len(norm.split()) <= 10
        and not re.search(r"\d", norm)
    )


def is_administrative_noise(text: str) -> bool:
    """Detect signatures, disclaimers, and end-of-report banners."""
    norm = normalize_inline_text(text).lower()
    if not norm:
        return True
    if re.match(r"^[~*\-\s]*end\s+of\b.*\breport\b[~*\-\s.]*$", norm):
        return True
    if re.match(r"^dr\.?\s*[_\.\-\s]*$", norm) or re.match(r"^dr\.?\s*[_\.\-\s]*mbbs", norm) or "mbbs, md" in norm:
        return True
    return any(
        phrase in norm
        for phrase in (
            "electronically signed",
            "electronically verified",
            "authorized signatory",
            "end of report",
            "for clinical correlation",
            "not valid for medico-legal",
            "disclaimer:",
            "computer generated report",
        )
    )


def looks_like_date_or_id_value(value: str) -> bool:
    norm = normalize_inline_text(value)
    if re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}$", norm):
        return True
    if re.match(r"^\d{1,2}[-/]\d{1,2}[-/]\d{2,4}$", norm):
        return True
    if re.match(r"^(?:RPT|LAB|ACC|PAT|SMP|ID)[-_#:]?\d+", norm, re.IGNORECASE):
        return True
    return False


def normalize_parameter_name(raw_name: str) -> str | None:
    """Return canonical parameter name for common abbreviations/variants, preserving unknowns."""
    cleaned = normalize_inline_text(raw_name)
    if not cleaned:
        return None
    lookup = re.sub(r"\s+", " ", cleaned.lower()).strip()
    if lookup in PARAMETER_CANONICAL_ALIASES:
        canonical = PARAMETER_CANONICAL_ALIASES[lookup]
        if canonical.lower() != cleaned.lower():
            return canonical
    # Clean trailing punctuation or extra internal spacing while keeping original words
    stripped = re.sub(r"[:\-–]+$", "", cleaned).strip()
    if stripped != raw_name.strip():
        return stripped
    return None
