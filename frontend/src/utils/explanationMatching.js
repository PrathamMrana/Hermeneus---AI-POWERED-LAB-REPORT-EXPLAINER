export function normalizeParameterKey(parameter) {
  return typeof parameter === 'string' ? parameter.trim().toLowerCase() : ''
}

export function shouldAutoGenerateFullExplanation({
  language = 'en',
  parameterCount,
  cachedFullExplanation,
  cachedParameterExplanations,
}) {
  return (
    language === 'en' &&
    !cachedFullExplanation &&
    parameterCount <= 20 &&
    Object.keys(cachedParameterExplanations || {}).length === 0
  )
}

export function findParameterExplanation(parameters, parameter) {
  const key = normalizeParameterKey(parameter)
  if (!key || !Array.isArray(parameters)) return null

  const matches = parameters.filter(
    (item) =>
      normalizeParameterKey(item?.parameter) === key &&
      normalizeParameterKey(item?.medical_education?.parameter_key) === key
  )

  return matches.length === 1 ? matches[0] : null
}

export function getSingleParameterExplanation(response, parameter) {
  if (
    response?.scope !== 'single_parameter' ||
    normalizeParameterKey(response.target_parameter) !==
      normalizeParameterKey(parameter)
  ) {
    return null
  }

  return findParameterExplanation(response.explanation?.parameters, parameter)
}
