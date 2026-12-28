import assert from 'node:assert/strict'
import test from 'node:test'
import {
  getMedicalEducationList,
  isParameterExplanationLocalized,
  isReportExplanationLocalized,
} from './explanationLocalization.js'

function makeExplanation(language, medicalEducation) {
  const hindi = language === 'hi'
  const words = hindi
    ? {
        purpose: 'यह जाँच शरीर के एक महत्वपूर्ण घटक को मापती है।',
        why: 'यह जाँच शरीर की स्थिति समझने में मदद करती है।',
        lower: 'कम परिणाम के कई संभावित कारण हो सकते हैं।',
        higher: 'अधिक परिणाम का अर्थ अकेले तय नहीं होता।',
        cannot: 'एक परिणाम से बीमारी का निदान नहीं होता।',
        simple: 'आपका परिणाम रिपोर्ट की दी गई सीमा के भीतर है।',
        measure: 'यह जाँच शरीर के एक घटक को मापती है।',
        summary: 'आपका परिणाम रिपोर्ट में दी गई सीमा के भीतर है।',
        disclaimer: 'यह जानकारी शैक्षिक है, निदान नहीं।',
      }
    : {
        purpose: 'આ પરીક્ષણ શરીરના એક મહત્વના ઘટકને માપે છે.',
        why: 'આ પરીક્ષણ શરીરની સ્થિતિ સમજવામાં મદદ કરે છે.',
        lower: 'ઓછા પરિણામના ઘણા સંભવિત કારણો હોઈ શકે છે.',
        higher: 'વધુ પરિણામનો અર્થ એકલા નક્કી થતો નથી.',
        cannot: 'એક પરિણામથી રોગનું નિદાન થતું નથી.',
        simple: 'તમારું પરિણામ અહેવાલમાં આપેલી શ્રેણીમાં છે.',
        measure: 'આ પરીક્ષણ શરીરના એક ઘટકને માપે છે.',
        summary: 'તમારું પરિણામ અહેવાલની શ્રેણીમાં છે.',
        disclaimer: 'આ માહિતી શૈક્ષણિક છે, નિદાન નથી.',
      }

  const translation = {
    purpose: words.purpose,
    why_tested: words.why,
    lower_levels: words.lower,
    higher_levels: words.higher,
    possible_lower_associations: medicalEducation.possible_lower_associations.map(
      () => words.lower
    ),
    possible_higher_associations: medicalEducation.possible_higher_associations.map(
      () => words.higher
    ),
    associated_symptoms: medicalEducation.associated_symptoms.map(
      () => words.lower
    ),
    influencing_factors: medicalEducation.influencing_factors.map(
      () => words.why
    ),
    threshold_contexts: medicalEducation.thresholds.map(() => words.lower),
    source_contexts: medicalEducation.sources.map(() => words.why),
    cannot_establish: words.cannot,
  }

  return {
    summary: words.summary,
    disclaimer: words.disclaimer,
    parameters: [
      {
        what_it_measures: words.measure,
        simple_explanation: words.simple,
        personalized_summary: words.summary,
        educational_significance: words.why,
        medical_education: medicalEducation,
        medical_education_translation: translation,
      },
    ],
  }
}

const education = {
  possible_lower_associations: [{ statement: 'possible lower context' }],
  possible_higher_associations: [],
  associated_symptoms: [],
  influencing_factors: ['context'],
  thresholds: [{ label: 'threshold' }],
  sources: [{ title: 'source' }],
}

test('accepts Hindi and Gujarati explanations with complete matching evidence lists', () => {
  for (const language of ['hi', 'gu']) {
    const response = makeExplanation(language, education)
    assert.equal(
      isParameterExplanationLocalized(language, response.parameters[0]),
      true
    )
    assert.equal(isReportExplanationLocalized(language, { explanation: response }), true)
  }
})

test('withholds English or incomplete medical prose for Hindi and Gujarati', () => {
  const english = {
    what_it_measures: 'Measures the reported laboratory analyte.',
    simple_explanation: 'Your result is within the printed range.',
    personalized_summary: 'Your result is within the printed range.',
    medical_education: education,
    medical_education_translation: {},
  }

  assert.equal(isParameterExplanationLocalized('hi', english), false)
  assert.equal(isParameterExplanationLocalized('gu', english), false)

  const incomplete = makeExplanation('hi', education).parameters[0]
  incomplete.medical_education_translation.influencing_factors = []
  assert.equal(isParameterExplanationLocalized('hi', incomplete), false)
})

test('rejects mostly English fields even when a requested-script character is present', () => {
  for (const language of ['hi', 'gu']) {
    const mixed = makeExplanation(language, education).parameters[0]
    mixed.simple_explanation =
      language === 'hi'
        ? 'यह result is within the printed reference range.'
        : 'આ result is within the printed reference range.'
    assert.equal(isParameterExplanationLocalized(language, mixed), false)
  }
})

test('preserves values, units, and intervals without counting them as English prose', () => {
  for (const language of ['hi', 'gu']) {
    const explanation = makeExplanation(language, education).parameters[0]
    explanation.parameter = 'Hemoglobin'
    explanation.result = '13.5'
    explanation.unit = 'g/dL'
    explanation.reference_range = '12.0 - 16.0'
    explanation.simple_explanation =
      language === 'hi'
        ? 'आपका Hemoglobin परिणाम 13.5 g/dL है और यह रिपोर्ट की सीमा 12.0 - 16.0 के भीतर है।'
        : 'તમારું Hemoglobin પરિણામ 13.5 g/dL છે અને તે અહેવાલની શ્રેણી 12.0 - 16.0માં છે.'
    assert.equal(isParameterExplanationLocalized(language, explanation), true)
  }
})

test('English explanations remain available without a translated payload', () => {
  assert.equal(isParameterExplanationLocalized('en', null), true)
  assert.equal(isReportExplanationLocalized('en', null), true)
})

test('English medical education lists use source evidence without a translation payload', () => {
  assert.deepEqual(
    getMedicalEducationList('en', true, null, 'influencing_factors', [
      'Original source factor',
    ]),
    ['Original source factor']
  )
})

test('missing translated medical education lists fail closed without throwing', () => {
  assert.deepEqual(
    getMedicalEducationList('hi', true, null, 'influencing_factors', [
      'Original source factor',
    ]),
    []
  )
  assert.deepEqual(
    getMedicalEducationList('gu', false, {}, 'source_contexts'),
    []
  )
})

test('validates progressive 3-level fields and unit/related prose in Hindi and Gujarati', () => {
  for (const language of ['hi', 'gu']) {
    const exp = makeExplanation(language, education).parameters[0]
    exp.parameter = 'Hemoglobin'
    exp.result = '13.4'
    exp.unit = 'g/dL'
    exp.reference_range = '13.0–17.0'
    exp.xai = { related_parameters: [{ parameter: 'RBC Count' }] }
    exp.unit_explanation =
      language === 'hi'
        ? 'ग्राम प्रति डेसीलीटर (g/dL) खून की सांद्रता मापता है।'
        : 'ગ્રામ પ્રતિ ડેસિલીટર (g/dL) લોહીની સાંદ્રતા માપે છે.'
    exp.level_1_simple =
      language === 'hi'
        ? 'हीमोग्लोबिन ऑक्सीजन पहुंचाने वाले छोटे ट्रक जैसा है।'
        : 'હિમોગ્લોબિન ઓક્સિજન પહોંચાડતી નાની ટ્રક જેવું છે.'
    exp.level_2_report =
      language === 'hi'
        ? 'आपका मान 13.4 g/dL है और RBC Count सामान्य सीमा में है।'
        : 'તમારું મૂલ્ય 13.4 g/dL છે અને RBC Count સામાન્ય શ્રેણીમાં છે.'
    assert.equal(isParameterExplanationLocalized(language, exp), true)

    exp.level_2_report = 'Your value 13.4 g/dL is inside the range.'
    assert.equal(isParameterExplanationLocalized(language, exp), false)
  }
})
