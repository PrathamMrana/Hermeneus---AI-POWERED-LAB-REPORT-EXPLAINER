const LANGUAGE_SCRIPTS = {
  hi: /[\u0900-\u097f]/,
  gu: /[\u0a80-\u0aff]/,
}

const REQUIRED_MEDICAL_TEXT_FIELDS = [
  'purpose',
  'why_tested',
  'lower_levels',
  'higher_levels',
  'cannot_establish',
]
const ALLOWED_MEDICAL_ABBREVIATIONS =
  /\b(?:CBC|WBC|RBC|MCV|MCHC?|RDW|HCT|PCV|PLT|MPV|PDW|PCT|TLC|eGFR|HbA1c|A1C|TSH|T3|T4|AST|ALT|SGOT|SGPT|ALP|GGT|LDL|HDL|VLDL|CRP|ESR|TIBC|INR|PT|aPTT|PTT|MIC|HPF|NGSP|pH)\b/gi
const PRESERVED_MEASUREMENT_UNITS =
  /(?:g\/dL|g\/L|mg\/dL|mg\/L|ng\/dL|ng\/mL|pg\/mL|[µμu]g\/dL|mmol\/L|mEq\/L|µmol\/L|umol\/L|nmol\/L|pmol\/L|mOsm\/kg|U\/L|IU\/L|[µμu]?IU\/mL|mIU\/L|mL\/min\/1\.73m[2²]|10\^[369]\/(?:µL|μL|uL|L)|10\^12\/L|cells?\/(?:µL|uL)|x10\^?\d+\/L|\/HPF|\b(?:fL|pg|HPF|mm\/hr|sec|bpm|dL|mL|uL|µL)\b|%)/gi

const MEDICAL_TEXT_ARRAY_FIELDS = [
  ['possible_lower_associations', 'possible_lower_associations'],
  ['possible_higher_associations', 'possible_higher_associations'],
  ['associated_symptoms', 'associated_symptoms'],
  ['influencing_factors', 'influencing_factors'],
  ['threshold_contexts', 'thresholds'],
  ['source_contexts', 'sources'],
]

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function hasRequestedScript(text, language, allowedTerms = []) {
  const script = LANGUAGE_SCRIPTS[language]
  if (typeof text !== 'string' || !text.trim() || !script) return false

  let languageText = text
  for (const term of new Set(allowedTerms.filter(Boolean))) {
    languageText = languageText.replace(
      new RegExp(escapeRegExp(term), 'gi'),
      ' '
    )
  }
  languageText = languageText.replace(ALLOWED_MEDICAL_ABBREVIATIONS, ' ')
  languageText = languageText.replace(PRESERVED_MEASUREMENT_UNITS, ' ')
  languageText = languageText.replace(/\b\d+(?:[.,]\d+)*\b/g, ' ')
  const nativeLetters = [...languageText].filter((character) =>
    script.test(character)
  ).length
  const latinLetters = languageText.match(/[A-Za-z]/g)?.length || 0
  return nativeLetters > 0 && nativeLetters / (nativeLetters + latinLetters) >= 0.6
}

export function isParameterExplanationLocalized(language, explanation) {
  if (language === 'en') return true
  if (!LANGUAGE_SCRIPTS[language] || !explanation) return false

  const requiredTextFields = [
    'what_it_measures',
    'simple_explanation',
    'personalized_summary',
  ]
  const relatedTerms = Array.isArray(explanation.xai?.related_parameters)
    ? explanation.xai.related_parameters.flatMap((rp) => [
        rp?.parameter,
        rp?.value,
        rp?.unit,
        rp?.reference_range,
      ])
    : []
  const allowedTerms = [
    explanation.parameter,
    explanation.result,
    explanation.unit,
    explanation.reference_range,
    explanation.source_flag,
    ...relatedTerms,
  ].filter(Boolean)
  if (
    requiredTextFields.some(
      (field) => !hasRequestedScript(explanation[field], language, allowedTerms)
    )
  ) {
    return false
  }

  const optionalTextFields = [
    explanation.educational_significance,
    explanation.what_this_does_not_tell_us,
    explanation.additional_context_note,
    explanation.lower_level_explanation,
    explanation.higher_level_explanation,
    explanation.unit_explanation,
    explanation.level_1_simple,
    explanation.level_2_report,
    explanation.level_3_scientific,
    explanation.related_context_summary,
    ...(explanation.limitations || []),
  ]
  if (
    optionalTextFields.some(
      (text) => text && !hasRequestedScript(text, language, allowedTerms)
    )
  ) {
    return false
  }

  const medicalEducation = explanation.medical_education
  const translation = explanation.medical_education_translation
  if (!medicalEducation || !translation) return false

  if (
    REQUIRED_MEDICAL_TEXT_FIELDS.some(
      (field) => !hasRequestedScript(translation[field], language, allowedTerms)
    )
  ) {
    return false
  }

  return MEDICAL_TEXT_ARRAY_FIELDS.every(([translationField, sourceField]) => {
    const translatedItems = translation[translationField]
    const sourceItems = medicalEducation[sourceField] || []
    return (
      Array.isArray(translatedItems) &&
      translatedItems.length === sourceItems.length &&
      translatedItems.every((text) =>
        hasRequestedScript(text, language, allowedTerms)
      )
    )
  })
}

export function getMedicalEducationList(
  language,
  translationComplete,
  translation,
  field,
  fallback = []
) {
  if (language === 'en') return Array.isArray(fallback) ? fallback : []
  if (!translationComplete || !translation) return []
  const items = translation[field]
  return Array.isArray(items) ? items : []
}

export function isReportExplanationLocalized(language, response) {
  if (language === 'en') return true
  const explanation = response?.explanation
  const allowedTerms = (explanation?.parameters || []).flatMap((parameter) =>
    [
      parameter.parameter,
      parameter.result,
      parameter.unit,
      parameter.reference_range,
      parameter.source_flag,
    ].filter(Boolean)
  )
  if (
    !explanation ||
    !Array.isArray(explanation.parameters) ||
    !hasRequestedScript(explanation.summary, language, allowedTerms) ||
    !hasRequestedScript(explanation.disclaimer, language)
  ) {
    return false
  }
  return explanation.parameters.every((parameter) =>
    isParameterExplanationLocalized(language, parameter)
  )
}
