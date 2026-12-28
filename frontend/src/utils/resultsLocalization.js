const ENGLISH = {
  navOverview: 'Overview',
  navDashboard: 'Dashboard',
  navReports: 'My Reports',
  navSettings: 'Settings',
  resultsLayout: 'Results Layout',
  navUpload: 'Upload Report',
  navSignIn: 'Sign In',
  navSignOut: 'Sign Out',
  navGetStarted: 'Get Started',
  docxOnly: 'PDF · DOCX · DOC · TXT · RTF · ODT',
  footerDescription: 'Making laboratory information easier to understand through structured information and plain-language explanations.',
  footerNavigation: 'Navigation',
  footerScope: 'Scope',
  educationalExplanations: 'Educational explanations',
  noDiagnosis: 'No diagnosis',
  noTreatment: 'No treatment recommendations',
  academicDisclaimer: 'Academic Project · Informational Use Only · Not a Diagnostic Device',
  supportedFormat: 'Supported formats: PDF, DOCX, DOC, ODT, RTF, TXT',
  backToReports: 'Back to My Reports',
  uploadAnother: 'Upload Another Report',
  report: 'Laboratory Report',
  reportPreview: 'Laboratory Report Preview',
  reportTypeLab: 'Laboratory Parameters',
  reportTypeMicrobiology: 'Microbiology · Culture & Sensitivity',
  reportTypeNarrative: 'Clinical Narrative Report',
  reportTypeMixed: 'Mixed Laboratory Report',
  reportTypeUnstructured: 'Unstructured / Empty Report',
  extractionCompleted: 'Extraction Completed',
  extractionCompletedNotices: 'Extraction Completed · Notices',
  layoutPreview: 'Layout Preview',
  explanationLanguage: 'Explanation language',
  sampleReport: 'Sample report template',
  reportOverview: 'Report Overview',
  loadingStoredReport: 'Loading saved report',
  fetchingReport: 'Fetching your report results securely…',
  unableLoadReport: 'Unable to load report',
  reportRequestFailed: 'The saved report could not be fetched from the server.',
  reportRequestUnavailable: 'The server is unavailable. Check the connection and try again.',
  uploadReport: 'Upload a report',
  parameters: 'Parameters',
  sensitivityEntries: 'Sensitivity Entries',
  microbiologyEntries: 'microbiology entries',
  complete: 'Complete',
  valueUnitInterval: 'Value, unit & interval present',
  partial: 'Partial',
  missingUnitRangeValue: 'Missing unit, range, or value',
  ambiguousFailed: 'Ambiguous / Failed',
  highlightedFindings: 'Highlighted Findings',
  conflictingFailedItems: 'Conflicting or failed items',
  sourceFlagsRangeDeviations: 'Source flags + range deviations',
  explainableOverview: 'Report overview',
  deterministicEvidence: 'Report evidence',
  regenerateAI: 'Regenerate explanation',
  withinRange: 'Within range',
  belowRange: 'Below range',
  aboveRange: 'Above range',
  noPrintedInterval: 'No printed interval',
  blankValues: 'Blank values',
  qualitative: 'Qualitative',
  flagConflicts: 'Flag conflicts',
  flagsVsIntervals: 'Report flags and range comparison',
  sourceFlagCount: 'had a flag printed by the laboratory',
  outsideWithoutFlag: 'were outside the printed range without a lab flag',
  highlightsNotSeverity: 'A highlighted result does not indicate clinical severity.',
  relatedPanelGroups: 'Related test groups',
  individualParametersBelow: 'Individual test results are listed below.',
  scopeLimits: 'What this report cannot establish:',
  scopeLimitDetails: 'A report alone cannot diagnose conditions or recommend treatment.',
  reportContainsSummary: '{total} laboratory parameters: {complete} complete, {partial} incomplete.',
  overviewRuleSummary: 'Counts use the extracted values and laboratory ranges printed in this report.',
  parameterGroupLabels: {
    'Red Blood Cell & Hemoglobin Indices': 'Red Blood Cell & Hemoglobin Indices',
    'White Blood Cell & Differential': 'White Blood Cell & Differential',
    'Platelet Indices': 'Platelet Indices',
    'Coagulation Profile': 'Coagulation Profile',
    'Iron Studies': 'Iron Studies',
    'Inflammation Markers': 'Inflammation Markers',
    'Vitamins & Micronutrients': 'Vitamins & Micronutrients',
    'Liver Function & Proteins': 'Liver Function & Proteins',
    'Renal & Electrolytes': 'Renal & Electrolytes',
    'Glucose & Metabolic Markers': 'Glucose & Metabolic Markers',
    'Thyroid Panel': 'Thyroid Panel',
    'Urinalysis & Microscopy': 'Urinalysis & Microscopy',
  },
  overviewGenerated: 'How this summary was created',
  plainLanguageSummary: 'Plain-language summary',
  cached: 'Cached',
  live: 'Live',
  generatedLocally: 'Generated locally without external AI',
  localFallback: 'Local fallback',
  enrichingSummary: 'Preparing the report summary…',
  deterministicReady: 'Report values and range comparisons are ready; explanations load as you select results.',
  generateSummary: 'Generate report summary',
  generationFailed: 'Explanation could not be generated; report comparisons are still available.',
  retry: 'Try again',
  extractionNotices: 'Extraction and validation notices',
  hideDetails: 'Hide details',
  reviewNotices: 'Review notices',
  keyFindings: 'Highlighted results',
  highlightedFromReport: 'Highlighted using the laboratory’s flags or the range printed on the report.',
  zeroHighlighted: 'No highlighted results',
  noAbnormalFlags: 'No lab flags or values outside the printed interval were detected.',
  highlighted: 'highlighted',
  flaggedInReport: 'Flagged in report',
  needsContext: 'Needs more context',
  printedRef: 'Report range',
  sourcePrintedFlag: 'Flag printed by lab',
  intervalComparison: 'Compared with report range',
  laboratoryResults: 'Laboratory results',
  selectRow: 'Select a result to see its range and plain-language explanation.',
  searchParameters: 'Search test, result, or flag…',
  filterResults: 'Filter laboratory results',
  all: 'All',
  abnormal: 'Outside range / flagged',
  partialFilter: 'Incomplete',
  noMatches: 'No results match this search or filter.',
  resetFilters: 'Reset filters',
  noStructuredRows: 'No structured laboratory results were detected.',
  seeAdditionalInfo: 'Check the additional report information below.',
  observed: 'Result',
  unit: 'Unit',
  labRange: 'Lab range',
  flag: 'Flag',
  extractionStatus: 'Report data',
  templatePreview: 'Template preview',
  templatePreviewDescription: 'Preview of structured laboratory result rows.',
  noStructuredParameters: 'No structured laboratory results were detected in this DOCX file.',
  ambiguousStatus: 'Ambiguous',
  failedStatus: 'Failed',
  withinLabRange: 'Within lab range',
  outsideLabRange: 'Outside lab range',
  rangeNotListed: 'Range not listed',
  outOfRange: 'Outside range',
  outOfPrintedRange: 'Outside the printed range',
  cultureSensitivity: 'Culture and antibiotic sensitivity',
  organism: 'Organism',
  specimen: 'Sample',
  susceptibilityNote: 'Antibiotic sensitivity results are shown separately from numeric lab ranges.',
  reportedEntries: 'reported',
  blankEntries: 'blank',
  antibiotic: 'Antibiotic',
  reportedSensitivity: 'Reported sensitivity',
  method: 'Method',
  sourceLocation: 'Report location',
  sourceLocationTerms: {
    table: 'Table',
    nestedTable: 'Nested table',
    textBoxTable: 'Text box table',
    section: 'Section',
    paragraph: 'Paragraph',
    row: 'Row',
    textBox: 'Text box',
  },
  sensitivity: 'Sensitivity',
  mic: 'MIC',
  blankInReport: 'Blank in report',
  additionalInformation: 'Additional report information',
  supportingDetails: 'Supporting notes, report details, extraction notices, and original text.',
  narrativeFindings: 'Notes and microbiology findings',
  countLabels: {
    entries: { one: 'entry', other: 'entries' },
    fields: { one: 'field', other: 'fields' },
    notices: { one: 'notice', other: 'notices' },
  },
  clinicalComments: 'Clinical comments, culture notes, and report statements',
  reported: 'Reported',
  source: 'Source',
  confidence: 'Confidence',
  confidenceLevels: {
    high: 'High',
    medium: 'Medium',
    low: 'Low',
    unknown: 'Unknown',
  },
  templateText: 'Template text',
  heading: 'Heading',
  placeholder: 'Placeholder',
  metadata: 'Report details',
  metadataSubtitle: 'Patient, sample, and administrative information',
  extractionWarnings: 'Extraction and validation warnings',
  parsingAlerts: 'Document reading and completeness alerts',
  originalText: 'Original extracted report text',
  preservedText: 'Text read from the document; shown without changes',
  resultExplanation: 'Result explanation',
  previewExplanation: 'Explanation preview',
  noParameterSelected: 'No result selected',
  noRowsDetected: 'No structured laboratory results were found. Expand the additional report information to inspect extracted text or microbiology results.',
  finding: 'Finding',
  standardizedAs: 'Recognized as',
  observedValue: 'Your report’s result',
  labFlag: 'Lab flag',
  printedInterval: 'Range printed on report',
  completeness: 'Information available',
  referenceGaugeUnavailable: 'Range indicator unavailable',
  noNumericBounds: 'No numeric limits in the report.',
  intervalGaugeUnavailable: 'The result is an interval; a single-point gauge is not shown.',
  printedRange: 'Report range',
  lower: 'Lower',
  higher: 'Higher',
  plainMeaning: 'In plain language',
  whatMeasures: 'What this test measures',
  whyTested: 'Why this test is done',
  testContext: 'About this test',
  testSpecimen: 'Specimen context',
  specimenContextLabels: {
    blood: 'Blood',
    urine: 'Urine',
    other: 'Other',
    unknown: 'Unknown',
  },
  loadingEducation: 'Preparing evidence-based educational context…',
  personalizedSummary: 'Your result',
  level1Heading: 'Level 1 · Explain Like I’m Five',
  level2Heading: 'Level 2 · Understand My Actual Report',
  level3Heading: 'Level 3 · Deep Scientific Understanding',
  unitExplainedLabel: 'What this unit measures',
  connectedResultsLabel: 'How related results connect',
  physiologyMechanismLabel: 'Biology & physiological mechanism',
  learnMore: 'More about this test',
  lowerLevels: 'What lower results can mean',
  higherLevels: 'What higher results can mean',
  possibleLowerAssociations: 'Possible associations with lower results',
  possibleHigherAssociations: 'Possible associations with higher results',
  symptoms: 'Symptoms sometimes associated',
  factors: 'Factors that can affect interpretation',
  thresholds: 'Published medical thresholds (not the lab range)',
  possibleMeanings: 'Possible meanings, limits, and sources',
  cannotEstablish: 'What this result cannot tell us',
  sourceUnavailable: 'Parameter-specific medical evidence could not be verified. No causes or thresholds are supplied.',
  parameterEvidenceMismatch: 'The explanation evidence does not match the selected result. Medical evidence has been withheld; try again or refresh the report.',
  evidenceVerified: 'Source evidence verified',
  evidencePartial: 'Some evidence verified',
  evidenceNotVerified: 'Evidence not verified',
  translationUnavailable: 'This explanation could not be verified in the selected language. Medical prose is hidden rather than shown in English; report values, units, and source citations are preserved.',
  verifiedSources: 'Medical sources',
  thresholdTypeLabels: {
    reference_interval: 'Laboratory reference interval',
    diagnostic_criterion: 'Diagnostic criterion',
    screening_threshold: 'Screening threshold',
    severity_category: 'Severity category',
    risk_threshold: 'Risk threshold',
    treatment_target: 'Treatment target',
    other: 'Other published threshold',
  },
  sourceSection: 'Relevant section',
  population: 'Population and context',
  updated: 'Updated',
  notDiagnosis: 'Possible associations are not a diagnosis or proof of cause.',
  technicalEvidence: 'Technical details and report evidence',
  xaiReason: 'How the result was compared',
  deterministicMath: 'Rule-based calculation',
  lowerLimit: 'Lower limit',
  upperLimit: 'Upper limit',
  difference: 'Difference',
  deviation: 'Difference from limit',
  boundaryMargin: 'Boundary margin',
  boundaryMarginWithin: 'Within printed limit',
  marginWord: 'margin',
  boundaryMarginTemplates: {
    upper_threshold: '{margin} below {limit}',
    lower_threshold: '{margin} above {limit}',
  },
  calculation: 'Calculation',
  evidenceSupporting: 'Facts used from your report',
  limitations: 'Limits and uncertainty',
  reasoningTrace: 'How the comparison was made',
  ruleApplied: 'Comparison rule',
  inputs: 'Report values used',
  math: 'Calculation steps',
  outcome: 'Comparison outcome',
  originalSourceText: 'Show original report text',
  hideSourceText: 'Hide original report text',
  relatedParameters: 'Other results in this report',
  alongside: 'Shown alongside this test for context; statistical correlation is not assumed.',
  sourceFlagConflict: 'Lab flag differs from range comparison',
  flagConflictBody: 'The lab printed a flag that differs from the numeric comparison. Both are shown.',
  educationalFallback: 'Using evidence-based local explanation',
  retryExplanation: 'Try explanation again',
  medicalDisclaimerTitle: 'For information only — not medical advice',
  medicalDisclaimerBody: 'Hermeneus explains laboratory terms and reported results in plain language. It does not diagnose conditions or recommend medicines or treatment. Review your report with a qualified healthcare professional.',
  resultsFooter: 'Comparisons use the values and lab range printed in your report. Educational information only—not a diagnosis or treatment advice.',
}

const HINDI = {
  navOverview: 'अवलोकन',
  navDashboard: 'डैशबोर्ड',
  navReports: 'मेरी रिपोर्टें',
  navSettings: 'सेटिंग्स',
  resultsLayout: 'परिणाम का पृष्ठ',
  navUpload: 'रिपोर्ट अपलोड करें',
  navSignIn: 'साइन इन',
  navSignOut: 'साइन आउट',
  navGetStarted: 'शुरू करें',
  docxOnly: 'PDF · DOCX · DOC · TXT · RTF · ODT',
  footerDescription: 'लैब की जानकारी और सरल व्याख्याओं को समझना आसान बनाना।',
  footerNavigation: 'नेविगेशन',
  footerScope: 'सीमा',
  educationalExplanations: 'शैक्षिक व्याख्याएँ',
  noDiagnosis: 'निदान नहीं',
  noTreatment: 'इलाज की सलाह नहीं',
  academicDisclaimer: 'शैक्षणिक परियोजना · केवल जानकारी के लिए · निदान उपकरण नहीं',
  supportedFormat: 'समर्थित फ़ॉर्मेट: PDF, DOCX, DOC, ODT, RTF, TXT',
  backToReports: 'मेरी रिपोर्टों पर वापस जाएँ',
  uploadAnother: 'एक और रिपोर्ट अपलोड करें',
  report: 'लैब रिपोर्ट',
  reportPreview: 'लैब रिपोर्ट का पूर्वावलोकन',
  reportTypeLab: 'लैब जाँचें',
  reportTypeMicrobiology: 'सूक्ष्मजीव-जाँच · कल्चर और संवेदनशीलता',
  reportTypeNarrative: 'चिकित्सकीय विवरण वाली रिपोर्ट',
  reportTypeMixed: 'मिश्रित लैब रिपोर्ट',
  reportTypeUnstructured: 'अव्यवस्थित / खाली रिपोर्ट',
  extractionCompleted: 'रिपोर्ट पढ़ना पूरा हुआ',
  extractionCompletedNotices: 'रिपोर्ट पढ़ना पूरा हुआ · सूचनाएँ',
  layoutPreview: 'लेआउट पूर्वावलोकन',
  explanationLanguage: 'व्याख्या की भाषा',
  sampleReport: 'नमूना रिपोर्ट',
  reportOverview: 'रिपोर्ट का सार',
  loadingStoredReport: 'सहेजी गई रिपोर्ट खुल रही है',
  fetchingReport: 'आपके रिपोर्ट परिणाम सुरक्षित रूप से लाए जा रहे हैं…',
  unableLoadReport: 'रिपोर्ट नहीं खुल सकी',
  reportRequestFailed: 'सहेजी गई रिपोर्ट सर्वर से प्राप्त नहीं हो सकी।',
  reportRequestUnavailable: 'सर्वर उपलब्ध नहीं है। कनेक्शन जाँचें और फिर कोशिश करें।',
  uploadReport: 'रिपोर्ट अपलोड करें',
  parameters: 'जाँचें',
  sensitivityEntries: 'संवेदनशीलता के परिणाम',
  microbiologyEntries: 'सूक्ष्मजीव-जाँच परिणाम',
  complete: 'पूरा',
  valueUnitInterval: 'परिणाम, इकाई और लैब सीमा मौजूद',
  partial: 'अधूरा',
  missingUnitRangeValue: 'इकाई, सीमा या परिणाम मौजूद नहीं',
  ambiguousFailed: 'अस्पष्ट / पढ़ा नहीं गया',
  highlightedFindings: 'ध्यान देने योग्य परिणाम',
  conflictingFailedItems: 'अस्पष्ट या पढ़े न जा सके परिणाम',
  sourceFlagsRangeDeviations: 'लैब के निशान और सीमा से तुलना',
  explainableOverview: 'रिपोर्ट का सार',
  deterministicEvidence: 'रिपोर्ट के तथ्य',
  regenerateAI: 'व्याख्या फिर बनाएँ',
  withinRange: 'सीमा के भीतर',
  belowRange: 'सीमा से कम',
  aboveRange: 'सीमा से अधिक',
  noPrintedInterval: 'रिपोर्ट में सीमा नहीं',
  blankValues: 'खाली परिणाम',
  qualitative: 'गुणात्मक',
  flagConflicts: 'निशान में अंतर',
  flagsVsIntervals: 'लैब के निशान और सीमा की तुलना',
  sourceFlagCount: 'पर लैब ने निशान लगाया',
  outsideWithoutFlag: 'रिपोर्ट की सीमा से बाहर थे, पर लैब ने निशान नहीं लगाया',
  highlightsNotSeverity: 'ध्यान देने योग्य दिखना बीमारी की गंभीरता नहीं बताता।',
  relatedPanelGroups: 'संबंधित जाँच समूह',
  individualParametersBelow: 'हर जाँच का परिणाम नीचे दिया गया है।',
  scopeLimits: 'यह रिपोर्ट क्या साबित नहीं कर सकती:',
  scopeLimitDetails: 'केवल रिपोर्ट से बीमारी का निदान या इलाज की सलाह नहीं दी जा सकती।',
  reportContainsSummary: 'रिपोर्ट में कुल जाँचें: {total}; पूरी: {complete}, अधूरी: {partial}।',
  overviewRuleSummary: 'गिनती इस रिपोर्ट से निकाले गए परिणामों और उसमें छपी लैब सीमाओं पर आधारित है।',
  parameterGroupLabels: {
    'Red Blood Cell & Hemoglobin Indices': 'लाल रक्त कोशिका और हीमोग्लोबिन सूचक',
    'White Blood Cell & Differential': 'श्वेत रक्त कोशिका और विभेदक गणना',
    'Platelet Indices': 'प्लेटलेट सूचक',
    'Coagulation Profile': 'रक्त जमाव प्रोफ़ाइल',
    'Iron Studies': 'आयरन अध्ययन',
    'Inflammation Markers': 'सूजन संकेतक',
    'Vitamins & Micronutrients': 'विटामिन और सूक्ष्म पोषक तत्व',
    'Liver Function & Proteins': 'यकृत कार्य और प्रोटीन',
    'Renal & Electrolytes': 'गुर्दे के कार्य और इलेक्ट्रोलाइट',
    'Glucose & Metabolic Markers': 'ग्लूकोज़ और चयापचय संकेतक',
    'Thyroid Panel': 'थायरॉइड पैनल',
    'Urinalysis & Microscopy': 'मूत्र परीक्षण और सूक्ष्मदर्शी जाँच',
  },
  overviewGenerated: 'यह सार कैसे बनाया गया',
  plainLanguageSummary: 'सरल भाषा में सार',
  cached: 'कैश में उपलब्ध',
  live: 'नई',
  generatedLocally: 'बाहरी AI के बिना स्थानीय रूप से बनाया गया',
  localFallback: 'स्थानीय वैकल्पिक व्याख्या',
  enrichingSummary: 'रिपोर्ट का सार तैयार हो रहा है…',
  deterministicReady: 'रिपोर्ट के परिणाम और लैब सीमाओं से तुलना तैयार है; परिणाम चुनने पर व्याख्या दिखेगी।',
  generateSummary: 'रिपोर्ट का सार बनाएँ',
  generationFailed: 'व्याख्या नहीं बन सकी; रिपोर्ट के परिणामों की तुलना उपलब्ध है।',
  retry: 'फिर कोशिश करें',
  extractionNotices: 'रिपोर्ट पढ़ने और जाँचने की सूचनाएँ',
  hideDetails: 'विवरण छिपाएँ',
  reviewNotices: 'सूचनाएँ देखें',
  keyFindings: 'ध्यान देने योग्य परिणाम',
  highlightedFromReport: 'रिपोर्ट पर लैब के निशान या छपी सीमा से तुलना के आधार पर दिखाए गए परिणाम।',
  zeroHighlighted: 'कोई परिणाम चिह्नित नहीं',
  noAbnormalFlags: 'लैब का कोई निशान या छपी सीमा से बाहर परिणाम नहीं मिला।',
  highlighted: 'चिह्नित',
  flaggedInReport: 'रिपोर्ट में निशान लगा',
  needsContext: 'अधिक संदर्भ आवश्यक',
  printedRef: 'रिपोर्ट की सीमा',
  sourcePrintedFlag: 'लैब ने निशान लगाया',
  intervalComparison: 'रिपोर्ट की सीमा से तुलना',
  laboratoryResults: 'लैब के परिणाम',
  selectRow: 'सीमा और सरल व्याख्या देखने के लिए कोई परिणाम चुनें।',
  searchParameters: 'जाँच, परिणाम या निशान खोजें…',
  filterResults: 'लैब के परिणाम छाँटें',
  all: 'सभी',
  abnormal: 'सीमा से बाहर / निशान लगा',
  partialFilter: 'अधूरी जानकारी',
  noMatches: 'इस खोज या छँटाई से कोई परिणाम नहीं मिला।',
  resetFilters: 'छँटाई हटाएँ',
  noStructuredRows: 'कोई व्यवस्थित लैब परिणाम नहीं मिला।',
  seeAdditionalInfo: 'नीचे रिपोर्ट की अतिरिक्त जानकारी देखें।',
  observed: 'परिणाम',
  unit: 'इकाई',
  labRange: 'लैब सीमा',
  flag: 'निशान',
  extractionStatus: 'रिपोर्ट की जानकारी',
  templatePreview: 'नमूना पूर्वावलोकन',
  templatePreviewDescription: 'व्यवस्थित लैब परिणामों का पूर्वावलोकन।',
  noStructuredParameters: 'इस DOCX फ़ाइल में कोई व्यवस्थित लैब परिणाम नहीं मिला।',
  ambiguousStatus: 'अस्पष्ट',
  failedStatus: 'पढ़ा नहीं गया',
  withinLabRange: 'लैब सीमा के भीतर',
  outsideLabRange: 'लैब सीमा से बाहर',
  rangeNotListed: 'सीमा दर्ज नहीं',
  outOfRange: 'सीमा से बाहर',
  outOfPrintedRange: 'रिपोर्ट की छपी सीमा से बाहर',
  cultureSensitivity: 'कल्चर और एंटीबायोटिक संवेदनशीलता',
  organism: 'जीवाणु',
  specimen: 'नमूना',
  susceptibilityNote: 'एंटीबायोटिक संवेदनशीलता के परिणाम संख्यात्मक लैब सीमाओं से अलग दिखाए गए हैं।',
  reportedEntries: 'दर्ज',
  blankEntries: 'खाली',
  antibiotic: 'एंटीबायोटिक',
  reportedSensitivity: 'दर्ज संवेदनशीलता',
  method: 'तरीका',
  sourceLocation: 'रिपोर्ट में स्थान',
  sourceLocationTerms: {
    table: 'तालिका',
    nestedTable: 'नेस्टेड तालिका',
    textBoxTable: 'टेक्स्ट बॉक्स तालिका',
    section: 'खंड',
    paragraph: 'अनुच्छेद',
    row: 'पंक्ति',
    textBox: 'टेक्स्ट बॉक्स',
  },
  sensitivity: 'संवेदनशीलता',
  mic: 'MIC',
  blankInReport: 'रिपोर्ट में खाली',
  additionalInformation: 'रिपोर्ट की अतिरिक्त जानकारी',
  supportingDetails: 'सहायक टिप्पणियाँ, रिपोर्ट विवरण, पढ़ने की सूचनाएँ और मूल पाठ।',
  narrativeFindings: 'टिप्पणियाँ और सूक्ष्मजीव-जाँच के परिणाम',
  countLabels: {
    entries: { one: 'प्रविष्टि', other: 'प्रविष्टियाँ' },
    fields: { one: 'फ़ील्ड', other: 'फ़ील्ड' },
    notices: { one: 'सूचना', other: 'सूचनाएँ' },
  },
  clinicalComments: 'चिकित्सकीय टिप्पणियाँ, कल्चर नोट और रिपोर्ट कथन',
  reported: 'दर्ज',
  source: 'स्रोत',
  confidence: 'विश्वसनीयता',
  confidenceLevels: {
    high: 'उच्च',
    medium: 'मध्यम',
    low: 'कम',
    unknown: 'अज्ञात',
  },
  templateText: 'नमूना पाठ',
  heading: 'शीर्षक',
  placeholder: 'खाली स्थान',
  metadata: 'रिपोर्ट विवरण',
  metadataSubtitle: 'मरीज़, नमूने और प्रशासनिक जानकारी',
  extractionWarnings: 'रिपोर्ट पढ़ने और जाँचने की चेतावनियाँ',
  parsingAlerts: 'दस्तावेज़ पढ़ने और जानकारी पूरी होने की चेतावनियाँ',
  originalText: 'दस्तावेज़ से पढ़ा गया मूल पाठ',
  preservedText: 'दस्तावेज़ से पढ़ा पाठ; बिना बदलाव दिखाया गया',
  resultExplanation: 'परिणाम की व्याख्या',
  previewExplanation: 'व्याख्या का पूर्वावलोकन',
  noParameterSelected: 'कोई परिणाम नहीं चुना गया',
  noRowsDetected: 'कोई व्यवस्थित लैब परिणाम नहीं मिला। पढ़े गए पाठ या सूक्ष्मजीव-जाँच देखने के लिए रिपोर्ट की अतिरिक्त जानकारी खोलें।',
  finding: 'निष्कर्ष',
  standardizedAs: 'पहचाना गया नाम',
  observedValue: 'रिपोर्ट में आपका परिणाम',
  labFlag: 'लैब का निशान',
  printedInterval: 'रिपोर्ट पर छपी सीमा',
  completeness: 'उपलब्ध जानकारी',
  referenceGaugeUnavailable: 'सीमा संकेतक उपलब्ध नहीं',
  noNumericBounds: 'रिपोर्ट में संख्यात्मक सीमा नहीं है।',
  intervalGaugeUnavailable: 'परिणाम एक अंतराल है; एकल-बिंदु संकेतक नहीं दिखाया गया है।',
  printedRange: 'रिपोर्ट की सीमा',
  lower: 'कम',
  higher: 'अधिक',
  plainMeaning: 'सरल भाषा में',
  whatMeasures: 'यह जाँच क्या मापती है',
  whyTested: 'यह जाँच क्यों की जाती है',
  testContext: 'इस जाँच के बारे में',
  testSpecimen: 'नमूने का प्रकार',
  specimenContextLabels: {
    blood: 'रक्त',
    urine: 'मूत्र',
    other: 'अन्य',
    unknown: 'अज्ञात',
  },
  loadingEducation: 'साक्ष्य-आधारित जानकारी तैयार हो रही है…',
  personalizedSummary: 'आपका परिणाम',
  level1Heading: 'स्तर 1 · बिल्कुल सरल भाषा में',
  level2Heading: 'स्तर 2 · आपकी रिपोर्ट का सटीक अर्थ',
  level3Heading: 'स्तर 3 · गहन वैज्ञानिक और जैविक समझ',
  unitExplainedLabel: 'इस इकाई का अर्थ',
  connectedResultsLabel: 'रिपोर्ट के अन्य संबंधित परिणाम',
  physiologyMechanismLabel: 'शरीर में जैविक प्रक्रिया और बदलाव',
  learnMore: 'इस जाँच के बारे में और जानें',
  lowerLevels: 'कम परिणाम का क्या अर्थ हो सकता है',
  higherLevels: 'अधिक परिणाम का क्या अर्थ हो सकता है',
  possibleLowerAssociations: 'कम परिणाम से संभावित संबंध',
  possibleHigherAssociations: 'अधिक परिणाम से संभावित संबंध',
  symptoms: 'कभी-कभी जुड़े लक्षण',
  factors: 'अर्थ समझने को प्रभावित करने वाले कारक',
  thresholds: 'प्रकाशित चिकित्सकीय सीमाएँ (लैब सीमा नहीं)',
  possibleMeanings: 'संभावित अर्थ, सीमाएँ और स्रोत',
  cannotEstablish: 'यह परिणाम क्या नहीं बता सकता',
  sourceUnavailable: 'इस जाँच के लिए चिकित्सकीय साक्ष्य सत्यापित नहीं हो सका। इसलिए कोई कारण या सीमा नहीं दी गई है।',
  parameterEvidenceMismatch: 'व्याख्या का साक्ष्य चुने गए परिणाम से मेल नहीं खाता। चिकित्सकीय साक्ष्य छिपा दिया गया है; फिर से कोशिश करें या रिपोर्ट रीफ़्रेश करें।',
  evidenceVerified: 'स्रोत साक्ष्य सत्यापित',
  evidencePartial: 'कुछ साक्ष्य सत्यापित',
  evidenceNotVerified: 'साक्ष्य सत्यापित नहीं',
  translationUnavailable: 'चुनी हुई भाषा में इस व्याख्या का अनुवाद सत्यापित नहीं हो सका। अंग्रेज़ी चिकित्सकीय पाठ दिखाने के बजाय उसे छिपाया गया है; रिपोर्ट के मान, इकाइयाँ और स्रोत संदर्भ सुरक्षित हैं।',
  verifiedSources: 'चिकित्सकीय स्रोत',
  thresholdTypeLabels: {
    reference_interval: 'लैब की संदर्भ सीमा',
    diagnostic_criterion: 'निदान का मानदंड',
    screening_threshold: 'स्क्रीनिंग सीमा',
    severity_category: 'गंभीरता की श्रेणी',
    risk_threshold: 'जोखिम सीमा',
    treatment_target: 'उपचार का लक्ष्य',
    other: 'अन्य प्रकाशित सीमा',
  },
  sourceSection: 'संबंधित भाग',
  population: 'किसके लिए और संदर्भ',
  updated: 'अपडेट',
  notDiagnosis: 'संभावित संबंध निदान नहीं हैं और कारण साबित नहीं करते।',
  technicalEvidence: 'तकनीकी विवरण और रिपोर्ट के तथ्य',
  xaiReason: 'परिणाम की तुलना कैसे हुई',
  deterministicMath: 'नियम-आधारित गणना',
  lowerLimit: 'निचली सीमा',
  upperLimit: 'ऊपरी सीमा',
  difference: 'अंतर',
  deviation: 'सीमा से अंतर',
  boundaryMargin: 'सीमा से सुरक्षा अंतर',
  boundaryMarginWithin: 'छपी सीमा के भीतर',
  marginWord: 'अंतर',
  boundaryMarginTemplates: {
    upper_threshold: '{limit} से {margin} कम',
    lower_threshold: '{limit} से {margin} अधिक',
  },
  calculation: 'गणना',
  evidenceSupporting: 'रिपोर्ट से उपयोग किए गए तथ्य',
  limitations: 'सीमाएँ और अनिश्चितता',
  reasoningTrace: 'तुलना कैसे की गई',
  ruleApplied: 'तुलना का नियम',
  inputs: 'उपयोग किए गए रिपोर्ट मान',
  math: 'गणना के चरण',
  outcome: 'तुलना का नतीजा',
  originalSourceText: 'रिपोर्ट का मूल पाठ दिखाएँ',
  hideSourceText: 'रिपोर्ट का मूल पाठ छिपाएँ',
  relatedParameters: 'रिपोर्ट के अन्य परिणाम',
  alongside: 'संदर्भ के लिए साथ दिखाया गया है; सांख्यिकीय संबंध नहीं माना गया है।',
  sourceFlagConflict: 'लैब का निशान और सीमा की तुलना अलग है',
  flagConflictBody: 'लैब का छपा निशान संख्यात्मक तुलना से अलग है। दोनों जानकारी सुरक्षित रखी गई है।',
  educationalFallback: 'साक्ष्य-आधारित स्थानीय व्याख्या',
  retryExplanation: 'व्याख्या फिर से आज़माएँ',
  medicalDisclaimerTitle: 'केवल जानकारी के लिए — चिकित्सकीय सलाह नहीं',
  medicalDisclaimerBody: 'Hermeneus लैब के शब्दों और रिपोर्ट किए गए परिणामों को सरल भाषा में समझाता है। यह बीमारी का निदान नहीं करता और दवा या इलाज की सलाह नहीं देता। अपनी रिपोर्ट किसी योग्य स्वास्थ्यकर्मी के साथ देखें।',
  resultsFooter: 'तुलना आपकी रिपोर्ट में दिए गए परिणाम और लैब सीमा से की जाती है। यह केवल जानकारी है—निदान या इलाज की सलाह नहीं।',
}

const GUJARATI = {
  navOverview: 'ઝાંખી',
  navDashboard: 'ડેશબોર્ડ',
  navReports: 'મારા અહેવાલો',
  navSettings: 'સેટિંગ્સ',
  resultsLayout: 'પરિણામોનું પાનું',
  navUpload: 'અહેવાલ અપલોડ કરો',
  navSignIn: 'સાઇન ઇન',
  navSignOut: 'સાઇન આઉટ',
  navGetStarted: 'શરૂ કરો',
  docxOnly: 'PDF · DOCX · DOC · TXT · RTF · ODT',
  footerDescription: 'લેબોરેટરી માહિતી અને સરળ સમજૂતી સમજવામાં સરળતા લાવવી.',
  footerNavigation: 'નેવિગેશન',
  footerScope: 'વ્યાપ',
  educationalExplanations: 'શૈક્ષણિક સમજૂતીઓ',
  noDiagnosis: 'નિદાન નહીં',
  noTreatment: 'સારવારની ભલામણ નહીં',
  academicDisclaimer: 'શૈક્ષણિક પ્રોજેક્ટ · માત્ર માહિતી માટે · નિદાન સાધન નથી',
  supportedFormat: 'સમર્થિત ફોર્મેટ: PDF, DOCX, DOC, ODT, RTF, TXT',
  backToReports: 'મારા અહેવાલો પર પાછા જાઓ',
  uploadAnother: 'બીજો અહેવાલ અપલોડ કરો',
  report: 'લેબોરેટરી અહેવાલ',
  reportPreview: 'લેબોરેટરી અહેવાલની ઝાંખી',
  reportTypeLab: 'લેબોરેટરી પરીક્ષણો',
  reportTypeMicrobiology: 'સૂક્ષ્મજીવવિજ્ઞાન · કલ્ચર અને સંવેદનશીલતા',
  reportTypeNarrative: 'તબીબી વર્ણનવાળો અહેવાલ',
  reportTypeMixed: 'મિશ્ર લેબોરેટરી અહેવાલ',
  reportTypeUnstructured: 'અવ્યવસ્થિત / ખાલી અહેવાલ',
  extractionCompleted: 'અહેવાલ વાંચન પૂર્ણ',
  extractionCompletedNotices: 'અહેવાલ વાંચન પૂર્ણ · સૂચનાઓ',
  layoutPreview: 'લેઆઉટ ઝાંખી',
  explanationLanguage: 'સમજૂતીની ભાષા',
  sampleReport: 'નમૂના અહેવાલ',
  reportOverview: 'અહેવાલની ઝાંખી',
  loadingStoredReport: 'સાચવેલો અહેવાલ ખૂલી રહ્યો છે',
  fetchingReport: 'તમારા અહેવાલનાં પરિણામો સુરક્ષિત રીતે મેળવાઈ રહ્યાં છે…',
  unableLoadReport: 'અહેવાલ ખૂલી શક્યો નથી',
  reportRequestFailed: 'સાચવેલો અહેવાલ સર્વરમાંથી મેળવી શકાયો નથી.',
  reportRequestUnavailable: 'સર્વર ઉપલબ્ધ નથી. જોડાણ તપાસો અને ફરી પ્રયાસ કરો.',
  uploadReport: 'અહેવાલ અપલોડ કરો',
  parameters: 'પરીક્ષણો',
  sensitivityEntries: 'સંવેદનશીલતા પરિણામો',
  microbiologyEntries: 'સૂક્ષ્મજીવવિજ્ઞાન પરિણામો',
  complete: 'પૂર્ણ',
  valueUnitInterval: 'પરિણામ, એકમ અને લેબ શ્રેણી ઉપલબ્ધ',
  partial: 'અપૂર્ણ',
  missingUnitRangeValue: 'એકમ, શ્રેણી અથવા પરિણામ ઉપલબ્ધ નથી',
  ambiguousFailed: 'અસ્પષ્ટ / વાંચી શકાયું નથી',
  highlightedFindings: 'ધ્યાન આપવા જેવા પરિણામો',
  conflictingFailedItems: 'અસ્પષ્ટ અથવા વાંચી ન શકાયેલા પરિણામો',
  sourceFlagsRangeDeviations: 'લેબના નિશાન અને શ્રેણી સાથેની સરખામણી',
  explainableOverview: 'અહેવાલની ઝાંખી',
  deterministicEvidence: 'અહેવાલના તથ્યો',
  regenerateAI: 'સમજૂતી ફરી બનાવો',
  withinRange: 'શ્રેણીની અંદર',
  belowRange: 'શ્રેણીથી ઓછું',
  aboveRange: 'શ્રેણીથી વધુ',
  noPrintedInterval: 'અહેવાલમાં શ્રેણી નથી',
  blankValues: 'ખાલી પરિણામો',
  qualitative: 'ગુણાત્મક',
  flagConflicts: 'નિશાનમાં વિસંગતિ',
  flagsVsIntervals: 'લેબના નિશાન અને શ્રેણીની સરખામણી',
  sourceFlagCount: 'પર લેબે નિશાન આપ્યું હતું',
  outsideWithoutFlag: 'અહેવાલની છાપેલી શ્રેણીની બહાર હતાં, પરંતુ લેબનું નિશાન નહોતું',
  highlightsNotSeverity: 'ધ્યાન આપવા જેવું દર્શાવવું તબીબી ગંભીરતા દર્શાવતું નથી.',
  relatedPanelGroups: 'સંબંધિત પરીક્ષણ જૂથો',
  individualParametersBelow: 'દરેક પરીક્ષણનું પરિણામ નીચે આપેલું છે.',
  scopeLimits: 'આ અહેવાલ શું સાબિત કરી શકતો નથી:',
  scopeLimitDetails: 'માત્ર અહેવાલના આધારે રોગનું નિદાન કે સારવારની ભલામણ કરી શકાતી નથી.',
  reportContainsSummary: 'અહેવાલમાં કુલ પરીક્ષણો: {total}; પૂર્ણ: {complete}, અપૂર્ણ: {partial}.',
  overviewRuleSummary: 'ગણતરી આ અહેવાલમાંથી મેળવેલા પરિણામો અને તેમાં છાપેલી લેબ શ્રેણીઓ પર આધારિત છે.',
  parameterGroupLabels: {
    'Red Blood Cell & Hemoglobin Indices': 'લાલ રક્તકણ અને હિમોગ્લોબિન સૂચકો',
    'White Blood Cell & Differential': 'શ્વેત રક્તકણ અને વિભેદક ગણતરી',
    'Platelet Indices': 'પ્લેટલેટ સૂચકો',
    'Coagulation Profile': 'લોહી ગંઠાવાની પ્રોફાઇલ',
    'Iron Studies': 'આયર્ન અભ્યાસ',
    'Inflammation Markers': 'સોજાના સૂચકો',
    'Vitamins & Micronutrients': 'વિટામિન અને સૂક્ષ્મ પોષકતત્ત્વો',
    'Liver Function & Proteins': 'યકૃત કાર્ય અને પ્રોટીન',
    'Renal & Electrolytes': 'કિડની કાર્ય અને ઇલેક્ટ્રોલાઇટ્સ',
    'Glucose & Metabolic Markers': 'ગ્લુકોઝ અને ચયાपચય સૂચકો',
    'Thyroid Panel': 'થાઇરોઇડ પેનલ',
    'Urinalysis & Microscopy': 'પેશાબ પરીક્ષણ અને સૂક્ષ્મદર્શી તપાસ',
  },
  overviewGenerated: 'આ સારાંશ કેવી રીતે બનાવાયો',
  plainLanguageSummary: 'સરળ ભાષામાં સારાંશ',
  cached: 'કૅશમાં ઉપલબ્ધ',
  live: 'નવું',
  generatedLocally: 'બાહ્ય AI વિના સ્થાનિક રીતે બનાવેલું',
  localFallback: 'સ્થાનિક વિકલ્પ',
  enrichingSummary: 'અહેવાલનો સારાંશ તૈયાર થઈ રહ્યો છે…',
  deterministicReady: 'અહેવાલનાં પરિણામો અને લેબ શ્રેણીની સરખામણી તૈયાર છે; પરિણામ પસંદ કરતાં સમજૂતી દેખાશે.',
  generateSummary: 'અહેવાલનો સારાંશ બનાવો',
  generationFailed: 'સમજૂતી બનાવી શકાઈ નથી; અહેવાલનાં પરિણામોની સરખામણી ઉપલબ્ધ છે.',
  retry: 'ફરી પ્રયાસ કરો',
  extractionNotices: 'અહેવાલ વાંચન અને માન્યતા સૂચનાઓ',
  hideDetails: 'વિગતો છુપાવો',
  reviewNotices: 'સૂચનાઓ જુઓ',
  keyFindings: 'ધ્યાન આપવા જેવા પરિણામો',
  highlightedFromReport: 'અહેવાલ પરના લેબ નિશાન અથવા છાપેલી શ્રેણી સાથેની સરખામણીના આધારે દર્શાવેલાં પરિણામો.',
  zeroHighlighted: 'કોઈ પરિણામ ચિહ્નિત નથી',
  noAbnormalFlags: 'લેબનું કોઈ નિશાન અથવા છાપેલી શ્રેણીની બહારનું પરિણામ મળ્યું નથી.',
  highlighted: 'ચિહ્નિત',
  flaggedInReport: 'અહેવાલમાં નિશાનિત',
  needsContext: 'વધુ સંદર્ભ જરૂરી',
  printedRef: 'અહેવાલની શ્રેણી',
  sourcePrintedFlag: 'લેબે નિશાન આપ્યું',
  intervalComparison: 'અહેવાલની શ્રેણી સાથે સરખામણી',
  laboratoryResults: 'લેબોરેટરી પરિણામો',
  selectRow: 'શ્રેણી અને સરળ સમજૂતી જોવા માટે પરિણામ પસંદ કરો.',
  searchParameters: 'પરીક્ષણ, પરિણામ અથવા નિશાન શોધો…',
  filterResults: 'લેબોરેટરી પરિણામો ગાળો',
  all: 'બધાં',
  abnormal: 'શ્રેણીની બહાર / નિશાનિત',
  partialFilter: 'અપૂર્ણ માહિતી',
  noMatches: 'આ શોધ અથવા ગાળણ માટે કોઈ પરિણામ મળ્યું નથી.',
  resetFilters: 'ગાળણ દૂર કરો',
  noStructuredRows: 'કોઈ ગોઠવાયેલાં લેબોરેટરી પરિણામો મળ્યાં નથી.',
  seeAdditionalInfo: 'નીચેની વધારાની અહેવાલ માહિતી જુઓ.',
  observed: 'પરિણામ',
  unit: 'એકમ',
  labRange: 'લેબ શ્રેણી',
  flag: 'નિશાન',
  extractionStatus: 'અહેવાલની માહિતી',
  templatePreview: 'નમૂનાની ઝાંખી',
  templatePreviewDescription: 'ગોઠવાયેલાં લેબોરેટરી પરિણામોની ઝાંખી.',
  noStructuredParameters: 'આ DOCX ફાઇલમાં કોઈ ગોઠવાયેલાં લેબોરેટરી પરિણામો મળ્યાં નથી.',
  ambiguousStatus: 'અસ્પષ્ટ',
  failedStatus: 'વાંચી શકાયું નથી',
  withinLabRange: 'લેબ શ્રેણીની અંદર',
  outsideLabRange: 'લેબ શ્રેણીની બહાર',
  rangeNotListed: 'શ્રેણી નોંધાયેલી નથી',
  outOfRange: 'શ્રેણીની બહાર',
  outOfPrintedRange: 'અહેવાલની છાપેલી શ્રેણીની બહાર',
  cultureSensitivity: 'કલ્ચર અને એન્ટિબાયોટિક સંવેદનશીલતા',
  organism: 'સૂક્ષ્મજીવ',
  specimen: 'નમૂનો',
  susceptibilityNote: 'એન્ટિબાયોટિક સંવેદનશીલતા પરિણામો સંખ્યાત્મક લેબ શ્રેણીથી અલગ દર્શાવ્યાં છે.',
  reportedEntries: 'નોંધાયેલાં',
  blankEntries: 'ખાલી',
  antibiotic: 'એન્ટિબાયોટિક',
  reportedSensitivity: 'નોંધાયેલ સંવેદનશીલતા',
  method: 'પદ્ધતિ',
  sourceLocation: 'અહેવાલમાં સ્થાન',
  sourceLocationTerms: {
    table: 'કોષ્ટક',
    nestedTable: 'નેસ્ટેડ કોષ્ટક',
    textBoxTable: 'ટેક્સ્ટ બોક્સ કોષ્ટક',
    section: 'વિભાગ',
    paragraph: 'ફકરો',
    row: 'પંક્તિ',
    textBox: 'ટેક્સ્ટ બોક્સ',
  },
  sensitivity: 'સંવેદનશીલતા',
  mic: 'MIC',
  blankInReport: 'અહેવાલમાં ખાલી',
  additionalInformation: 'વધારાની અહેવાલ માહિતી',
  supportingDetails: 'સહાયક નોંધો, અહેવાલની વિગતો, વાંચનની સૂચનાઓ અને મૂળ લખાણ.',
  narrativeFindings: 'નોંધો અને સૂક્ષ્મજીવવિજ્ઞાન પરિણામો',
  countLabels: {
    entries: { one: 'નોંધ', other: 'નોંધો' },
    fields: { one: 'વિગત', other: 'વિગતો' },
    notices: { one: 'સૂચના', other: 'સૂચનાઓ' },
  },
  clinicalComments: 'તબીબી ટિપ્પણીઓ, કલ્ચર નોંધો અને અહેવાલનાં નિવેદનો',
  reported: 'નોંધાયેલ',
  source: 'સ્રોત',
  confidence: 'વિશ્વસનીયતા',
  confidenceLevels: {
    high: 'ઉચ્ચ',
    medium: 'મધ્યમ',
    low: 'ઓછું',
    unknown: 'અજ્ઞાત',
  },
  templateText: 'નમૂનાનું લખાણ',
  heading: 'શીર્ષક',
  placeholder: 'ખાલી જગ્યા',
  metadata: 'અહેવાલની વિગતો',
  metadataSubtitle: 'દર્દી, નમૂનો અને વહીવટી માહિતી',
  extractionWarnings: 'વાંચન અને માન્યતા ચેતવણીઓ',
  parsingAlerts: 'દસ્તાવેજ વાંચન અને માહિતી પૂર્ણતા ચેતવણીઓ',
  originalText: 'દસ્તાવેજમાંથી વાંચેલું મૂળ લખાણ',
  preservedText: 'દસ્તાવેજમાંથી વાંચેલું લખાણ; ફેરફાર વિના દર્શાવેલું',
  resultExplanation: 'પરિણામની સમજૂતી',
  previewExplanation: 'સમજૂતીની ઝાંખી',
  noParameterSelected: 'કોઈ પરિણામ પસંદ નથી',
  noRowsDetected: 'કોઈ ગોઠવાયેલાં લેબોરેટરી પરિણામો મળ્યાં નથી. વાંચેલું લખાણ અથવા સૂક્ષ્મજીવવિજ્ઞાન પરિણામો જોવા વધારાની અહેવાલ માહિતી ખોલો.',
  finding: 'પરિણામ',
  standardizedAs: 'ઓળખાયેલ નામ',
  observedValue: 'તમારા અહેવાલનું પરિણામ',
  labFlag: 'લેબનું નિશાન',
  printedInterval: 'અહેવાલમાં છાપેલી શ્રેણી',
  completeness: 'ઉપલબ્ધ માહિતી',
  referenceGaugeUnavailable: 'શ્રેણી સૂચક ઉપલબ્ધ નથી',
  noNumericBounds: 'અહેવાલમાં સંખ્યાત્મક મર્યાદા નથી.',
  intervalGaugeUnavailable: 'પરિણામ શ્રેણી છે; એકલ-બિંદુ સૂચક બતાવાતું નથી.',
  printedRange: 'અહેવાલની શ્રેણી',
  lower: 'ઓછું',
  higher: 'વધુ',
  plainMeaning: 'સરળ ભાષામાં',
  whatMeasures: 'આ પરીક્ષણ શું માપે છે',
  whyTested: 'આ પરીક્ષણ શા માટે થાય છે',
  testContext: 'આ પરીક્ષણ વિશે',
  testSpecimen: 'નમૂનાનો પ્રકાર',
  specimenContextLabels: {
    blood: 'રક્ત',
    urine: 'મૂત્ર',
    other: 'અન્ય',
    unknown: 'અજ્ઞાત',
  },
  loadingEducation: 'પુરાવા આધારિત માહિતી તૈયાર થઈ રહી છે…',
  personalizedSummary: 'તમારું પરિણામ',
  level1Heading: 'સ્તર 1 · સાવ સરળ સમજૂતી',
  level2Heading: 'સ્તર 2 · તમારા અહેવાલનો ચોક્કસ અર્થ',
  level3Heading: 'સ્તર 3 · ઊંડાણપૂર્વકની વૈજ્ઞાનિક સમજ',
  unitExplainedLabel: 'આ એકમનો અર્થ',
  connectedResultsLabel: 'અહેવાલનાં સંબંધિત પરિણામો',
  physiologyMechanismLabel: 'શરીરમાં જૈવિક પ્રક્રિયા અને ફેરફાર',
  learnMore: 'આ પરીક્ષણ વિશે વધુ જાણો',
  lowerLevels: 'ઓછા પરિણામનો સંભવિત અર્થ',
  higherLevels: 'વધુ પરિણામનો સંભવિત અર્થ',
  possibleLowerAssociations: 'ઓછા પરિણામ સાથેના સંભવિત સંબંધો',
  possibleHigherAssociations: 'વધુ પરિણામ સાથેના સંભવિત સંબંધો',
  symptoms: 'ક્યારેક સાથે જોવા મળતાં લક્ષણો',
  factors: 'અર્થઘટનને અસર કરતાં પરિબળો',
  thresholds: 'પ્રકાશિત તબીબી મર્યાદાઓ (લેબ શ્રેણી નહીં)',
  possibleMeanings: 'સંભવિત અર્થ, મર્યાદાઓ અને સ્રોતો',
  cannotEstablish: 'આ પરિણામ શું કહી શકતું નથી',
  sourceUnavailable: 'આ પરીક્ષણ માટે તબીબી પુરાવા ચકાસી શકાયા નથી. તેથી કોઈ કારણ કે મર્યાદા આપવામાં આવી નથી.',
  parameterEvidenceMismatch: 'સમજૂતીનો પુરાવો પસંદ કરેલા પરિણામ સાથે મેળ ખાતો નથી. તબીબી પુરાવો દર્શાવ્યો નથી; ફરી પ્રયાસ કરો અથવા અહેવાલ ફરીથી ખોલો.',
  evidenceVerified: 'સ્રોત પુરાવો ચકાસાયેલ',
  evidencePartial: 'કેટલાક પુરાવા ચકાસાયેલ',
  evidenceNotVerified: 'પુરાવો ચકાસાયેલ નથી',
  translationUnavailable: 'પસંદ કરેલી ભાષામાં આ સમજૂતીનો અનુવાદ ચકાસી શકાયો નથી. અંગ્રેજી તબીબી લખાણ બતાવવાને બદલે તેને છુપાવ્યું છે; અહેવાલના આંકડા, એકમો અને સ્રોત સંદર્ભો યથાવત્ છે.',
  verifiedSources: 'તબીબી સ્રોતો',
  thresholdTypeLabels: {
    reference_interval: 'લેબની સંદર્ભ શ્રેણી',
    diagnostic_criterion: 'નિદાનનો માપદંડ',
    screening_threshold: 'સ્ક્રીનિંગ મર્યાદા',
    severity_category: 'તીવ્રતાની શ્રેણી',
    risk_threshold: 'જોખમની મર્યાદા',
    treatment_target: 'સારવારનું લક્ષ્ય',
    other: 'અન્ય પ્રકાશિત મર્યાદા',
  },
  sourceSection: 'સંબંધિત વિભાગ',
  population: 'કોના માટે અને સંદર્ભ',
  updated: 'અપડેટ',
  notDiagnosis: 'સંભવિત સંબંધો નિદાન નથી અને કારણ સાબિત કરતા નથી.',
  technicalEvidence: 'તકનીકી વિગતો અને અહેવાલના તથ્યો',
  xaiReason: 'પરિણામની સરખામણી કેવી રીતે થઈ',
  deterministicMath: 'નિયમ આધારિત ગણતરી',
  lowerLimit: 'નીચી મર્યાદા',
  upperLimit: 'ઉચ્ચ મર્યાદા',
  difference: 'તફાવત',
  deviation: 'મર્યાદાથી તફાવત',
  boundaryMargin: 'મર્યાદાથી અંતર',
  boundaryMarginWithin: 'છાપેલી મર્યાદાની અંદર',
  marginWord: 'અંતર',
  boundaryMarginTemplates: {
    upper_threshold: '{limit} થી {margin} ઓછું',
    lower_threshold: '{limit} થી {margin} વધુ',
  },
  calculation: 'ગણતરી',
  evidenceSupporting: 'અહેવાલમાંથી ઉપયોગમાં લીધેલા તથ્યો',
  limitations: 'મર્યાદાઓ અને અનિશ્ચિતતા',
  reasoningTrace: 'સરખામણી કેવી રીતે કરવામાં આવી',
  ruleApplied: 'સરખામણીનો નિયમ',
  inputs: 'અહેવાલના ઉપયોગમાં લીધેલા મૂલ્યો',
  math: 'ગણતરીનાં પગલાં',
  outcome: 'સરખામણીનું પરિણામ',
  originalSourceText: 'અહેવાલનું મૂળ લખાણ બતાવો',
  hideSourceText: 'અહેવાલનું મૂળ લખાણ છુપાવો',
  relatedParameters: 'આ અહેવાલનાં અન્ય પરિણામો',
  alongside: 'સંદર્ભ માટે સાથે દર્શાવ્યું છે; આંકડાકીય સંબંધ માન્યો નથી.',
  sourceFlagConflict: 'લેબનું નિશાન અને શ્રેણી સરખામણી અલગ છે',
  flagConflictBody: 'લેબનું છાપેલું નિશાન સંખ્યાત્મક સરખામણીથી અલગ છે. બંને માહિતી દર્શાવેલી છે.',
  educationalFallback: 'પુરાવા આધારિત સ્થાનિક સમજૂતી',
  retryExplanation: 'સમજૂતી ફરી પ્રયાસ કરો',
  medicalDisclaimerTitle: 'માત્ર માહિતી માટે — તબીબી સલાહ નથી',
  medicalDisclaimerBody: 'Hermeneus લેબના શબ્દો અને અહેવાલનાં પરિણામો સરળ ભાષામાં સમજાવે છે. તે રોગનું નિદાન કરતું નથી અથવા દવા કે સારવારની ભલામણ કરતું નથી. તમારા અહેવાલની સમીક્ષા યોગ્ય આરોગ્ય નિષ્ણાત સાથે કરો.',
  resultsFooter: 'સરખામણી તમારા અહેવાલમાં આપેલા પરિણામ અને લેબ શ્રેણીથી થાય છે. આ માત્ર માહિતી છે—નિદાન કે સારવારની સલાહ નથી.',
}

const RESULTS_COPY_EXTENSIONS = {
  en: {
    live: 'Newly generated',
    countLabels: {
      parameters: { one: 'parameter', other: 'parameters' },
      microbiologyEntries: { one: 'microbiology entry', other: 'microbiology entries' },
      reportedEntries: { one: 'reported entry', other: 'reported entries' },
      blankEntries: { one: 'blank entry', other: 'blank entries' },
      highlightedResults: { one: 'highlighted result', other: 'highlighted results' },
      sourceFlaggedResults: { one: 'result with a lab flag', other: 'results with lab flags' },
      calculatedOutOfRange: {
        one: 'result outside the printed range without a flag',
        other: 'results outside the printed range without lab flags',
      },
    },
    sourceFlagLabel: 'Source flag',
    extractedValueLabel: 'Extracted value',
    printedUnitLabel: 'Printed unit',
    calculatedComparisonLabel: 'Calculated comparison',
    sourceProvenanceLabel: 'Source provenance',
    documentTextLabel: 'Document text',
    statusLabel: 'Status',
    sourceFlagNone: 'None printed',
    reasoningInputLabels: {
      Observed: 'Observed value',
      Unit: 'Unit',
      Reference: 'Reference interval',
      SourceFlag: 'Source flag',
      ExtractionStatus: 'Extraction status',
    },
    reasoningRuleLabels: {
      missingValue: 'Missing values are preserved and are never treated as zero.',
      lowerLimit: 'The result was compared with the printed lower limit.',
      upperLimit: 'The result was compared with the printed upper limit.',
      bothLimits: 'The result was compared with both printed limits.',
      oneSided: 'The result was compared with the printed one-sided limit.',
      intervalWithin: 'The reported interval is wholly within the printed interval.',
      intervalBelow: 'The reported interval is below the printed lower limit.',
      intervalAbove: 'The reported interval is above the printed upper limit.',
      intervalOverlap: 'The reported interval overlaps a printed boundary.',
      sourceFlag: 'The laboratory-reported flag was preserved.',
      noReference: 'No normal classification is made without a printed interval.',
      unitMismatch: 'No comparison or unit conversion was made because the units do not match.',
      qualitative: 'The qualitative result was preserved without numeric arithmetic.',
      qualitativeReference: 'The qualitative reference description was preserved.',
      nonScalar: 'A single numeric comparison is not applicable to this result.',
      unsupportedReference: 'The printed reference text could not be reduced to one numeric interval.',
      other: 'The comparison uses only the extracted result and printed report information.',
    },
    noNumericCalculation: 'No numeric boundary calculation applies.',
    missingValueCalculation: 'No calculation: the report has no result value.',
    intervalOverlapCalculation: 'Reported interval overlaps a reference boundary.',
    conjunction: 'and',
    unknownReasoningValue: 'Not available',
    missingInReport: 'Missing in report',
    rangeNotListedInReport: 'Not listed in report',
    blankMissingNull: 'Blank / Missing (null)',
    notApplicableZeroLimit: 'N/A (zero limit)',
    referenceShort: 'Ref',
    missingFieldLabels: {
      value: 'Missing value',
      unit: 'Missing unit',
      range: 'Missing range',
    },
    previewObservedValue: '[Observed value]',
    extractionFailed: 'Extraction failed',
    templateParameterLabels: {
      'slot-1': 'Hemoglobin (Preview Slot)',
      'slot-2': 'Example Flagged Parameter',
      'slot-3': 'Example Unlisted Interval',
    },
    previewExplanationText:
      'Displays deterministic boundary comparisons, exact differences, percentage deviations, and verifiable source evidence.',
    previewRangeContext:
      'Compares the reported value strictly against the reference interval printed in your uploaded .docx document.',
    extractionStatusLabels: {
      complete: 'Complete',
      partial: 'Partial',
      ambiguous: 'Ambiguous',
      failed: 'Failed',
      unlisted: 'Range not listed',
    },
    otherEvidenceLabel: 'Other report evidence',
    xaiEvidenceLabels: {
      'Extracted value': 'Extracted value',
      'Printed unit': 'Printed unit',
      'Printed interval': 'Printed interval',
      'Source flag': 'Source flag',
      'Calculated comparison': 'Calculated comparison',
      'Source provenance': 'Source provenance',
    },
    xaiComparisonLabels: {
      within_range: 'Within the printed range',
      below_range: 'Below the printed range',
      above_range: 'Above the printed range',
      flagged: 'Flag recorded on the report',
      qualitative_reported: 'Qualitative result recorded; no numeric comparison',
      missing_value: 'No result value; comparison unavailable',
      range_unavailable: 'No usable numeric reference interval',
      uncertain: 'Comparison is uncertain from the available information',
    },
    xaiSummaryTemplates: {
      within_range: '{parameter}: {result} is within the printed reference interval ({interval}).',
      below_range: '{parameter}: {result} is below the printed reference interval ({interval}).',
      above_range: '{parameter}: {result} is above the printed reference interval ({interval}).',
      flagged: '{parameter}: the report records the source flag {flag}.',
      qualitative_reported: '{parameter}: the qualitative result {result} is shown as reported; no numeric comparison is made.',
      missing_value: '{parameter}: no result value is present in the report; it is not treated as zero.',
      range_unavailable: '{parameter}: no usable printed reference interval is available for comparison.',
      uncertain: '{parameter}: the available result and interval do not support one clear classification.',
    },
    deviationLabels: {
      sourceFlag: 'Lab flag',
      flagged: 'Flagged',
      belowPrintedRange: 'Below printed range',
      abovePrintedRange: 'Above printed range',
      belowPrintedThreshold: 'Below printed threshold',
      abovePrintedThreshold: 'Above printed threshold',
    },
    metadataFieldLabels: {
      report_id: 'Report ID',
      accession_number: 'Accession number',
      sample_id: 'Sample ID',
      specimen: 'Specimen',
      lab_id: 'Lab ID',
      patient_name: 'Patient name',
      patient_id: 'Patient ID',
      age: 'Age',
      sex: 'Sex',
      gender: 'Gender',
      age_sex: 'Age / sex',
      date_of_birth: 'Date of birth',
      report_date: 'Report date',
      printed_date: 'Printed date',
      collection_date: 'Collection date',
      collection_time: 'Collection time',
      received_date: 'Received date',
      doctor_name: 'Doctor name',
      referred_by: 'Referred by',
      ordering_unit: 'Ordering unit',
      verified_by: 'Verified by',
      authorized_by: 'Authorized by',
      reviewed_by: 'Reviewed by',
      reviewed_date: 'Reviewed date',
      pathologist: 'Pathologist',
      signature: 'Signature',
      administrative_note: 'Administrative note',
      laboratory_name: 'Laboratory name',
      facility_name: 'Facility name',
      department: 'Department',
      report_status: 'Report status',
      method: 'Method',
      investigations: 'Investigations',
      case_number: 'Case number',
      fasting_status: 'Fasting status',
      turnaround_time: 'Turnaround time',
      address: 'Address',
      phone: 'Phone',
      email: 'Email',
      page: 'Page',
      order_id: 'Order ID',
      visit_id: 'Visit ID',
      bill_number: 'Bill number',
      invoice_number: 'Invoice number',
      note: 'Note',
      disclaimer: 'Disclaimer',
    },
    fallbackReasonLabels: {
      auth_error: 'provider authentication or configuration issue',
      rate_limit: 'provider rate limit',
      timeout: 'provider timed out',
      network_error: 'network connection failure',
      malformed_response: 'provider response format was invalid',
      validation_rejected: 'explanation did not pass language, evidence, or safety checks',
      bad_request: 'provider rejected the request',
      upstream_error: 'provider was unavailable',
      unavailable: 'no provider returned a valid explanation',
    },
    cachedFallbackReason: 'A previously cached local fallback is being shown.',
    fallbackReasonUnavailable: 'The reason for the local fallback is unavailable.',
    unknownMetadataField: 'Other report detail',
    unknownExtractionNotice: 'An additional extraction notice needs review; the source report text remains available below.',
    extractionNoticeTemplates: {
      textBoxesExtracted: 'This DOCX contains {count} floating text box(es) (w:txbxContent). Content was extracted through an OOXML fallback, but its visual order may vary.',
      textBoxesUnsupported: 'This DOCX contains floating text boxes (w:txbxContent), which python-docx cannot extract natively.',
      embeddedObjects: 'This DOCX contains embedded OLE objects that cannot be extracted automatically.',
      charts: 'This DOCX contains embedded charts or diagrams that cannot be extracted as laboratory parameters.',
      imagesNoOcr: 'This DOCX contains embedded images; image text is not extracted with OCR.',
      referenceLegend: 'Table {table} appears to be a reference or cutoff legend, not patient test results, and was excluded from parameter extraction.',
      unrecognizedTable: 'Table {table} has an unrecognized structure and was preserved in the raw text.',
      inferredTableHeader: 'Table {table} has no explicit header row; column roles were inferred cautiously.',
      headerlessExtracted: 'This result was extracted from a headerless table; verify the column mapping.',
      blankAntibioticEntries: 'Antibiotic sensitivity panel “{panel}” has {missing} of {total} entries with blank results in the report.',
      blankNarrativeFields: '{count} narrative or culture field(s) contain blank entries or template placeholders in the report.',
      boilerplateNarrative: '{count} narrative statement(s) may be pre-printed template text or instructions rather than confirmed patient results.',
      noReadableText: 'The uploaded DOCX contains no readable paragraph, header, footer, or table text.',
      noStructuredRecords: 'Text was extracted, but no structured laboratory parameter records were identified. The full extracted text is preserved.',
      blankValues: '{count} parameter record(s) have blank, pending, or missing observed values in the source document; they remain null without fabrication.',
      ambiguousRecords: '{count} parameter record(s) are marked ambiguous because of uncertain layout or conflicting duplicates.',
      failedRecords: '{count} parameter record(s) could not be extracted cleanly and are marked failed.',
      conflictingRecords: 'Conflicting {dimensions} were detected for “{parameter}” across sources; both records were retained without guessing.',
    },
    conflictDimensions: {
      values: 'values',
      units: 'units',
      'reference ranges': 'reference ranges',
      'result flags': 'result flags',
      'values or units': 'values or units',
    },
  },
  hi: {
    live: 'अभी बनाया गया',
    countLabels: {
      parameters: { one: 'जाँच', other: 'जाँचें' },
      microbiologyEntries: { one: 'सूक्ष्मजीव-जाँच प्रविष्टि', other: 'सूक्ष्मजीव-जाँच प्रविष्टियाँ' },
      reportedEntries: { one: 'दर्ज प्रविष्टि', other: 'दर्ज प्रविष्टियाँ' },
      blankEntries: { one: 'खाली प्रविष्टि', other: 'खाली प्रविष्टियाँ' },
      highlightedResults: { one: 'चिह्नित परिणाम', other: 'चिह्नित परिणाम' },
      sourceFlaggedResults: { one: 'लैब के निशान वाला परिणाम', other: 'लैब के निशान वाले परिणाम' },
      calculatedOutOfRange: {
        one: 'लैब के निशान के बिना छपी सीमा से बाहर परिणाम',
        other: 'लैब के निशान के बिना छपी सीमा से बाहर परिणाम',
      },
    },
    sourceFlagLabel: 'रिपोर्ट में दिया गया निशान',
    extractedValueLabel: 'रिपोर्ट से निकाला गया परिणाम',
    printedUnitLabel: 'रिपोर्ट में दी गई इकाई',
    calculatedComparisonLabel: 'नियम-आधारित तुलना',
    sourceProvenanceLabel: 'स्रोत का विवरण',
    documentTextLabel: 'दस्तावेज़ का पाठ',
    statusLabel: 'स्थिति',
    sourceFlagNone: 'रिपोर्ट में कोई निशान नहीं',
    reasoningInputLabels: {
      Observed: 'रिपोर्ट में दिया गया परिणाम',
      Unit: 'इकाई',
      Reference: 'रिपोर्ट की संदर्भ सीमा',
      SourceFlag: 'रिपोर्ट का निशान',
      ExtractionStatus: 'जानकारी पढ़ने की स्थिति',
    },
    reasoningRuleLabels: {
      missingValue: 'खाली परिणाम को सुरक्षित रखा गया है; उसे शून्य नहीं माना गया।',
      lowerLimit: 'परिणाम की तुलना रिपोर्ट की निचली सीमा से की गई।',
      upperLimit: 'परिणाम की तुलना रिपोर्ट की ऊपरी सीमा से की गई।',
      bothLimits: 'परिणाम की तुलना रिपोर्ट की दोनों सीमाओं से की गई।',
      oneSided: 'परिणाम की तुलना रिपोर्ट में दी गई एक सीमा से की गई।',
      intervalWithin: 'दर्ज परिणाम-अंतराल पूरी तरह रिपोर्ट की सीमा के भीतर है।',
      intervalBelow: 'दर्ज परिणाम-अंतराल रिपोर्ट की निचली सीमा से नीचे है।',
      intervalAbove: 'दर्ज परिणाम-अंतराल रिपोर्ट की ऊपरी सीमा से ऊपर है।',
      intervalOverlap: 'दर्ज परिणाम-अंतराल रिपोर्ट की सीमा को छूता या पार करता है।',
      sourceFlag: 'रिपोर्ट में लैब का दिया हुआ निशान जस का तस रखा गया।',
      noReference: 'रिपोर्ट में छपी सीमा के बिना परिणाम को सामान्य नहीं कहा गया।',
      unitMismatch: 'इकाइयाँ मेल न खाने के कारण तुलना या इकाई-परिवर्तन नहीं किया गया।',
      qualitative: 'गुणात्मक परिणाम जस का तस रखा गया; संख्यात्मक गणना नहीं की गई।',
      qualitativeReference: 'रिपोर्ट में दिया गया गुणात्मक संदर्भ जस का तस रखा गया।',
      nonScalar: 'इस परिणाम के लिए एकल संख्या से तुलना लागू नहीं होती।',
      unsupportedReference: 'रिपोर्ट की संदर्भ जानकारी को एक संख्यात्मक सीमा में नहीं बदला जा सका।',
      other: 'तुलना केवल निकाले गए परिणाम और रिपोर्ट में दी गई जानकारी पर आधारित है।',
    },
    noNumericCalculation: 'यहाँ संख्यात्मक सीमा-गणना लागू नहीं होती।',
    missingValueCalculation: 'गणना नहीं की गई: रिपोर्ट में परिणाम नहीं दिया गया है।',
    intervalOverlapCalculation: 'दर्ज परिणाम-अंतराल संदर्भ सीमा को छूता या पार करता है।',
    conjunction: 'और',
    unknownReasoningValue: 'जानकारी उपलब्ध नहीं',
    missingInReport: 'रिपोर्ट में नहीं दिया गया',
    rangeNotListedInReport: 'रिपोर्ट में सीमा नहीं दी गई',
    blankMissingNull: 'खाली / अनुपस्थित (null)',
    notApplicableZeroLimit: 'लागू नहीं (सीमा 0 है)',
    referenceShort: 'रिपोर्ट सीमा',
    missingFieldLabels: {
      value: 'परिणाम नहीं दिया गया',
      unit: 'इकाई नहीं दी गई',
      range: 'सीमा नहीं दी गई',
    },
    previewObservedValue: '[रिपोर्ट में दिया गया परिणाम]',
    extractionFailed: 'निकाला नहीं जा सका',
    templateParameterLabels: {
      'slot-1': 'Hemoglobin (उदाहरण)',
      'slot-2': 'उदाहरण: निशान वाला परिणाम',
      'slot-3': 'उदाहरण: रिपोर्ट में सीमा नहीं',
    },
    previewExplanationText:
      'यहाँ नियम-आधारित सीमा तुलना, सटीक अंतर, प्रतिशत बदलाव और जाँचे जा सकने वाले स्रोत दिखते हैं।',
    previewRangeContext:
      'यह आपके अपलोड किए गए .docx दस्तावेज़ में छपी संदर्भ सीमा से परिणाम की तुलना करता है।',
    extractionStatusLabels: {
      complete: 'पूरा',
      partial: 'अधूरा',
      ambiguous: 'अस्पष्ट',
      failed: 'पढ़ा नहीं जा सका',
      unlisted: 'सीमा रिपोर्ट में नहीं दी गई',
    },
    otherEvidenceLabel: 'रिपोर्ट का अन्य तथ्य',
    xaiEvidenceLabels: {
      'Extracted value': 'निकाला गया परिणाम',
      'Printed unit': 'रिपोर्ट में दी गई इकाई',
      'Printed interval': 'रिपोर्ट में छपी संदर्भ सीमा',
      'Source flag': 'रिपोर्ट में दिया गया निशान',
      'Calculated comparison': 'नियम-आधारित तुलना',
      'Source provenance': 'स्रोत का विवरण',
    },
    xaiComparisonLabels: {
      within_range: 'रिपोर्ट में छपी सीमा के भीतर',
      below_range: 'रिपोर्ट में छपी सीमा से कम',
      above_range: 'रिपोर्ट में छपी सीमा से अधिक',
      flagged: 'रिपोर्ट में निशान दर्ज है',
      qualitative_reported: 'गुणात्मक परिणाम दर्ज है; संख्यात्मक तुलना नहीं',
      missing_value: 'परिणाम नहीं दिया गया; तुलना उपलब्ध नहीं',
      range_unavailable: 'तुलना के लिए संख्यात्मक संदर्भ सीमा उपलब्ध नहीं',
      uncertain: 'उपलब्ध जानकारी से स्पष्ट तुलना नहीं की जा सकती',
    },
    xaiSummaryTemplates: {
      within_range: '{parameter}: {result}, रिपोर्ट में दी गई संदर्भ सीमा ({interval}) के भीतर है।',
      below_range: '{parameter}: {result}, रिपोर्ट में दी गई संदर्भ सीमा ({interval}) से कम है।',
      above_range: '{parameter}: {result}, रिपोर्ट में दी गई संदर्भ सीमा ({interval}) से अधिक है।',
      flagged: '{parameter}: रिपोर्ट में स्रोत का निशान {flag} दर्ज है।',
      qualitative_reported: '{parameter}: गुणात्मक परिणाम {result} रिपोर्ट के अनुसार दिखाया गया है; इसकी संख्यात्मक तुलना नहीं की गई।',
      missing_value: '{parameter}: रिपोर्ट में परिणाम नहीं दिया गया है; इसे शून्य नहीं माना गया है।',
      range_unavailable: '{parameter}: तुलना के लिए रिपोर्ट में उपयोग योग्य संदर्भ सीमा उपलब्ध नहीं है।',
      uncertain: '{parameter}: उपलब्ध परिणाम और सीमा से एक स्पष्ट वर्गीकरण तय नहीं होता।',
    },
    deviationLabels: {
      sourceFlag: 'लैब का निशान',
      flagged: 'रिपोर्ट में निशान लगा',
      belowPrintedRange: 'रिपोर्ट की छपी सीमा से कम',
      abovePrintedRange: 'रिपोर्ट की छपी सीमा से अधिक',
      belowPrintedThreshold: 'रिपोर्ट की छपी सीमा से कम',
      abovePrintedThreshold: 'रिपोर्ट की छपी सीमा से अधिक',
    },
    metadataFieldLabels: {
      report_id: 'रिपोर्ट पहचान संख्या',
      accession_number: 'प्रयोगशाला अभिग्रहण संख्या',
      sample_id: 'नमूना पहचान संख्या',
      specimen: 'नमूने का प्रकार',
      lab_id: 'लैब पहचान संख्या',
      patient_name: 'मरीज़ का नाम',
      patient_id: 'मरीज़ पहचान संख्या',
      age: 'आयु',
      sex: 'लिंग',
      gender: 'लिंग',
      age_sex: 'आयु / लिंग',
      date_of_birth: 'जन्म तिथि',
      report_date: 'रिपोर्ट की तारीख',
      printed_date: 'छपाई की तारीख',
      collection_date: 'नमूना लेने की तारीख',
      collection_time: 'नमूना लेने का समय',
      received_date: 'प्राप्ति की तारीख',
      doctor_name: 'चिकित्सक का नाम',
      referred_by: 'रेफ़र करने वाले चिकित्सक',
      ordering_unit: 'जाँच का अनुरोध करने वाली इकाई',
      verified_by: 'जाँच की पुष्टि करने वाले',
      authorized_by: 'अधिकृत करने वाले',
      reviewed_by: 'समीक्षा करने वाले',
      reviewed_date: 'समीक्षा की तारीख',
      pathologist: 'पैथोलॉजिस्ट',
      signature: 'हस्ताक्षर',
      administrative_note: 'प्रशासनिक टिप्पणी',
      laboratory_name: 'प्रयोगशाला का नाम',
      facility_name: 'अस्पताल / केंद्र का नाम',
      department: 'विभाग',
      report_status: 'रिपोर्ट की स्थिति',
      method: 'जाँच की विधि',
      investigations: 'जाँचें',
      case_number: 'केस संख्या',
      fasting_status: 'उपवास की स्थिति',
      turnaround_time: 'जाँच पूरी होने का समय',
      address: 'पता',
      phone: 'फ़ोन',
      email: 'ईमेल',
      page: 'पृष्ठ',
      order_id: 'अनुरोध पहचान संख्या',
      visit_id: 'मुलाक़ात पहचान संख्या',
      bill_number: 'बिल संख्या',
      invoice_number: 'इनवॉइस संख्या',
      note: 'टिप्पणी',
      disclaimer: 'अस्वीकरण',
    },
    fallbackReasonLabels: {
      auth_error: 'AI सेवा की पहचान या सेटिंग में समस्या',
      rate_limit: 'AI सेवा की अनुरोध सीमा पूरी हुई',
      timeout: 'AI सेवा से उत्तर मिलने में समय समाप्त हुआ',
      network_error: 'नेटवर्क कनेक्शन में समस्या',
      malformed_response: 'AI सेवा का उत्तर सही प्रारूप में नहीं था',
      validation_rejected: 'व्याख्या भाषा, स्रोत या सुरक्षा जाँच में पास नहीं हुई',
      bad_request: 'AI सेवा ने अनुरोध स्वीकार नहीं किया',
      upstream_error: 'AI सेवा उपलब्ध नहीं थी',
      unavailable: 'किसी सेवा से मान्य व्याख्या नहीं मिली',
    },
    cachedFallbackReason: 'पहले से सहेजी गई स्थानीय वैकल्पिक व्याख्या दिखाई जा रही है।',
    fallbackReasonUnavailable: 'स्थानीय वैकल्पिक व्याख्या का कारण उपलब्ध नहीं है।',
    unknownMetadataField: 'रिपोर्ट का अन्य विवरण',
    unknownExtractionNotice: 'एक अतिरिक्त रिपोर्ट-पठन सूचना की जाँच आवश्यक है; मूल रिपोर्ट का पाठ नीचे उपलब्ध है।',
    extractionNoticeTemplates: {
      textBoxesExtracted: 'इस DOCX में {count} तैरते हुए टेक्स्ट बॉक्स (w:txbxContent) हैं। सामग्री OOXML fallback से निकाली गई है, लेकिन उसका दृश्य क्रम बदल सकता है।',
      textBoxesUnsupported: 'इस DOCX में तैरते हुए टेक्स्ट बॉक्स (w:txbxContent) हैं, जिन्हें python-docx सीधे नहीं पढ़ सकता।',
      embeddedObjects: 'इस DOCX में embedded OLE objects हैं, जिन्हें अपने-आप नहीं निकाला जा सकता।',
      charts: 'इस DOCX में embedded charts या diagrams हैं; उनसे लैब जाँच के परिणाम नहीं निकाले जा सकते।',
      imagesNoOcr: 'इस DOCX में चित्र हैं; OCR से चित्रों का पाठ पढ़ने की सुविधा उपलब्ध नहीं है।',
      referenceLegend: 'तालिका {table} में संदर्भ या cutoff की सूची दिखती है, रोगी के जाँच परिणाम नहीं; इसे परिणाम निकालने से अलग रखा गया है।',
      unrecognizedTable: 'तालिका {table} का ढाँचा पहचाना नहीं गया; उसका मूल पाठ सुरक्षित रखा गया है।',
      inferredTableHeader: 'तालिका {table} में शीर्षक पंक्ति नहीं थी; कॉलम की भूमिका सावधानी से तय की गई।',
      headerlessExtracted: 'यह परिणाम बिना शीर्षक वाली तालिका से निकाला गया है; कॉलम का मिलान जाँचें।',
      blankAntibioticEntries: 'एंटीबायोटिक संवेदनशीलता पैनल “{panel}” में {total} में से {missing} परिणाम रिपोर्ट में खाली हैं।',
      blankNarrativeFields: '{count} विवरण या कल्चर फ़ील्ड में खाली स्थान या नमूना-पाठ है।',
      boilerplateNarrative: '{count} विवरण रिपोर्ट में पुष्टि किए गए परिणामों के बजाय पहले से छपा नमूना-पाठ या निर्देश हो सकते हैं।',
      noReadableText: 'अपलोड की गई DOCX फ़ाइल में पढ़ने योग्य अनुच्छेद, शीर्षक, पादलेख या तालिका का पाठ नहीं है।',
      noStructuredRecords: 'पाठ निकाला गया, लेकिन व्यवस्थित लैब जाँच के रिकॉर्ड नहीं मिले। निकाला गया पूरा पाठ सुरक्षित है।',
      blankValues: 'रिपोर्ट में {count} जाँच के परिणाम खाली, लंबित या अनुपस्थित हैं; बिना कोई मान गढ़े उन्हें null रखा गया है।',
      ambiguousRecords: 'अनिश्चित बनावट या अलग-अलग दोहराए गए परिणामों के कारण {count} जाँच रिकॉर्ड अस्पष्ट चिह्नित हैं।',
      failedRecords: '{count} जाँच रिकॉर्ड साफ़ तौर पर नहीं पढ़े जा सके और विफल चिह्नित हैं।',
      conflictingRecords: 'अलग स्रोतों में “{parameter}” के {dimensions} अलग मिले; अनुमान लगाए बिना दोनों रिकॉर्ड रखे गए हैं।',
    },
    conflictDimensions: {
      values: 'परिणाम',
      units: 'इकाइयाँ',
      'reference ranges': 'संदर्भ सीमाएँ',
      'result flags': 'परिणाम के निशान',
      'values or units': 'परिणाम या इकाइयाँ',
    },
  },
  gu: {
    live: 'હમણાં બનાવેલું',
    countLabels: {
      parameters: { one: 'પરીક્ષણ', other: 'પરીક્ષણો' },
      microbiologyEntries: { one: 'સૂક્ષ્મજીવવિજ્ઞાન નોંધ', other: 'સૂક્ષ્મજીવવિજ્ઞાન નોંધો' },
      reportedEntries: { one: 'નોંધાયેલ પરિણામ', other: 'નોંધાયેલ પરિણામો' },
      blankEntries: { one: 'ખાલી પરિણામ', other: 'ખાલી પરિણામો' },
      highlightedResults: { one: 'ચિહ્નિત પરિણામ', other: 'ચિહ્નિત પરિણામો' },
      sourceFlaggedResults: { one: 'લેબના નિશાનવાળું પરિણામ', other: 'લેબના નિશાનવાળાં પરિણામો' },
      calculatedOutOfRange: {
        one: 'લેબના નિશાન વિના છાપેલી શ્રેણીની બહારનું પરિણામ',
        other: 'લેબના નિશાન વિના છાપેલી શ્રેણીની બહારનાં પરિણામો',
      },
    },
    sourceFlagLabel: 'અહેવાલમાં આપેલું નિશાન',
    extractedValueLabel: 'અહેવાલમાંથી મેળવેલું પરિણામ',
    printedUnitLabel: 'અહેવાલમાં આપેલું એકમ',
    calculatedComparisonLabel: 'નિયમ આધારિત સરખામણી',
    sourceProvenanceLabel: 'સ્રોતની વિગતો',
    documentTextLabel: 'દસ્તાવેજનું લખાણ',
    statusLabel: 'સ્થિતિ',
    sourceFlagNone: 'અહેવાલમાં કોઈ નિશાન નથી',
    reasoningInputLabels: {
      Observed: 'અહેવાલમાં આપેલું પરિણામ',
      Unit: 'એકમ',
      Reference: 'અહેવાલની સંદર્ભ શ્રેણી',
      SourceFlag: 'અહેવાલનું નિશાન',
      ExtractionStatus: 'માહિતી મેળવવાની સ્થિતિ',
    },
    reasoningRuleLabels: {
      missingValue: 'ખાલી પરિણામ જાળવ્યું છે; તેને શૂન્ય માન્યું નથી.',
      lowerLimit: 'પરિણામની સરખામણી અહેવાલની નીચલી મર્યાદા સાથે કરી.',
      upperLimit: 'પરિણામની સરખામણી અહેવાલની ઉપલી મર્યાદા સાથે કરી.',
      bothLimits: 'પરિણામની સરખામણી અહેવાલની બંને મર્યાદા સાથે કરી.',
      oneSided: 'પરિણામની સરખામણી અહેવાલની એકતરફી મર્યાદા સાથે કરી.',
      intervalWithin: 'નોંધાયેલ પરિણામ-અંતરાલ અહેવાલની શ્રેણીની અંદર છે.',
      intervalBelow: 'નોંધાયેલ પરિણામ-અંતરાલ અહેવાલની નીચલી મર્યાદાથી નીચે છે.',
      intervalAbove: 'નોંધાયેલ પરિણામ-અંતરાલ અહેવાલની ઉપલી મર્યાદાથી ઉપર છે.',
      intervalOverlap: 'નોંધાયેલ પરિણામ-અંતરાલ અહેવાલની મર્યાદાને આવરે છે.',
      sourceFlag: 'લેબે અહેવાલમાં આપેલું નિશાન યથાવત્ રાખ્યું છે.',
      noReference: 'અહેવાલમાં છાપેલી શ્રેણી વિના પરિણામને સામાન્ય ગણ્યું નથી.',
      unitMismatch: 'એકમો મેળ ન ખાતા હોવાથી સરખામણી કે એકમ રૂપાંતર કર્યું નથી.',
      qualitative: 'ગુણાત્મક પરિણામ યથાવત્ રાખ્યું; આંકડાકીય ગણતરી કરી નથી.',
      qualitativeReference: 'અહેવાલમાં આપેલો ગુણાત્મક સંદર્ભ યથાવત્ રાખ્યો છે.',
      nonScalar: 'આ પરિણામ માટે એક સંખ્યાથી સરખામણી લાગુ પડતી નથી.',
      unsupportedReference: 'અહેવાલની સંદર્ભ માહિતીને એક આંકડાકીય શ્રેણીમાં ફેરવી શકાઈ નથી.',
      other: 'સરખામણી માત્ર મેળવેલા પરિણામ અને અહેવાલની માહિતી પર આધારિત છે.',
    },
    noNumericCalculation: 'અહીં આંકડાકીય મર્યાદાની ગણતરી લાગુ પડતી નથી.',
    missingValueCalculation: 'ગણતરી થઈ નથી: અહેવાલમાં પરિણામ આપેલું નથી.',
    intervalOverlapCalculation: 'નોંધાયેલ પરિણામ-અંતરાલ સંદર્ભ મર્યાદાને આવરે છે.',
    conjunction: 'અને',
    unknownReasoningValue: 'માહિતી ઉપલબ્ધ નથી',
    missingInReport: 'અહેવાલમાં આપેલું નથી',
    rangeNotListedInReport: 'અહેવાલમાં શ્રેણી આપેલી નથી',
    blankMissingNull: 'ખાલી / ગેરહાજર (null)',
    notApplicableZeroLimit: 'લાગુ પડતું નથી (મર્યાદા 0 છે)',
    referenceShort: 'અહેવાલ શ્રેણી',
    missingFieldLabels: {
      value: 'પરિણામ આપેલું નથી',
      unit: 'એકમ આપેલું નથી',
      range: 'શ્રેણી આપેલી નથી',
    },
    previewObservedValue: '[અહેવાલમાં આપેલું પરિણામ]',
    extractionFailed: 'મેળવી શકાયું નથી',
    templateParameterLabels: {
      'slot-1': 'Hemoglobin (નમૂનો)',
      'slot-2': 'નમૂનો: નિશાનવાળું પરિણામ',
      'slot-3': 'નમૂનો: અહેવાલમાં શ્રેણી નથી',
    },
    previewExplanationText:
      'અહીં નિયમ આધારિત શ્રેણી સરખામણી, ચોક્કસ તફાવત, ટકાવારીનો ફેરફાર અને ચકાસી શકાય તેવા સ્રોત દર્શાવાય છે.',
    previewRangeContext:
      'આ તમારા અપલોડ કરેલા .docx દસ્તાવેજમાં છાપેલી સંદર્ભ શ્રેણી સાથે પરિણામની સરખામણી કરે છે.',
    extractionStatusLabels: {
      complete: 'પૂર્ણ',
      partial: 'અપૂર્ણ',
      ambiguous: 'અસ્પષ્ટ',
      failed: 'ચોક્કસ રીતે વાંચી શકાયું નથી',
      unlisted: 'શ્રેણી અહેવાલમાં આપેલી નથી',
    },
    otherEvidenceLabel: 'અહેવાલની અન્ય માહિતી',
    xaiEvidenceLabels: {
      'Extracted value': 'મેળવેલું પરિણામ',
      'Printed unit': 'અહેવાલમાં આપેલું એકમ',
      'Printed interval': 'અહેવાલમાં છાપેલી સંદર્ભ શ્રેણી',
      'Source flag': 'અહેવાલમાં આપેલું નિશાન',
      'Calculated comparison': 'નિયમ આધારિત સરખામણી',
      'Source provenance': 'સ્રોતની વિગતો',
    },
    xaiComparisonLabels: {
      within_range: 'અહેવાલમાં છાપેલી શ્રેણીની અંદર',
      below_range: 'અહેવાલમાં છાપેલી શ્રેણીથી ઓછું',
      above_range: 'અહેવાલમાં છાપેલી શ્રેણીથી વધુ',
      flagged: 'અહેવાલમાં નિશાન નોંધાયેલું છે',
      qualitative_reported: 'ગુણાત્મક પરિણામ નોંધાયેલું છે; આંકડાકીય સરખામણી નથી',
      missing_value: 'પરિણામ આપેલું નથી; સરખામણી ઉપલબ્ધ નથી',
      range_unavailable: 'સરખામણી માટે આંકડાકીય સંદર્ભ શ્રેણી ઉપલબ્ધ નથી',
      uncertain: 'ઉપલબ્ધ માહિતીથી સ્પષ્ટ સરખામણી કરી શકાતી નથી',
    },
    xaiSummaryTemplates: {
      within_range: '{parameter}: {result}, અહેવાલમાં આપેલી સંદર્ભ શ્રેણી ({interval})ની અંદર છે.',
      below_range: '{parameter}: {result}, અહેવાલમાં આપેલી સંદર્ભ શ્રેણી ({interval})થી ઓછું છે.',
      above_range: '{parameter}: {result}, અહેવાલમાં આપેલી સંદર્ભ શ્રેણી ({interval})થી વધુ છે.',
      flagged: '{parameter}: અહેવાલમાં સ્રોતનું નિશાન {flag} નોંધાયેલું છે.',
      qualitative_reported: '{parameter}: ગુણાત્મક પરિણામ {result} અહેવાલ મુજબ દર્શાવ્યું છે; તેની આંકડાકીય સરખામણી કરવામાં આવી નથી.',
      missing_value: '{parameter}: અહેવાલમાં પરિણામ આપેલું નથી; તેને શૂન્ય માનવામાં આવ્યું નથી.',
      range_unavailable: '{parameter}: સરખામણી માટે અહેવાલમાં ઉપયોગી સંદર્ભ શ્રેણી ઉપલબ્ધ નથી.',
      uncertain: '{parameter}: ઉપલબ્ધ પરિણામ અને શ્રેણીથી એક સ્પષ્ટ વર્ગીકરણ નક્કી થતું નથી.',
    },
    deviationLabels: {
      sourceFlag: 'લેબનું નિશાન',
      flagged: 'અહેવાલમાં નિશાનિત',
      belowPrintedRange: 'અહેવાલની છાપેલી શ્રેણીથી ઓછું',
      abovePrintedRange: 'અહેવાલની છાપેલી શ્રેણીથી વધુ',
      belowPrintedThreshold: 'અહેવાલની છાપેલી મર્યાદાથી ઓછું',
      abovePrintedThreshold: 'અહેવાલની છાપેલી મર્યાદાથી વધુ',
    },
    metadataFieldLabels: {
      report_id: 'અહેવાલ ઓળખ નંબર',
      accession_number: 'પ્રયોગશાળા પ્રવેશ નંબર',
      sample_id: 'નમૂના ઓળખ નંબર',
      specimen: 'નમૂનાનો પ્રકાર',
      lab_id: 'લેબ ઓળખ નંબર',
      patient_name: 'દર્દીનું નામ',
      patient_id: 'દર્દી ઓળખ નંબર',
      age: 'ઉંમર',
      sex: 'લિંગ',
      gender: 'લિંગ',
      age_sex: 'ઉંમર / લિંગ',
      date_of_birth: 'જન્મ તારીખ',
      report_date: 'અહેવાલની તારીખ',
      printed_date: 'છાપ્યાની તારીખ',
      collection_date: 'નમૂનો લેવાની તારીખ',
      collection_time: 'નમૂનો લેવાનો સમય',
      received_date: 'મળ્યાની તારીખ',
      doctor_name: 'ડૉક્ટરનું નામ',
      referred_by: 'રેફર કરનાર તબીબ',
      ordering_unit: 'પરીક્ષણ મંગાવનાર વિભાગ',
      verified_by: 'ચકાસનાર',
      authorized_by: 'મંજૂરી આપનાર',
      reviewed_by: 'સમીક્ષા કરનાર',
      reviewed_date: 'સમીક્ષાની તારીખ',
      pathologist: 'પેથોલોજિસ્ટ',
      signature: 'સહી',
      administrative_note: 'વહીવટી નોંધ',
      laboratory_name: 'પ્રયોગશાળાનું નામ',
      facility_name: 'હોસ્પિટલ / કેન્દ્રનું નામ',
      department: 'વિભાગ',
      report_status: 'અહેવાલની સ્થિતિ',
      method: 'પરીક્ષણ પદ્ધતિ',
      investigations: 'તપાસો',
      case_number: 'કેસ નંબર',
      fasting_status: 'ઉપવાસની સ્થિતિ',
      turnaround_time: 'પરીક્ષણ પૂર્ણ થવાનો સમય',
      address: 'સરનામું',
      phone: 'ફોન',
      email: 'ઇમેઇલ',
      page: 'પાનું',
      order_id: 'વિનંતી ઓળખ નંબર',
      visit_id: 'મુલાકાત ઓળખ નંબર',
      bill_number: 'બિલ નંબર',
      invoice_number: 'ઇન્વૉઇસ નંબર',
      note: 'નોંધ',
      disclaimer: 'અસ્વીકરણ',
    },
    fallbackReasonLabels: {
      auth_error: 'AI સેવાની ઓળખ અથવા ગોઠવણીમાં સમસ્યા',
      rate_limit: 'AI સેવાની વિનંતી મર્યાદા પૂર્ણ થઈ',
      timeout: 'AI સેવાના જવાબ માટે સમય સમાપ્ત થયો',
      network_error: 'નેટવર્ક જોડાણમાં સમસ્યા',
      malformed_response: 'AI સેવાનો જવાબ યોગ્ય બંધારણમાં નહોતો',
      validation_rejected: 'સમજૂતી ભાષા, પુરાવા અથવા સુરક્ષા ચકાસણીમાં પાસ થઈ નથી',
      bad_request: 'AI સેવાએ વિનંતી સ્વીકારી નથી',
      upstream_error: 'AI સેવા ઉપલબ્ધ નહોતી',
      unavailable: 'કોઈ સેવાએ માન્ય સમજૂતી આપી નથી',
    },
    cachedFallbackReason: 'પહેલેથી સચવેલી સ્થાનિક વૈકલ્પિક સમજૂતી બતાવવામાં આવે છે.',
    fallbackReasonUnavailable: 'સ્થાનિક વૈકલ્પિક સમજૂતીનું કારણ ઉપલબ્ધ નથી.',
    unknownMetadataField: 'અહેવાલની અન્ય વિગતો',
    unknownExtractionNotice: 'અહેવાલ વાંચન અંગેની વધારાની સૂચનાની સમીક્ષા જરૂરી છે; મૂળ અહેવાલનું લખાણ નીચે ઉપલબ્ધ છે.',
    extractionNoticeTemplates: {
      textBoxesExtracted: 'આ DOCXમાં {count} તરતા લખાણ બોક્સ (w:txbxContent) છે. લખાણ OOXML fallbackથી મેળવ્યું છે, પરંતુ તેનો દૃશ્યક્રમ બદલાઈ શકે છે.',
      textBoxesUnsupported: 'આ DOCXમાં તરતા લખાણ બોક્સ (w:txbxContent) છે, જેને python-docx સીધું વાંચી શકતું નથી.',
      embeddedObjects: 'આ DOCXમાં જોડાયેલા OLE objects છે, જેને આપમેળે મેળવી શકાતા નથી.',
      charts: 'આ DOCXમાં જોડાયેલા charts અથવા diagrams છે; તેમાંથી લેબ પરીક્ષણનાં પરિણામો મેળવી શકાતા નથી.',
      imagesNoOcr: 'આ DOCXમાં ચિત્રો છે; OCRથી ચિત્રનું લખાણ વાંચવાની સુવિધા ઉપલબ્ધ નથી.',
      referenceLegend: 'કોષ્ટક {table}માં સંદર્ભ અથવા cutoffની યાદી દેખાય છે, દર્દીનાં પરીક્ષણ પરિણામો નહીં; તેથી તેને પરિણામો મેળવવામાં સામેલ કર્યું નથી.',
      unrecognizedTable: 'કોષ્ટક {table}નું માળખું ઓળખાયું નથી; તેનું મૂળ લખાણ સાચવ્યું છે.',
      inferredTableHeader: 'કોષ્ટક {table}માં સ્પષ્ટ મથાળાની પંક્તિ નહોતી; કૉલમની ભૂમિકા સાવચેતીથી નક્કી કરી.',
      headerlessExtracted: 'આ પરિણામ મથાળા વિનાના કોષ્ટકમાંથી મેળવ્યું છે; કૉલમનું જોડાણ તપાસો.',
      blankAntibioticEntries: 'એન્ટિબાયોટિક સંવેદનશીલતા પેનલ “{panel}”માં {total}માંથી {missing} પરિણામ અહેવાલમાં ખાલી છે.',
      blankNarrativeFields: '{count} વર્ણન અથવા કલ્ચર ક્ષેત્રમાં ખાલી નોંધો અથવા નમૂનાનું લખાણ છે.',
      boilerplateNarrative: '{count} વર્ણનાત્મક નિવેદનો દર્દીનાં પુષ્ટિ થયેલાં પરિણામોને બદલે પહેલેથી છાપેલું નમૂનાનું લખાણ અથવા સૂચનાઓ હોઈ શકે છે.',
      noReadableText: 'અપલોડ કરેલા DOCXમાં વાંચી શકાય તેવું લખાણ, મથાળું, પાદલેખ અથવા કોષ્ટક નથી.',
      noStructuredRecords: 'લખાણ મેળવ્યું, પરંતુ ગોઠવાયેલા લેબ પરીક્ષણના રેકોર્ડ ઓળખાયા નથી. મેળવેલું સંપૂર્ણ લખાણ સાચવ્યું છે.',
      blankValues: 'સ્રોત અહેવાલમાં {count} પરીક્ષણનાં પરિણામો ખાલી, બાકી અથવા ગેરહાજર છે; કોઈ મૂલ્ય બનાવ્યા વિના તેમને null રાખ્યાં છે.',
      ambiguousRecords: 'અનિશ્ચિત ગોઠવણી અથવા વિરોધાભાસી પુનરાવર્તિત પરિણામોને કારણે {count} પરીક્ષણ રેકોર્ડ અસ્પષ્ટ દર્શાવ્યાં છે.',
      failedRecords: '{count} પરીક્ષણ રેકોર્ડ સ્પષ્ટ રીતે મેળવી શકાયા નથી અને નિષ્ફળ દર્શાવ્યાં છે.',
      conflictingRecords: 'અલગ સ્રોતોમાં “{parameter}” માટે {dimensions}માં વિરોધાભાસ મળ્યો; અનુમાન કર્યા વિના બંને રેકોર્ડ રાખ્યા છે.',
    },
    conflictDimensions: {
      values: 'પરિણામો',
      units: 'એકમો',
      'reference ranges': 'સંદર્ભ શ્રેણીઓ',
      'result flags': 'પરિણામનાં નિશાન',
      'values or units': 'પરિણામો અથવા એકમો',
    },
  },
}

function mergeLocaleCopy(base, extension) {
  return Object.freeze({
    ...base,
    ...extension,
    countLabels: Object.freeze({
      ...base.countLabels,
      ...extension.countLabels,
    }),
  })
}

export const RESULTS_COPY = Object.freeze({
  en: mergeLocaleCopy(ENGLISH, RESULTS_COPY_EXTENSIONS.en),
  hi: mergeLocaleCopy(HINDI, RESULTS_COPY_EXTENSIONS.hi),
  gu: mergeLocaleCopy(GUJARATI, RESULTS_COPY_EXTENSIONS.gu),
})

const RESULTS_PLURAL_LOCALES = Object.freeze({
  en: 'en',
  hi: 'hi',
  gu: 'gu',
})

const SOURCE_FLAG_MEANINGS = Object.freeze({
  hi: Object.freeze({ low: 'कम', high: 'ज़्यादा', normal: 'सामान्य' }),
  gu: Object.freeze({ low: 'ઓછું', high: 'વધુ', normal: 'સામાન્ય' }),
})

export function getResultsCopy(language = 'en') {
  return RESULTS_COPY[language] || RESULTS_COPY.en
}

export function formatResultsCount(language, label, count) {
  const copy = getResultsCopy(language)
  const labels = copy.countLabels[label]
  if (!labels) {
    throw new RangeError(`Unsupported Results count label: ${label}`)
  }

  const pluralLocale = RESULTS_PLURAL_LOCALES[language] || 'en'
  const category = new Intl.PluralRules(pluralLocale).select(count)
  return `${count} ${labels[category] || labels.other}`
}

export function formatSourceFlag(language, rawFlag) {
  if (typeof rawFlag !== 'string' || language === 'en') return rawFlag

  const normalizedFlag = rawFlag.trim().toLowerCase()
  const flagKey =
    normalizedFlag === 'l' || normalizedFlag === 'low'
      ? 'low'
      : normalizedFlag === 'h' || normalizedFlag === 'high'
        ? 'high'
        : normalizedFlag === 'n' || normalizedFlag === 'normal'
          ? 'normal'
          : null
  const meaning = flagKey ? SOURCE_FLAG_MEANINGS[language]?.[flagKey] : null

  return meaning ? `${meaning} (${rawFlag})` : rawFlag
}

function formatTemplate(template, values) {
  return template.replace(/\{(\w+)\}/g, (placeholder, key) =>
    values[key] == null ? placeholder : String(values[key])
  )
}

export function formatXaiSummary(language, status, values) {
  const copy = getResultsCopy(language)
  const template =
    copy.xaiSummaryTemplates[status] || copy.xaiSummaryTemplates.uncertain
  return formatTemplate(template, values)
}

export function formatXaiAppliedRule(language, rule) {
  if (language === 'en' || !rule) return rule
  const copy = getResultsCopy(language)
  const normalized = rule.toLowerCase()
  let key = 'other'

  if (normalized.includes('missing observed value')) key = 'missingValue'
  else if (normalized.includes('observed numeric interval is wholly within')) key = 'intervalWithin'
  else if (normalized.includes('observed interval is below')) key = 'intervalBelow'
  else if (normalized.includes('observed interval is above')) key = 'intervalAbove'
  else if (normalized.includes('numeric interval overlaps')) key = 'intervalOverlap'
  else if (normalized.includes('lower limit ≤ value ≤ upper limit')) key = 'bothLimits'
  else if (normalized.includes('value < lower reference limit')) key = 'lowerLimit'
  else if (normalized.includes('value > upper reference limit')) key = 'upperLimit'
  else if (normalized.includes('exceeds one-sided threshold')) key = 'upperLimit'
  else if (normalized.includes('below one-sided threshold')) key = 'lowerLimit'
  else if (normalized.includes('satisfies one-sided')) key = 'oneSided'
  else if (normalized.includes('source-reported flag')) key = 'sourceFlag'
  else if (normalized.includes('source-reported remark/flag')) key = 'sourceFlag'
  else if (normalized.includes('absent reference interval')) key = 'noReference'
  else if (normalized.includes('unit mismatch')) key = 'unitMismatch'
  else if (normalized.includes('qualitative finding')) key = 'qualitative'
  else if (normalized.includes('qualitative reference')) key = 'qualitativeReference'
  else if (normalized.includes('non-scalar numeric')) key = 'nonScalar'
  else if (normalized.includes('non-numeric reference')) key = 'unsupportedReference'

  return copy.reasoningRuleLabels[key]
}

export function formatXaiInputEvidence(language, evidence) {
  if (language === 'en') return evidence
  const copy = getResultsCopy(language)
  const match = /^([^=]+)=(.*)$/.exec(String(evidence || ''))
  if (!match) return copy.unknownReasoningValue

  const [, key, rawValue] = match
  const label = copy.reasoningInputLabels[key]
  if (!label) return copy.unknownReasoningValue

  let value = rawValue
  if (key === 'Observed' && value === 'null') value = copy.missingInReport
  if (key === 'Unit' && value === 'missing') value = copy.missingInReport
  if (key === 'Reference' && value === 'missing') {
    value = copy.rangeNotListedInReport
  }
  if (key === 'SourceFlag') {
    value =
      value === 'none'
        ? copy.sourceFlagNone
        : formatSourceFlag(language, value)
  }
  if (key === 'ExtractionStatus') {
    value =
      copy.extractionStatusLabels[value] ||
      copy.extractionStatusLabels.failed
  }
  return `${label}: ${value}`
}

export function formatXaiCalculation(language, calculation) {
  if (language === 'en' || !calculation) return calculation
  const copy = getResultsCopy(language)
  if (/^No numeric boundary arithmetic applicable$/i.test(calculation)) {
    return copy.noNumericCalculation
  }
  if (/^Not calculable \(observed value is missing\)$/i.test(calculation)) {
    return copy.missingValueCalculation
  }
  if (/^Observed interval overlaps a reference boundary$/i.test(calculation)) {
    return copy.intervalOverlapCalculation
  }
  if (/\d/.test(calculation)) {
    return calculation
      .replace(/\s+and\s+/gi, ` ${copy.conjunction} `)
      .replace(/\bmargin\b/gi, copy.marginWord || 'margin')
  }
  return copy.unknownReasoningValue
}

export function formatBoundaryMarginLabel(language, calculation) {
  if (!calculation) return ''
  const copy = getResultsCopy(language)
  const unitSuffix =
    calculation.unit && calculation.unit !== '—' ? ` ${calculation.unit}` : ''
  if (language === 'en' && calculation.boundary_margin_label) {
    return calculation.boundary_margin_label
  }
  const marginText = calculation.boundary_margin
    ? `${calculation.boundary_margin}${unitSuffix}`
    : ''
  const template = copy.boundaryMarginTemplates?.[calculation.compared_boundary]
  if (template && marginText && calculation.limit_value) {
    return formatTemplate(template, {
      margin: marginText,
      limit: calculation.limit_value,
    })
  }
  if (language !== 'en') {
    return marginText || copy.boundaryMarginWithin
  }
  return (
    calculation.boundary_margin_label || marginText || copy.boundaryMarginWithin
  )
}

export function formatXaiClassification(language, classification) {
  if (language === 'en') return classification
  const copy = getResultsCopy(language)
  return (
    copy.xaiComparisonLabels[classification] ||
    copy.xaiComparisonLabels.uncertain
  )
}

export function formatDeviationLabel(language, key, rawFlag) {
  const copy = getResultsCopy(language)
  if (key === 'sourceFlag') {
    if (language === 'en') {
      const normalizedFlag = String(rawFlag || '').trim().toLowerCase()
      return ['l', 'low', 'h', 'high'].includes(normalizedFlag)
        ? `Lab Flag: ${rawFlag}`
        : `Flagged: ${rawFlag}`
    }
    return `${copy.deviationLabels.sourceFlag}: ${formatSourceFlag(language, rawFlag)}`
  }
  return copy.deviationLabels[key] || copy.deviationLabels.flagged
}

export function formatMetadataLabel(language, key) {
  const copy = getResultsCopy(language)
  const normalizedKey = String(key)
    .trim()
    .toLowerCase()
    .replace(/[\s-]+/g, '_')
  if (language !== 'en') {
    return copy.metadataFieldLabels[normalizedKey] || copy.unknownMetadataField
  }
  return String(key)
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (character) => character.toUpperCase())
}

export function formatSourceLocation(label, language) {
  if (!label || language === 'en') return label
  const copy = getResultsCopy(language)
  const tableMatch =
    /^(Text Box Table|Nested Table|Table) (\d+), Row (\d+)$/i.exec(label)
  if (tableMatch) {
    const tableType = tableMatch[1].toLowerCase()
    const tableLabel = tableType.startsWith('text box')
      ? copy.sourceLocationTerms.textBoxTable
      : tableType === 'nested table'
        ? copy.sourceLocationTerms.nestedTable
        : copy.sourceLocationTerms.table
    return `${tableLabel} ${tableMatch[2]}, ${copy.sourceLocationTerms.row} ${tableMatch[3]}`
  }

  const sectionMatch =
    /^(Text Box, )?Section (\d+), Paragraph (\d+)$/i.exec(label)
  if (sectionMatch) {
    const prefix = sectionMatch[1]
      ? `${copy.sourceLocationTerms.textBox}, `
      : ''
    return `${prefix}${copy.sourceLocationTerms.section} ${sectionMatch[2]}, ${copy.sourceLocationTerms.paragraph} ${sectionMatch[3]}`
  }

  return copy.sourceLocation
}

export function formatXaiEvidenceItem(language, item, xai) {
  if (language === 'en') return item
  const copy = getResultsCopy(language)
  const rawValue = String(item.value ?? '')
  let value = rawValue

  switch (item.label) {
    case 'Extracted value':
      if (rawValue === 'Blank / Missing (null)') value = copy.blankMissingNull
      break
    case 'Printed unit':
      if (rawValue === 'Missing in report') value = copy.missingInReport
      break
    case 'Printed interval':
      if (rawValue === 'Not listed in report') value = copy.rangeNotListedInReport
      break
    case 'Source flag':
      value =
        rawValue === 'None printed'
          ? copy.sourceFlagNone
          : formatSourceFlag(language, rawValue)
      break
    case 'Calculated comparison':
      value =
        copy.xaiComparisonLabels[xai?.classification] ||
        copy.xaiComparisonLabels.uncertain
      break
    case 'Source provenance': {
      const location = xai?.source_location
        ? formatSourceLocation(xai.source_location, language)
        : copy.documentTextLabel
      const status =
        copy.extractionStatusLabels[xai?.completeness_status] ||
        copy.extractionStatusLabels.failed
      const confidence =
        copy.confidenceLevels[xai?.confidence] || copy.confidenceLevels.unknown
      value = `${location} · ${copy.statusLabel}: ${status} (${confidence} ${copy.confidence})`
      break
    }
    default:
      break
  }

  return {
    ...item,
    label: copy.xaiEvidenceLabels[item.label] || copy.otherEvidenceLabel,
    value,
  }
}

const EXTRACTION_NOTICE_PATTERNS = [
  {
    pattern: /^The DOCX contains (\d+) floating text box\(es\) \(w:txbxContent\); content was extracted via OOXML fallback, though visual layout order may vary\.$/,
    key: 'textBoxesExtracted',
    values: (match) => ({ count: match[1] }),
  },
  {
    pattern: /^The DOCX contains floating text boxes \(w:txbxContent\), which python-docx does not extract natively\.$/,
    key: 'textBoxesUnsupported',
  },
  {
    pattern: /^The DOCX contains embedded OLE objects, which cannot be extracted automatically\.$/,
    key: 'embeddedObjects',
  },
  {
    pattern: /^The DOCX contains embedded charts or diagrams, which cannot be extracted into laboratory parameters\.$/,
    key: 'charts',
  },
  {
    pattern: /^The DOCX contains embedded images; image\/OCR text extraction is not performed\.$/,
    key: 'imagesNoOcr',
  },
  {
    pattern: /^Table (\d+) appears to be a reference\/cutoff legend rather than patient test results and was excluded from parameter extraction\.$/,
    key: 'referenceLegend',
    values: (match) => ({ table: match[1] }),
  },
  {
    pattern: /^Table (\d+) has an unrecognized structure and was preserved in raw text\.$/,
    key: 'unrecognizedTable',
    values: (match) => ({ table: match[1] }),
  },
  {
    pattern: /^Table (\d+) has no explicit header row; column roles were inferred cautiously\.$/,
    key: 'inferredTableHeader',
    values: (match) => ({ table: match[1] }),
  },
  {
    pattern: /^Extracted from headerless table; verify column mapping\.$/,
    key: 'headerlessExtracted',
  },
  {
    pattern: /^Antibiotic sensitivity panel '(.+)' contains (\d+) of (\d+) entry\/entries with blank sensitivity results in the report\.$/,
    key: 'blankAntibioticEntries',
    values: (match) => ({
      panel: match[1],
      missing: match[2],
      total: match[3],
    }),
  },
  {
    pattern: /^(\d+) narrative or culture field\(s\) contain blank entries or template placeholders in the report\.$/,
    key: 'blankNarrativeFields',
    values: (match) => ({ count: match[1] }),
  },
  {
    pattern: /^(\d+) narrative statement\(s\) may reflect pre-printed template boilerplate or instructions rather than confirmed patient results\.$/,
    key: 'boilerplateNarrative',
    values: (match) => ({ count: match[1] }),
  },
  {
    pattern: /^The uploaded (?:DOCX )?document contains no readable paragraph, header, footer, or table text\.$/,
    key: 'noReadableText',
  },
  {
    pattern: /^Document text was extracted, but no structured laboratory parameter records were identified\. Full extracted text is preserved\.$/,
    key: 'noStructuredRecords',
  },
  {
    pattern: /^(\d+) parameter record\(s\) have blank, pending, or missing observed values in the source document \(preserved as null without fabrication\)\.$/,
    key: 'blankValues',
    values: (match) => ({ count: match[1] }),
  },
  {
    pattern: /^(\d+) parameter record\(s\) marked as ambiguous due to uncertain layout or conflicting duplicates\.$/,
    key: 'ambiguousRecords',
    values: (match) => ({ count: match[1] }),
  },
  {
    pattern: /^(\d+) parameter record\(s\) could not be extracted cleanly and were marked failed\.$/,
    key: 'failedRecords',
    values: (match) => ({ count: match[1] }),
  },
  {
    pattern: /^Conflicting (.+) detected for '(.+)' across sources; both retained without guessing\.$/,
    key: 'conflictingRecords',
    values: (match, copy) => ({
      dimensions: match[1]
        .split(', ')
        .map((dimension) => copy.conflictDimensions[dimension] || copy.conflictDimensions['values or units'])
        .join(', '),
      parameter: match[2],
    }),
  },
]

export function formatExtractionNotice(language, notice) {
  if (language === 'en') return notice
  const copy = getResultsCopy(language)
  for (const { pattern, key, values } of EXTRACTION_NOTICE_PATTERNS) {
    const match = pattern.exec(notice)
    if (match) {
      return formatTemplate(
        copy.extractionNoticeTemplates[key],
        values ? values(match, copy) : {}
      )
    }
  }
  return copy.unknownExtractionNotice
}

export function formatFallbackReason(language, reason) {
  if (!reason || language === 'en') return reason
  const copy = getResultsCopy(language)
  if (reason.toLowerCase().includes('served from cached fallback')) {
    return copy.cachedFallbackReason
  }
  const category = /^([a-z_]+)(?::|$)/i.exec(reason)?.[1]?.toLowerCase()
  return (
    copy.fallbackReasonLabels[category] || copy.fallbackReasonUnavailable
  )
}
