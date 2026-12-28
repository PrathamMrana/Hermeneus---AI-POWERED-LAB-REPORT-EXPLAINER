const ENGLISH = {
  intelligence: {
    pipeline: 'HERMENEUS REPORT WORKFLOW',
    newPrivateVault: 'NEW PRIVATE ACCOUNT',
    docxJson: 'REPORT → JSON',
    parserLabel: 'python-docx parser',
    accountAccess: 'account access',
    stages: [
      {
        title: '01 · Structure scan',
        rows: [
          ['Test name column', '[Parameter slot A]'],
          ['Result cell', '[Number + unit]'],
          ['Reference interval', '[Range from lab report]'],
        ],
      },
      {
        title: '02 · Data organization',
        rows: [
          ['Table row matching', 'Mapped using headers'],
          ['Missing cells', 'Kept as missing'],
          ['Template text', 'Kept separate'],
        ],
      },
      {
        title: '03 · Private report storage',
        rows: [
          ['Account ownership', 'Linked to your account'],
          ['Browser storage', 'Medical data not stored locally'],
          ['Access control', 'Checked by the server'],
        ],
      },
    ],
    cards: [
      ['Test result', 'Value and unit kept separate', 'Complete'],
      ['Missing report cell', 'Missing value preserved safely', 'Partial'],
      ['Account boundary', 'Only your account can access', 'Private'],
    ],
    previewStage: 'Preview workflow stage',
    workflowSummary: 'Lab report → organized results → explanations',
    privacyTitle: 'Private account and report access',
    privacyBadge: 'SECURE SESSION',
    privacyDetails: [
      'Signed sessions use protected HttpOnly cookies and are not saved in browser storage.',
      'Each uploaded report is linked to your account and access is checked by the server.',
      'Uploaded medical documents do not have public download links.',
    ],
    educationTitle: 'Educational report tool',
    educationDetails:
      'Hermeneus organizes laboratory reports and provides educational explanations. It does not diagnose or give medical advice.',
  },
  registration: {
    steps: 'STEPS',
    securityLine: 'Protected session · Private account',
    workflowLine: 'Report → extracted results → organized information',
    captions: {
      idle: {
        pill: 'COMPANION · READY',
        title: 'Your report companion',
        desc: 'Organizes laboratory report information for private, educational review.',
      },
      'name-focus': {
        pill: 'COMPANION · ACCOUNT',
        title: 'Your private workspace',
        desc: 'Your account keeps its uploaded reports separate from other accounts.',
      },
      'email-focus': {
        pill: 'COMPANION · EMAIL',
        title: 'Account email',
        desc: 'Your email is used to identify your account when you sign in.',
      },
      'password-focus': {
        pill: 'COMPANION · PASSWORD PRIVACY',
        title: 'Private password entry',
        desc: 'Your password is protected by the server and is not shown in this animation.',
      },
      'weak-password': {
        pill: 'COMPANION · PASSWORD TIP',
        title: 'Use a stronger password',
        desc: 'Use at least 8 characters with a letter and a number.',
      },
      'password-valid': {
        pill: 'COMPANION · PASSWORD READY',
        title: 'Password requirements met',
        desc: 'Your password meets the account creation requirements.',
      },
      'passwords-match': {
        pill: 'COMPANION · CONFIRMED',
        title: 'Passwords match',
        desc: 'The confirmation matches the password you entered.',
      },
      'passwords-mismatch': {
        pill: 'COMPANION · CHECK PASSWORD',
        title: 'Passwords do not match',
        desc: 'Check that both password fields contain the same password.',
      },
      'form-invalid': {
        pill: 'COMPANION · CHECK FORM',
        title: 'Review the highlighted field',
        desc: 'Correct the form hint before creating your account.',
      },
      submitting: {
        pill: 'COMPANION · CREATING ACCOUNT',
        title: 'Preparing your private workspace',
        desc: 'Your account is being created. Please wait…',
      },
      success: {
        pill: 'COMPANION · READY',
        title: 'Workspace is ready',
        desc: 'Welcome to Hermeneus. Opening your dashboard…',
      },
    },
  },
  character: {
    alt: 'Animated report companion illustrating private account setup',
    ready: 'READY ✓',
    mismatch: 'NO MATCH',
    matched: 'MATCH ✓',
    guarded: 'PRIVATE',
    default: 'READY',
    accountReady: '✓ ACCOUNT READY',
    keysSynced: '✓ MATCHED',
  },
}

const HINDI = {
  intelligence: {
    pipeline: 'HERMENEUS रिपोर्ट प्रक्रिया',
    newPrivateVault: 'नया निजी खाता',
    docxJson: 'REPORT → JSON',
    parserLabel: 'python-docx पार्सर',
    accountAccess: 'खाते की पहुँच',
    stages: [
      {
        title: '01 · बनावट की जाँच',
        rows: [
          ['जाँच के नाम का कॉलम', '[जाँच का स्थान A]'],
          ['परिणाम वाला सेल', '[संख्या + इकाई]'],
          ['संदर्भ सीमा', '[लैब रिपोर्ट की सीमा]'],
        ],
      },
      {
        title: '02 · जानकारी व्यवस्थित करना',
        rows: [
          ['तालिका की पंक्ति मिलान', 'शीर्षकों से मिलान'],
          ['खाली सेल', 'खाली ही रखे जाते हैं'],
          ['टेम्पलेट का पाठ', 'अलग रखा जाता है'],
        ],
      },
      {
        title: '03 · निजी रिपोर्ट संग्रहण',
        rows: [
          ['खाते का स्वामित्व', 'आपके खाते से जुड़ा'],
          ['ब्राउज़र संग्रहण', 'चिकित्सकीय डेटा यहाँ सहेजा नहीं जाता'],
          ['पहुँच नियंत्रण', 'सर्वर जाँचता है'],
        ],
      },
    ],
    cards: [
      ['जाँच का परिणाम', 'परिणाम और इकाई अलग रखे जाते हैं', 'पूरा'],
      ['रिपोर्ट का खाली सेल', 'खाली परिणाम सुरक्षित रखा जाता है', 'आंशिक'],
      ['खाते की सीमा', 'पहुँच केवल आपके खाते को', 'निजी'],
    ],
    previewStage: 'प्रक्रिया का चरण देखें',
    workflowSummary: 'लैब रिपोर्ट → व्यवस्थित परिणाम → व्याख्याएँ',
    privacyTitle: 'निजी खाता और रिपोर्ट पहुँच',
    privacyBadge: 'सुरक्षित सत्र',
    privacyDetails: [
      'साइन किए गए सत्र सुरक्षित HttpOnly कुकी में रहते हैं, ब्राउज़र स्टोरेज में नहीं।',
      'हर अपलोड की गई रिपोर्ट आपके खाते से जुड़ी होती है और सर्वर पहुँच की जाँच करता है।',
      'अपलोड किए गए चिकित्सकीय दस्तावेज़ों के सार्वजनिक डाउनलोड लिंक नहीं होते।',
    ],
    educationTitle: 'शैक्षिक रिपोर्ट टूल',
    educationDetails:
      'Hermeneus लैब रिपोर्ट की जानकारी व्यवस्थित करता है और शैक्षिक व्याख्याएँ देता है। यह निदान या चिकित्सकीय सलाह नहीं देता।',
  },
  registration: {
    steps: 'चरण',
    securityLine: 'सुरक्षित सत्र · निजी खाता',
    workflowLine: 'रिपोर्ट → निकाले गए परिणाम → व्यवस्थित जानकारी',
    captions: {
      idle: {
        pill: 'सहायक · तैयार',
        title: 'आपका रिपोर्ट सहायक',
        desc: 'निजी और शैक्षिक समीक्षा के लिए लैब रिपोर्ट की जानकारी व्यवस्थित करता है।',
      },
      'name-focus': {
        pill: 'सहायक · खाता',
        title: 'आपका निजी कार्यक्षेत्र',
        desc: 'आपका खाता आपकी अपलोड की गई रिपोर्टों को अन्य खातों से अलग रखता है।',
      },
      'email-focus': {
        pill: 'सहायक · ईमेल',
        title: 'खाते का ईमेल',
        desc: 'साइन इन करते समय ईमेल से आपका खाता पहचाना जाता है।',
      },
      'password-focus': {
        pill: 'सहायक · पासवर्ड गोपनीयता',
        title: 'निजी पासवर्ड प्रविष्टि',
        desc: 'आपका पासवर्ड सर्वर पर सुरक्षित रहता है और इस एनिमेशन में नहीं दिखता।',
      },
      'weak-password': {
        pill: 'सहायक · पासवर्ड सुझाव',
        title: 'मज़बूत पासवर्ड चुनें',
        desc: 'कम से कम 8 अक्षर, एक अक्षर और एक अंक इस्तेमाल करें।',
      },
      'password-valid': {
        pill: 'सहायक · पासवर्ड तैयार',
        title: 'पासवर्ड की शर्तें पूरी हैं',
        desc: 'आपका पासवर्ड खाता बनाने की आवश्यक शर्तें पूरी करता है।',
      },
      'passwords-match': {
        pill: 'सहायक · पुष्टि हुई',
        title: 'पासवर्ड मेल खाते हैं',
        desc: 'पुष्टि वाले खाने में वही पासवर्ड है।',
      },
      'passwords-mismatch': {
        pill: 'सहायक · पासवर्ड जाँचें',
        title: 'पासवर्ड मेल नहीं खाते',
        desc: 'दोनों पासवर्ड वाले खानों में एक ही पासवर्ड है, यह जाँचें।',
      },
      'form-invalid': {
        pill: 'सहायक · फ़ॉर्म जाँचें',
        title: 'चिह्नित फ़ील्ड की समीक्षा करें',
        desc: 'खाता बनाने से पहले फ़ॉर्म में दिखाया गया निर्देश ठीक करें।',
      },
      submitting: {
        pill: 'सहायक · खाता बन रहा है',
        title: 'निजी कार्यक्षेत्र तैयार हो रहा है',
        desc: 'आपका खाता बनाया जा रहा है। कृपया प्रतीक्षा करें…',
      },
      success: {
        pill: 'सहायक · तैयार',
        title: 'कार्यक्षेत्र तैयार है',
        desc: 'Hermeneus में आपका स्वागत है। डैशबोर्ड खुल रहा है…',
      },
    },
  },
  character: {
    alt: 'निजी खाता बनाने की प्रक्रिया दिखाता रिपोर्ट सहायक',
    ready: 'तैयार ✓',
    mismatch: 'मेल नहीं',
    matched: 'मेल ✓',
    guarded: 'निजी',
    default: 'तैयार',
    accountReady: '✓ खाता तैयार',
    keysSynced: '✓ मेल हुआ',
  },
}

const GUJARATI = {
  intelligence: {
    pipeline: 'HERMENEUS અહેવાલ પ્રક્રિયા',
    newPrivateVault: 'નવું ખાનગી ખાતું',
    docxJson: 'REPORT → JSON',
    parserLabel: 'python-docx પાર્સર',
    accountAccess: 'ખાતાની પહોંચ',
    stages: [
      {
        title: '01 · માળખાની ચકાસણી',
        rows: [
          ['પરીક્ષણના નામની કૉલમ', '[પરીક્ષણનું સ્થાન A]'],
          ['પરિણામનો સેલ', '[સંખ્યા + એકમ]'],
          ['સંદર્ભ શ્રેણી', '[લેબ અહેવાલની શ્રેણી]'],
        ],
      },
      {
        title: '02 · માહિતી ગોઠવવી',
        rows: [
          ['કોષ્ટકની પંક્તિનું જોડાણ', 'શીર્ષકો મુજબ જોડાણ'],
          ['ખાલી સેલ', 'ખાલી તરીકે જ રાખવામાં આવે છે'],
          ['ટેમ્પલેટનું લખાણ', 'અલગ રાખવામાં આવે છે'],
        ],
      },
      {
        title: '03 · ખાનગી અહેવાલ સંગ્રહ',
        rows: [
          ['ખાતાની માલિકી', 'તમારા ખાતા સાથે જોડાયેલ'],
          ['બ્રાઉઝર સંગ્રહ', 'તબીબી ડેટા અહીં સંગ્રહાતો નથી'],
          ['પ્રવેશ નિયંત્રણ', 'સર્વર દ્વારા ચકાસાયેલ'],
        ],
      },
    ],
    cards: [
      ['પરીક્ષણનું પરિણામ', 'પરિણામ અને એકમ અલગ રાખવામાં આવે છે', 'પૂર્ણ'],
      ['અહેવાલનો ખાલી સેલ', 'ખાલી પરિણામ સુરક્ષિત રીતે જળવાય છે', 'આંશિક'],
      ['ખાતાની સીમા', 'માત્ર તમારા ખાતાને પ્રવેશ', 'ખાનગી'],
    ],
    previewStage: 'પ્રક્રિયાનું પગલું જુઓ',
    workflowSummary: 'લેબ અહેવાલ → ગોઠવેલા પરિણામો → સમજૂતીઓ',
    privacyTitle: 'ખાનગી ખાતું અને અહેવાલનો પ્રવેશ',
    privacyBadge: 'સુરક્ષિત સત્ર',
    privacyDetails: [
      'સહી કરેલા સત્રો સુરક્ષિત HttpOnly કૂકીઝમાં રહે છે; બ્રાઉઝર સ્ટોરેજમાં નહીં.',
      'દરેક અપલોડ કરેલો અહેવાલ તમારા ખાતા સાથે જોડાય છે અને સર્વર પ્રવેશની ચકાસણી કરે છે.',
      'અપલોડ કરેલા તબીબી દસ્તાવેજોની જાહેર ડાઉનલોડ લિંક હોતી નથી.',
    ],
    educationTitle: 'શૈક્ષણિક અહેવાલ સાધન',
    educationDetails:
      'Hermeneus લેબ અહેવાલની માહિતીને ગોઠવે છે અને શૈક્ષણિક સમજૂતીઓ આપે છે. તે નિદાન કે તબીબી સલાહ આપતું નથી.',
  },
  registration: {
    steps: 'પગલાં',
    securityLine: 'સુરક્ષિત સત્ર · ખાનગી ખાતું',
    workflowLine: 'અહેવાલ → કાઢેલા પરિણામો → ગોઠવેલી માહિતી',
    captions: {
      idle: {
        pill: 'સહાયક · તૈયાર',
        title: 'તમારો અહેવાલ સહાયક',
        desc: 'ખાનગી અને શૈક્ષણિક સમીક્ષા માટે લેબ અહેવાલની માહિતી ગોઠવે છે.',
      },
      'name-focus': {
        pill: 'સહાયક · ખાતું',
        title: 'તમારું ખાનગી કાર્યસ્થળ',
        desc: 'તમારું ખાતું તમારા અપલોડ કરેલા અહેવાલોને અન્ય ખાતાથી અલગ રાખે છે.',
      },
      'email-focus': {
        pill: 'સહાયક · ઇમેઇલ',
        title: 'ખાતાનું ઇમેઇલ',
        desc: 'સાઇન ઇન કરતી વખતે તમારા ખાતાને ઓળખવા માટે ઇમેઇલ વપરાય છે.',
      },
      'password-focus': {
        pill: 'સહાયક · પાસવર્ડ ગોપનીયતા',
        title: 'ખાનગી પાસવર્ડ પ્રવેશ',
        desc: 'તમારો પાસવર્ડ સર્વર પર સુરક્ષિત છે અને આ એનિમેશનમાં દેખાતો નથી.',
      },
      'weak-password': {
        pill: 'સહાયક · પાસવર્ડ સૂચન',
        title: 'વધુ મજબૂત પાસવર્ડ વાપરો',
        desc: 'ઓછામાં ઓછા 8 અક્ષરો સાથે એક અક્ષર અને એક આંકડો વાપરો.',
      },
      'password-valid': {
        pill: 'સહાયક · પાસવર્ડ તૈયાર',
        title: 'પાસવર્ડની જરૂરિયાતો પૂર્ણ',
        desc: 'તમારો પાસવર્ડ ખાતું બનાવવા માટેની જરૂરિયાતો પૂર્ણ કરે છે.',
      },
      'passwords-match': {
        pill: 'સહાયક · પુષ્ટિ થઈ',
        title: 'પાસવર્ડ મેળ ખાય છે',
        desc: 'પુષ્ટિના ખાને દાખલ કરેલો પાસવર્ડ મેળ ખાય છે.',
      },
      'passwords-mismatch': {
        pill: 'સહાયક · પાસવર્ડ તપાસો',
        title: 'પાસવર્ડ મેળ ખાતા નથી',
        desc: 'બંને પાસવર્ડના ખાનામાં એક જ પાસવર્ડ છે તેની ખાતરી કરો.',
      },
      'form-invalid': {
        pill: 'સહાયક · ફોર્મ તપાસો',
        title: 'હાઇલાઇટ કરેલા ક્ષેત્રની સમીક્ષા કરો',
        desc: 'ખાતું બનાવતા પહેલાં ફોર્મની સૂચના સુધારો.',
      },
      submitting: {
        pill: 'સહાયક · ખાતું બની રહ્યું છે',
        title: 'ખાનગી કાર્યસ્થળ તૈયાર થઈ રહ્યું છે',
        desc: 'તમારું ખાતું બની રહ્યું છે. કૃપા કરીને રાહ જુઓ…',
      },
      success: {
        pill: 'સહાયક · તૈયાર',
        title: 'કાર્યસ્થળ તૈયાર છે',
        desc: 'Hermeneusમાં આપનું સ્વાગત છે. ડેશબોર્ડ ખૂલી રહ્યું છે…',
      },
    },
  },
  character: {
    alt: 'ખાનગી ખાતું બનાવવાની પ્રક્રિયા દર્શાવતો અહેવાલ સહાયક',
    ready: 'તૈયાર ✓',
    mismatch: 'મેળ નથી',
    matched: 'મેળ ✓',
    guarded: 'ખાનગી',
    default: 'તૈયાર',
    accountReady: '✓ ખાતું તૈયાર',
    keysSynced: '✓ મેળ થયો',
  },
}

export const AUTH_VISUAL_COPY = Object.freeze({
  en: ENGLISH,
  hi: HINDI,
  gu: GUJARATI,
})

export function getAuthVisualCopy(language = 'en') {
  return AUTH_VISUAL_COPY[language] || AUTH_VISUAL_COPY.en
}
