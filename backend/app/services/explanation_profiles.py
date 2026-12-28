"""Curated multilingual (English, Hindi, Gujarati) unit decoders, panel notes, and parameter-specific biological profiles."""

from __future__ import annotations

import re

UNIT_EXPLANATIONS: list[tuple[re.Pattern[str], dict[str, str]]] = [
    (
        re.compile(r"^g\s*/\s*dl$|^gm?\s*%$", re.I),
        {
            "en": "grams per deciliter (g/dL): how many grams of this substance are inside 1 deciliter of blood (one deciliter equals 100 milliliters, roughly half a small glass).",
            "hi": "ग्राम प्रति डेसीलीटर (g/dL): खून के 1 डेसीलीटर (100 मिलीलीटर, लगभग आधा छोटा गिलास) में इस पदार्थ के कितने ग्राम मौजूद हैं।",
            "gu": "ગ્રામ પ્રતિ ડેસિલીટર (g/dL): લોહીના 1 ડેસિલીટર (100 મિલીલીટર, અંદાજે અડધો નાનો ગ્લાસ) માં આ પદાર્થના કેટલા ગ્રામ છે.",
        },
    ),
    (
        re.compile(r"^g\s*/\s*l$", re.I),
        {
            "en": "grams per liter (g/L): measures how many grams of protein or substance are dissolved in 1 full liter of blood liquid.",
            "hi": "ग्राम प्रति लीटर (g/L): 1 लीटर रक्त तरल में घुले प्रोटीन या पदार्थ के ग्राम की मात्रा दर्शाता है।",
            "gu": "ગ્રામ પ્રતિ લિટર (g/L): 1 લિટર લોહીના પ્રવાહીમાં ઓગળેલા પ્રોટીન કે પદાર્થના ગ્રામ દર્શાવે છે.",
        },
    ),
    (
        re.compile(r"^mg\s*/\s*dl$|^mg\s*%$", re.I),
        {
            "en": "milligrams per deciliter (mg/dL): a weight concentration showing thousandths of a gram of this substance dissolved in 100 milliliters (1 deciliter) of liquid.",
            "hi": "मिलीग्राम प्रति डेसीलीटर (mg/dL): 100 मिलीलीटर (1 डेसीलीटर) द्रव में घुले इस पदार्थ का वजन मिलीग्राम (ग्राम का हज़ारवां हिस्सा) में दर्शाता है।",
            "gu": "મિલિગ્રામ પ્રતિ ડેસિલીટર (mg/dL): 100 મિલીલીટર (1 ડેસિલીટર) પ્રવાહીમાં ઓગળેલા આ પદાર્થનું વજન મિલિગ્રામમાં (ગ્રામનો હજારમો ભાગ) દર્શાવે છે.",
        },
    ),
    (
        re.compile(r"^mg\s*/\s*l$", re.I),
        {
            "en": "milligrams per liter (mg/L): counts milligrams of a protein or marker dissolved in 1 liter of liquid (ten times smaller than mg/dL).",
            "hi": "मिलीग्राम प्रति लीटर (mg/L): 1 लीटर द्रव में घुले किसी प्रोटीन या मार्कर के मिलीग्राम को दर्शाता है।",
            "gu": "મિલિગ્રામ પ્રતિ લિટર (mg/L): 1 લિટર પ્રવાહીમાં ઓગળેલા પ્રોટીન કે માર્કરનું પ્રમાણ મિલિગ્રામમાં દર્શાવે છે.",
        },
    ),
    (
        re.compile(r"^(?:i?u)\s*/\s*l$", re.I),
        {
            "en": "units per liter (U/L or IU/L): measures enzyme chemical activity—how strongly an enzyme works inside 1 liter of fluid, rather than its weight.",
            "hi": "यूनिट प्रति लीटर (U/L या IU/L): यह वजन नहीं, बल्कि 1 लीटर द्रव में एंज़ाइम की रासायनिक सक्रियता (काम करने की दर) मापता है।",
            "gu": "યુનિટ પ્રતિ લિટર (U/L અથવા IU/L): આ વજન નહીં પરંતુ 1 લિટર પ્રવાહીમાં એન્ઝાઇમની રાસાયણિક સક્રિયતા (કાર્ય કરવાની ગતિ) માપે છે.",
        },
    ),
    (
        re.compile(r"^(?:(?:µ|μ|u|m)iu\s*/\s*ml|miu\s*/\s*l|uiu\s*/\s*ml)$", re.I),
        {
            "en": "micro-international units per milliliter (µIU/mL) or mIU/L: a tiny hormone-activity measurement inside circulating blood.",
            "hi": "माइक्रो-इंटरनेशनल यूनिट प्रति मिलीलीटर (µIU/mL या mIU/L): खून में हार्मोन की अत्यंत सूक्ष्म सक्रियता को दर्शाता है।",
            "gu": "માઇક્રો-ઇન્ટરનેશનલ યુનિટ પ્રતિ મિલીલીટર (µIU/mL કે mIU/L): લોહીમાં હોર્મોનની અત્યંત સૂક્ષ્મ સક્રિયતા દર્શાવે છે.",
        },
    ),
    (
        re.compile(r"^ng\s*/\s*(?:dl|ml)$|^pg\s*/\s*ml$|^(?:µ|μ|u|mc)g\s*/\s*(?:dl|ml)$", re.I),
        {
            "en": "nanograms, picograms, or micrograms per volume (ng/dL, ng/mL, pg/mL, µg/dL): extremely tiny hormone, vitamin, or mineral weights in each measured fluid volume.",
            "hi": "नैनोग्राम, पिकोग्राम या माइक्रोग्राम प्रति आयतन (ng/dL, ng/mL, pg/mL, µg/dL): खून की निश्चित मात्रा में हार्मोन, विटामिन या खनिज का अत्यंत सूक्ष्म वजन।",
            "gu": "નેનોગ્રામ, પિકોગ્રામ કે માઇક્રોગ્રામ પ્રતિ જથ્થો (ng/dL, ng/mL, pg/mL, µg/dL): લોહીના ચોક્કસ જથ્થામાં હોર્મોન, વિટામિન કે ખનિજનું સૂક્ષ્મ વજન.",
        },
    ),
    (
        re.compile(r"^fl$", re.I),
        {
            "en": "femtoliters (fL): an ultra-tiny volume measurement (quadrillionths of a liter) showing the average physical size of a single cell.",
            "hi": "फेम्टोलीटर (fL): अत्यंत सूक्ष्म आयतन की इकाई जो एक अकेली कोशिका के औसत आकार को मापती है।",
            "gu": "ફેમ્ટોલિટર (fL): અત્યંત સૂક્ષ્મ કદનો એકમ જે એક કોષનું સરેરાશ કદ માપે છે.",
        },
    ),
    (
        re.compile(r"^pg$", re.I),
        {
            "en": "picograms (pg): a trillionth of a gram—here showing the average weight of hemoglobin protein carried inside a single red blood cell.",
            "hi": "पिकोग्राम (pg): ग्राम का अति सूक्ष्म हिस्सा—जो एक अकेली लाल रक्त कोशिका के भीतर मौजूद हीमोग्लोबिन का औसत वजन बताता है।",
            "gu": "પિકોગ્રામ (pg): ગ્રામનો અતિ સૂક્ષ્મ ભાગ—જે એક લાલ રક્તકણની અંદર રહેલા હિમોગ્લોબિનનું સરેરાશ વજન દર્શાવે છે.",
        },
    ),
    (
        re.compile(r"^%$|^percent$", re.I),
        {
            "en": "percent (%): how many parts out of 100 are made up of this measured cell share, volume fraction, or attached marker.",
            "hi": "प्रतिशत (%): 100 भागों में से कितने भाग इस कोशिका प्रकार, आयतन या चिह्न से बने हैं।",
            "gu": "ટકાવારી (%): 100 ભાગમાંથી કેટલા ભાગ આ કોષ પ્રકાર, કદ અથવા ઘટકથી બનેલા છે.",
        },
    ),
    (
        re.compile(
            r"^(?:(?:x\s*)?10[\^*]?3\s*/\s*(?:µl|μl|ul)|(?:x\s*)?10[\^*]?9\s*/\s*l|k\s*/\s*[µμu]l|thou(?:sand)?\s*/\s*[µμu]l|cells?\s*/\s*(?:µl|μl|ul|cumm|cmm|cu\.?\s*mm|mm3))$",
            re.I,
        ),
        {
            "en": "thousands per microliter (10^3/µL, K/µL, or 10^9/L) / cells per cubic millimeter: counts cells in a tiny microliter drop of blood (pinhead size); each 1 unit of 10^3/µL means 1,000 cells.",
            "hi": "हज़ार प्रति माइक्रोलीटर (10^3/µL या 10^9/L): खून की एक अत्यंत छोटी बूंद (1 माइक्रोलीटर) में हजारों कोशिकाओं की गिनती—हर 1 इकाई का अर्थ 1,000 कोशिकाएँ हैं।",
            "gu": "હજાર પ્રતિ માઇક્રોલિટર (10^3/µL અથવા 10^9/L): લોહીના અત્યંત નાના ટીપા (1 માઇક્રોલિટર) માં હજારો કોષોની ગણતરી—દરેક 1 એકમ એટલે 1,000 કોષો.",
        },
    ),
    (
        re.compile(r"^(?:(?:x\s*)?10[\^*]?6\s*/\s*(?:µl|μl|ul)|(?:x\s*)?10[\^*]?12\s*/\s*l|mill(?:ion)?\s*/\s*[µμu]l|m\s*/\s*[µμu]l)$", re.I),
        {
            "en": "millions per microliter (10^6/µL or 10^12/L): counts millions of cells in each tiny microliter drop of blood (for example, 4.65 means 4.65 million cells per microliter).",
            "hi": "दस लाख प्रति माइक्रोलीटर (10^6/µL या 10^12/L): खून की एक छोटी बूंद (1 माइक्रोलीटर) में लाखों कोशिकाओं की गिनती बताता है।",
            "gu": "મિલિયન પ્રતિ માઇક્રોલિટર (10^6/µL અથવા 10^12/L): લોહીના એક નાના ટીપા (1 માઇક્રોલિટર) માં લાખો કોષોની સંખ્યા દર્શાવે છે.",
        },
    ),
    (
        re.compile(r"^(?:mmol|meq|µmol|umol|mcmol|nmol|pmol)\s*/\s*l$", re.I),
        {
            "en": "moles or milliequivalents per liter (mmol/L, mEq/L, µmol/L, nmol/L, pmol/L): counts dissolved chemical particles or electrical charge balance inside 1 liter of fluid.",
            "hi": "मोल या मिली-इक्विवैलेंट प्रति लीटर (mmol/L, mEq/L, µmol/L, nmol/L): 1 लीटर खून में घुले रासायनिक कणों या विद्युत संतुलन की संख्या मापता है।",
            "gu": "મોલ અથવા મિલી-ઇક્વિવેલેન્ટ પ્રતિ લિટર (mmol/L, mEq/L, µmol/L, nmol/L): 1 લિટર લોહીમાં ઓગળેલા રાસાયણિક કણો કે વિદ્યુત સંતુલન માપે છે.",
        },
    ),
    (
        re.compile(r"^ml\s*/\s*min\s*/\s*1\.73\s*m", re.I),
        {
            "en": "milliliters per minute per 1.73 m²: estimates how many milliliters of blood plasma the kidneys filter every minute, scaled to an average adult body surface area.",
            "hi": "मिलीलीटर प्रति मिनट प्रति 1.73 वर्ग मीटर: यह अनुमान लगाता है कि गुर्दे हर मिनट कितने मिलीलीटर रक्त तरल साफ़ करते हैं।",
            "gu": "મિલીલીટર પ્રતિ મિનિટ પ્રતિ 1.73 ચોરસ મીટર: કિડની દર મિનિટે કેટલા મિલીલીટર લોહીનું પ્રવાહી ગાળે છે તેનો અંદાજ બતાવે છે.",
        },
    ),
    (
        re.compile(r"^mm\s*/\s*(?:1st\s*)?hr$|^mm\s*/\s*h$", re.I),
        {
            "en": "millimeters per hour (mm/hr): measures how many millimeters red blood cells settle downward inside a vertical glass tube during 1 hour.",
            "hi": "मिलीमीटर प्रति घंटा (mm/hr): एक खड़ी परखनली में 1 घंटे के भीतर लाल रक्त कोशिकाएँ कितने मिलीमीटर नीचे बैठती हैं, यह मापता है।",
            "gu": "મિલિમીટર પ્રતિ કલાક (mm/hr): ઊભી કાચની ટ્યુબમાં 1 કલાકમાં લાલ રક્તકણો કેટલા મિલિમીટર નીચે બેસે છે તે માપે છે.",
        },
    ),
    (
        re.compile(r"^s(?:ec(?:onds?)?)?$", re.I),
        {
            "en": "seconds (sec): measures exact time in seconds needed for a plasma clotting reaction to form a fibrin clot in the laboratory.",
            "hi": "सेकंड (sec): प्रयोगशाला में रक्त का थक्का बनने की प्रक्रिया पूरी होने में लगने वाला सटीक समय सेकंड में दर्शाता है।",
            "gu": "સેકન્ડ (sec): પ્રયોગશાળામાં લોહી ગંઠાવાની પ્રક્રિયા પૂર્ણ થવામાં લાગતો ચોક્કસ સમય સેકન્ડમાં દર્શાવે છે.",
        },
    ),
    (
        re.compile(r"^mosm\s*/\s*kg$", re.I),
        {
            "en": "milliosmoles per kilogram (mOsm/kg): measures dissolved solute concentration (water-vs-particle balance) in blood or urine.",
            "hi": "मिलीऑस्मोल प्रति किलोग्राम (mOsm/kg): खून या मूत्र में पानी के सापेक्ष घुले कणों की सांद्रता मापता है।",
            "gu": "મિલિઓસ્મોલ પ્રતિ કિલોગ્રામ (mOsm/kg): લોહી કે મૂત્રમાં પાણીની સરખામણીએ ઓગળેલા કણોનું પ્રમાણ માપે છે.",
        },
    ),
    (
        re.compile(r"^/?hpf$", re.I),
        {
            "en": "per high-power field (/HPF): counts microscopic cells visible inside one zoomed-in high-magnification microscope view of a urine sample.",
            "hi": "प्रति हाई-पावर फ़ील्ड (/HPF): माइक्रोस्कोप के उच्च ज़ूम पर मूत्र के एक दृश्य क्षेत्र में दिखने वाली कोशिकाओं की संख्या बताता है।",
            "gu": "પ્રતિ હાઇ-પાવર ફીલ્ડ (/HPF): માઇક્રોસ્કોપના વધુ ઝૂમ હેઠળ મૂત્રના એક દૃશ્યમાં દેખાતા કોષોની સંખ્યા દર્શાવે છે.",
        },
    ),
]


PANEL_RELATIONSHIP_NOTES: dict[str, dict[str, str]] = {
    "Red Blood Cell & Hemoglobin Indices": {
        "en": "Together, hemoglobin, RBC count, hematocrit, MCV, MCH, MCHC, and RDW evaluate red-cell numbers, size, size variation, and oxygen-carrying hemoglobin load as one integrated picture—while still not confirming iron reserves or bone-marrow reserve independently.",
        "hi": "हीमोग्लोबिन, RBC, हेमाटोक्रिट, MCV, MCH, MCHC और RDW मिलकर लाल कोशिकाओं की गिनती, आकार, विविधता और हीमोग्लोबिन मात्रा दिखाते हैं, पर अकेले आयरन भंडार की पुष्टि नहीं करते।",
        "gu": "હિમોગ્લોબિન, RBC, હિમેટોક્રિટ, MCV, MCH, MCHC અને RDW સાથે મળીને રક્તકણોની સંખ્યા, કદ, વિવિધતા અને હિમોગ્લોબિનનું ચિત્ર આપે છે, પણ આયર્ન સંગ્રહ સાબિત કરતા નથી.",
    },
    "White Blood Cell & Differential": {
        "en": "Total white-cell count and its five differential subtypes (neutrophils, lymphocytes, monocytes, eosinophils, basophils) show both overall immune cell number and which white-cell lineage accounts for any shift—without identifying a specific microbe or condition alone.",
        "hi": "कुल WBC और इसके पाँच प्रकार (न्यूट्रोफिल, लिम्फोसाइट, मोनोसाइट, इओसिनोफिल, बेसोफिल) मिलकर कुल प्रतिरक्षा गिनती और कोशिका वितरण दिखाते हैं, पर अकेले रोग या संक्रमण तय नहीं करते।",
        "gu": "કુલ WBC અને તેના પાંચ પ્રકારો (ન્યુટ્રોફિલ, લિમ્ફોસાઇટ, મોનોસાઇટ, ઇઓસિનોફિલ, બેસોફિલ) સાથે મળીને રોગપ્રતિકારક સંખ્યા અને વહેંચણી બતાવે છે, પરંતુ એકલા નિદાન કરતા નથી.",
    },
    "Platelet Indices": {
        "en": "Platelet count alongside MPV, PDW, and PCT shows both circulating clotting-cell count and platelet size/volume characteristics, though sample clumping and clinical context always guide interpretation.",
        "hi": "प्लेटलेट गिनती के साथ MPV, PDW और PCT देखने से कोशिकाओं की संख्या व औसत आकार दोनों समझ में आते हैं, हालांकि नैदानिक संदर्भ आवश्यक है।",
        "gu": "પ્લેટલેટ સંખ્યા સાથે MPV, PDW અને PCT જોવાથી કોષોની સંખ્યા અને કદ બંને સમજાય છે, જોકે તબીબી સંદર્ભ જરૂરી રહે છે.",
    },
    "Glucose & Metabolic Markers": {
        "en": "Reading glucose or HbA1c alongside lipid markers (Total Cholesterol, HDL, LDL, Triglycerides, VLDL) shows carbohydrate energy regulation and blood fat transport in the same report, without diagnosing metabolic disease from a single panel.",
        "hi": "ग्लूकोज़ या HbA1c के साथ लिपिड पैनल देखने से एक ही रिपोर्ट में शर्करा और वसा परिवहन का संतुलन दिखता है, पर यह किसी बीमारी का निदान नहीं करता।",
        "gu": "ગ્લુકોઝ કે HbA1c સાથે લિપિડ માર્કર્સ જોવાથી એક જ અહેવાલમાં શર્કરા અને ચરબીનું સંતુલન દેખાય છે, પણ તે રોગનું નિદાન કરતું નથી.",
    },
    "Liver Function & Proteins": {
        "en": "ALT, AST, ALP, GGT, bilirubin, albumin, globulin, total protein, and A:G ratio complement one another across liver-cell irritation, bile drainage, pigment clearance, and protein synthesis—yet no single reading evaluates the whole liver independently.",
        "hi": "ALT, AST, ALP, GGT, बिलीरुबिन, एल्ब्यूमिन और कुल प्रोटीन मिलकर लिवर कोशिकाओं, पित्त प्रवाह व प्रोटीन निर्माण की तस्वीर दिखाते हैं, पर अकेले किसी रोग की पुष्टि नहीं करते।",
        "gu": "ALT, AST, ALP, GGT, બિલીરૂબિન, આલ્બ્યુમિન અને કુલ પ્રોટીન સાથે મળીને લિવરના કોષો, પિત્ત વહન અને પ્રોટીન નિર્માણનું ચિત્ર આપે છે, પરંતુ એકલા નિદાન કરતા નથી.",
    },
    "Renal & Electrolytes": {
        "en": "Creatinine, urea/BUN, eGFR, uric acid, and dissolved electrolytes (sodium, potassium, chloride, bicarbonate, calcium) show how the kidneys filter metabolic wastes and balance water, minerals, and acid-base pH together—while hydration, diet, and muscle mass still influence individual readings.",
        "hi": "क्रिएटिनिन, यूरिया, eGFR, यूरिक एसिड और इलेक्ट्रोलाइट्स मिलकर गुर्दों की छानने की क्षमता व खनिज-जल संतुलन दिखाते हैं, पर पानी और आहार भी इन्हें प्रभावित करते हैं।",
        "gu": "ક્રિએટિનિન, યુરિયા, eGFR, યુરિક એસિડ અને ઇલેક્ટ્રોલાઇટ્સ સાથે મળીને કિડનીનું ગાળણ અને ખનિજ-પાણી સંતુલન દર્શાવે છે, છતાં આહાર અને પાણીની અસર રહે છે.",
    },
    "Thyroid Panel": {
        "en": "Viewing TSH together with Free T4 and T3 shows both the brain's regulatory signal and circulating thyroid hormones along the feedback loop, yet isolated results require clinical context before determining cause.",
        "hi": "TSH के साथ Free T4 और T3 को देखने से मस्तिष्क का नियंत्रण संकेत और रक्त के थायरॉइड हार्मोन दोनों साथ समझ में आते हैं, पर कारण तय करने के लिए चिकित्सकीय जाँच आवश्यक है।",
        "gu": "TSH સાથે Free T4 અને T3 જોવાથી મગજનો નિયંત્રણ સંકેત અને લોહીના થાઇરોઇડ હોર્મોન બંને સમજાય છે, પરંતુ કારણ નક્કી કરવા તબીબી તપાસ જરૂરી છે.",
    },
    "Iron Studies": {
        "en": "Ferritin, serum iron, TIBC, and transferrin track stored iron, circulating iron, and available carrier capacity together because inflammation or meals can shift individual iron readings independently.",
        "hi": "फेरिटिन, सीरम आयरन, TIBC और ट्रांसफेरिन मिलकर शरीर में संग्रहीत आयरन व वाहक क्षमता दिखाते हैं क्योंकि सूजन या भोजन से एक मान अलग दिख सकता है।",
        "gu": "ફેરિટિન, સીરમ આયર્ન, TIBC અને ટ્રાન્સફેરિન સાથે મળીને સંગ્રહિત આયર્ન અને વાહક ક્ષમતા બતાવે છે કારણ કે સોજો કે ખોરાક એકલા આંકડા બદલી શકે છે.",
    },
    "Inflammation Markers": {
        "en": "CRP and ESR reflect non-specific inflammatory protein or settling shifts across the body; they indicate whether an inflammatory signal is present rather than pointing to its location or cause.",
        "hi": "CRP और ESR शरीर में सूजन के सामान्य संकेतक हैं; ये सूजन होने का संकेत दे सकते हैं पर उसके स्थान या कारण की पुष्टि नहीं करते।",
        "gu": "CRP અને ESR શરીરમાં સોજાના સામાન્ય સૂચકો છે; તે સોજાની હાજરી સૂચવી શકે પરંતુ તેનું સ્થાન કે કારણ સાબિત કરતા નથી.",
    },
    "Vitamins & Micronutrients": {
        "en": "Vitamin D, Vitamin B12, and folate work alongside red-cell indices and mineral levels (like calcium and MCV) to show micronutrient reserve without establishing dietary intake or absorption cause on their own.",
        "hi": "विटामिन D, विटामिन B12 और फोलेट को लाल कोशिका आकार (MCV) व कैल्शियम जैसे मानों के साथ देखना पोषक स्थिति समझने में मदद करता है।",
        "gu": "વિટામિન D, વિટામિન B12 અને ફોલેટને MCV કે કેલ્શિયમ સાથે જોવાથી પોષક તત્વોની સ્થિતિ સમજવામાં મદદ મળે છે.",
    },
    "Coagulation Profile": {
        "en": "PT, INR, aPTT, fibrinogen, and D-dimer look at complementary branches of the blood-clotting cascade and clot breakdown together rather than isolating clotting safety from one timing number.",
        "hi": "PT, INR, aPTT, फ़िब्रिनोजन और D-dimer मिलकर रक्त का थक्का जमने और घुलने के विभिन्न चरणों की जानकारी देते हैं।",
        "gu": "PT, INR, aPTT, ફાઇબ્રિનોજન અને D-dimer સાથે મળીને લોહી ગંઠાવા અને ઓગળવાના વિવિધ તબક્કાની માહિતી આપે છે.",
    },
    "Urinalysis & Microscopy": {
        "en": "Combining urine dipstick chemistry (pH, specific gravity, protein, blood, nitrites, leukocyte esterase) with microscopy findings shows physical, chemical, and cellular urine traits—requiring clean-catch context and culture where appropriate.",
        "hi": "मूत्र की रासायनिक जाँच (pH, विशिष्ट गुरुत्व, प्रोटीन, रक्त, नाइट्राइट) और माइक्रोस्कोपी को साथ देखने से मूत्र पथ की समग्र स्थिति दिखती है, हालांकि संक्रमण की पुष्टि कल्चर से होती है।",
        "gu": "મૂત્રની રાસાયણિક તપાસ અને માઇક્રોસ્કોપીને સાથે જોવાથી મૂત્રમાર્ગની સ્થિતિનું ચિત્ર મળે છે, જોકે ચેપની પુષ્ટિ કલ્ચરથી જ થાય છે.",
    },
}


BIOLOGY_PROFILES: list[tuple[re.Pattern[str], dict[str, dict[str, str]]]] = [
    # --- 1. URINALYSIS (matched BEFORE general blood analytes to protect specimen context) ---
    (
        re.compile(r"\b(?:specific\s+gravity|sp\.?\s*gr)\b", re.I),
        {
            "en": {
                "eli5": "Urine specific gravity compares how watery or concentrated your urine is compared to pure plain water. When you drink plenty of water, urine is very watery; when you haven't drunk much fluids, healthy kidneys hold onto water and make urine more concentrated.",
                "lab_measure": "The refractometer or dipstick measures the ratio of urine density (dissolved salts and urea) relative to distilled water.",
                "mechanism_low": "Lower specific gravity (dilute urine) occurs when high fluid intake suppresses antidiuretic hormone (ADH), causing kidneys to excrete extra free water—or less commonly when renal tubules cannot concentrate urine.",
                "mechanism_high": "Higher specific gravity (concentrated urine) occurs when the kidneys conserve water during low fluid intake, sweating, or extra dissolved solutes such as glucose or protein.",
                "why_interval": "Because hydration changes hour to hour, doctors compare specific gravity with urine color, symptoms, and blood hydration markers.",
            },
            "hi": {
                "eli5": "मूत्र का विशिष्ट गुरुत्व (Specific Gravity) बताता है कि सादे पानी की तुलना में आपका मूत्र कितना पतला या गाढ़ा है। ज़्यादा पानी पीने पर यह हल्का और कम पानी पीने पर गाढ़ा होता है।",
                "lab_measure": "लैब सादे पानी की तुलना में मूत्र में घुले लवणों और पदार्थों का घनत्व अनुपात मापती है।",
                "mechanism_low": "कम मान अधिक पानी पीने से पतले मूत्र को दिखाता है, या कभी-कभी गुर्दों की सांद्रता क्षमता कम होने पर दिख सकता है।",
                "mechanism_high": "उच्च मान पानी की कमी (डिहाइड्रेशन) में गुर्दों द्वारा पानी बचाने या मूत्र में अतिरिक्त घुलित तत्वों के कारण दिखता है।",
                "why_interval": "पानी पीने की मात्रा हर घंटे बदलती है, इसलिए इस मान को अन्य मूत्र व रक्त परिणामों के साथ समझा जाता है।",
            },
            "gu": {
                "eli5": "મૂત્રની સ્પેસિફિક ગ્રેવિટી બતાવે છે કે સાદા પાણીની સરખામણીમાં તમારું મૂત્ર કેટલું પાતળું કે ઘટ્ટ છે. વધુ પાણી પીવાથી તે પાતળું અને ઓછું પાણી પીવાથી ઘટ્ટ બને છે.",
                "lab_measure": "લેબ શુદ્ધ પાણીની તુલનામાં મૂત્રમાં ઓગળેલા ક્ષારો અને કણોની ઘનતાનો ગુણોત્તર માપે છે.",
                "mechanism_low": "ઓછું મૂલ્ય વધુ પ્રવાહી લેવાથી પાતળું મૂત્ર બતાવે છે, અથવા ક્યારેક કિડનીની ગાળણ સાંદ્રતા ઘટવાથી હોઈ શકે.",
                "mechanism_high": "વધુ મૂલ્ય શરીર પાણી બચાવે (ડિહાઇડ્રેશન) અથવા મૂત્રમાં વધારાના કણો હોય ત્યારે દેખાય છે.",
                "why_interval": "પાણીના સેવન મુજબ તે ઝડપથી બદલાતું હોવાથી અન્ય મૂત્ર પરિણામો સાથે જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:urine\s+ph|ph\s+of\s+urine|urine\s+acidity)\b|\Aph\Z", re.I),
        {
            "en": {
                "eli5": "Urine pH is like a tiny chemistry scale checking whether your urine leans acidic (like lemon juice) or alkaline (more basic). Your kidneys constantly tune this balance to keep your blood pH steady.",
                "lab_measure": "The chemical dipstick measures hydrogen ion concentration in the urine sample on an acid-to-alkaline scale.",
                "mechanism_low": "More acidic urine can reflect high-protein or meat diets, fasting, diarrhea, or kidney excretion of excess systemic acid.",
                "mechanism_high": "More alkaline urine can accompany fruit-and-vegetable diets, vomiting, urease-splitting urinary bacteria, or altered renal acid handling.",
                "why_interval": "Diet, sample standing time, and hydration shift urine pH rapidly, so one isolated reading never diagnoses stones or infection.",
            },
            "hi": {
                "eli5": "मूत्र का pH एक रसायन पैमाना है जो बताता है कि मूत्र हल्का अम्लीय (acidic) है या क्षारीय (alkaline)। गुर्दे शरीर का अम्ल-क्षार संतुलन बनाए रखने के लिए इसे नियंत्रित करते हैं।",
                "lab_measure": "लैब मूत्र के नमूने में हाइड्रोजन आयन की अम्लता या क्षारीयता मापती है।",
                "mechanism_low": "अधिक अम्लीय मूत्र प्रोटीन-युक्त आहार, उपवास, दस्त या अतिरिक्त अम्ल निकासी से हो सकता है।",
                "mechanism_high": "क्षारीय मूत्र फल-सब्ज़ी आहार, उल्टी या कुछ मूत्र जीवाणुओं व गुर्दे के बदलाव से दिख सकता है।",
                "why_interval": "आहार और नमूना रखने के समय से pH बदलता है; अकेला एक मान पथरी या संक्रमण साबित नहीं करता।",
            },
            "gu": {
                "eli5": "મૂત્રનો pH એ રાસાયણિક માપ છે જે બતાવે છે કે મૂત્ર એસિડિક છે કે આલ્કલાઇન. કિડની લોહીનું સંતુલન જાળવવા આ સતત સંભાળે છે.",
                "lab_measure": "લેબ મૂત્રના નમૂનામાં એસિડિક કે આલ્કલાઇન સ્તર માપે છે.",
                "mechanism_low": "વધુ એસિડિક મૂત્ર પ્રોટીનયુક્ત ખોરાક, ઉપવાસ કે ઝાડામાં દેખાઈ શકે.",
                "mechanism_high": "વધુ આલ્કલાઇન મૂત્ર શાકભાજી-ફળના ખોરાક, ઉલટી કે અમુક બેક્ટેરિયા સાથે જોડાઈ શકે.",
                "why_interval": "ખોરાક અને નમૂનાના સમયથી pH બદલાતો હોવાથી એક જ આંકડો નિદાન કરતો નથી.",
            },
        },
    ),
    (
        re.compile(r"\b(?:proteinuria|microalbumin)\b|\b(?:protein|albumin)\b.*\burine\b|\burine\b.*\b(?:protein|albumin)\b", re.I),
        {
            "en": {
                "eli5": "Your kidneys filter blood through millions of microscopic coffee filters. Those filters let tiny waste pass into urine while keeping helpful large proteins inside your bloodstream. Normally, urine should have almost no protein at all.",
                "lab_measure": "The dipstick or quantitative chemistry assay checks whether protein has leaked across the kidney glomerular barrier into urine.",
                "mechanism_low": "A negative or below-threshold urine protein reading indicates the kidney filtration barrier retained circulating proteins at the time of sampling.",
                "mechanism_high": "Elevated urine protein happens either temporarily during heavy exercise, fever, or dehydration, or persistently when the kidney's glomerular filter allows protein molecules to slip through.",
                "why_interval": "Because temporary stressors elevate urine protein briefly, doctors check persistent repeat urine samples alongside blood creatinine and eGFR.",
            },
            "hi": {
                "eli5": "आपके गुर्दे खून को करोड़ों सूक्ष्म छलनियों से छानते हैं—ये कचरा बाहर निकालती हैं लेकिन शरीर के ज़रूरी बड़े प्रोटीन को खून में ही रोकती हैं। सामान्यतः मूत्र में प्रोटीन न के बराबर होता है।",
                "lab_measure": "लैब देखती है कि गुर्दों की छलनी पार करके मूत्र में प्रोटीन आ रहा है या नहीं।",
                "mechanism_low": "नकारात्मक या नगण्य प्रोटीन दर्शाता है कि जाँच के समय गुर्दे की छानने की झिल्ली प्रोटीन को रोक रही थी।",
                "mechanism_high": "तेज़ व्यायाम, बुखार या पानी की कमी से अस्थायी प्रोटीन आ सकता है, जबकि लगातार अधिक प्रोटीन गुर्दे के फिल्टर पर दबाव का संकेत दे सकता है।",
                "why_interval": "अस्थायी कारणों को अलग करने के लिए दोहराई जाँच तथा रक्त क्रिएटिनिन और eGFR के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "તમારી કિડની લોહીને અસંખ્ય સૂક્ષ્મ ગળણીઓથી ગાળે છે જે કચરો બહાર કાઢે છે અને ઉપયોગી પ્રોટીનને લોહીમાં રોકી રાખે છે. સામાન્ય રીતે મૂત્રમાં પ્રોટીન લગભગ હોતું નથી.",
                "lab_measure": "લેબ તપાસે છે કે કિડનીના ગાળણમાંથી પ્રોટીન મૂત્રમાં પસાર થઈ રહ્યું છે કે નહીં.",
                "mechanism_low": "નકારાત્મક પરિણામ સૂચવે છે કે તપાસ સમયે પ્રોટીન લોહીમાં જળવાઈ રહ્યું હતું.",
                "mechanism_high": "ભારે કસરત, તાવ કે ડિહાઇડ્રેશનમાં અસ્થાયી પ્રોટીન આવી શકે, જ્યારે સતત વધુ પ્રોટીન કિડનીના ગાળણમાં ફેરફાર દર્શાવી શકે.",
                "why_interval": "અસ્થાયી ફેરફારોથી અલગ પાડવા ફરી તપાસ અને ક્રિએટિનિન સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:blood\s+in\s+urine|urine\s+blood|hematuria|urine\s+rbc|rbc\s+in\s+urine|occult\s+blood)\b", re.I),
        {
            "en": {
                "eli5": "Normally, red blood cells stay strictly inside blood vessels and do not enter urine. This test looks for tiny traces of blood in urine—even amounts far too small for your eyes to see.",
                "lab_measure": "Urinalysis uses a chemical pad or microscope to check for intact red blood cells or free hemoglobin pigment in urine.",
                "mechanism_low": "An absent or below-limit reading indicates no detectable blood leakage across the urinary tract in that sample.",
                "mechanism_high": "Red cells or hemoglobin in urine can appear after minor urinary lining irritation, urinary infection, kidney or bladder stones, strenuous exercise, menstrual contamination, or medicines.",
                "why_interval": "Microscopy confirmation, clean-catch technique, and clinical symptoms determine whether detected trace blood is temporary or needs follow-up.",
            },
            "hi": {
                "eli5": "सामान्यतः लाल रक्त कोशिकाएँ रक्त नलिकाओं के भीतर ही रहती हैं और मूत्र में नहीं आतीं। यह जाँच मूत्र में खून के सूक्ष्म अंश (जो आँख से न दिखें) को भी पकड़ती है।",
                "lab_measure": "लैब रासायनिक पट्टी या माइक्रोस्कोप से मूत्र में लाल रक्त कोशिकाओं की उपस्थिति देखती है।",
                "mechanism_low": "अनुपस्थित परिणाम बताता है कि उस नमूने में मूत्र मार्ग में रक्त रिसाव नहीं मिला।",
                "mechanism_high": "मूत्र में रक्त संक्रमण, पथरी, भारी व्यायाम, चोट, कुछ दवाओं या मासिक धर्म के नमूने में मिल जाने से आ सकता है।",
                "why_interval": "सही कारण जानने के लिए माइक्रोस्कोपी और नैदानिक लक्षणों का मिलान आवश्यक होता है।",
            },
            "gu": {
                "eli5": "સામાન્ય રીતે લાલ રક્તકણો લોહીની નળીઓમાં જ રહે છે અને મૂત્રમાં આવતા નથી. આ તપાસ મૂત્રમાં નરી આંખે ન દેખાતા લોહીના સૂક્ષ્મ અંશ પણ શોધે છે.",
                "lab_measure": "લેબ સ્ટ્રીપ કે માઇક્રોસ્કોપ વડે મૂત્રમાં લાલ રક્તકણોની હાજરી તપાસે છે.",
                "mechanism_low": "નકારાત્મક પરિણામ દર્શાવે છે કે તે નમૂનામાં લોહીનું ટીપું જણાયું નથી.",
                "mechanism_high": "મૂત્રમાર્ગમાં ચેપ, પથરી, ભારે કસરત, દવાઓ કે માસિક સ્રાવની ભેળસેળથી લોહી દેખાઈ શકે.",
                "why_interval": "માઇક્રોસ્કોપી અને લક્ષણો વગર એકલા પરિણામથી કારણ નક્કી થતું નથી.",
            },
        },
    ),
    (
        re.compile(r"\bbilirubinuria\b|\bbilirubin\b.*\burine\b|\burine\b.*\bbilirubin\b|\burobilinogen\b", re.I),
        {
            "en": {
                "eli5": "When old red blood cells break down, they release a yellow pigment called bilirubin that your liver packs into bile. Normally, direct bilirubin travels through bile into digestion—not urine.",
                "lab_measure": "The chemical dipstick screens for conjugated bilirubin or breakdown urobilinogen in urine.",
                "mechanism_low": "Zero detected urine bilirubin is the expected state when bile drains normally through the digestive tract.",
                "mechanism_high": "Bilirubin spilling into urine occurs when water-soluble conjugated bilirubin builds up in blood from liver-cell swelling or slowed bile duct drainage.",
                "why_interval": "Urine bile pigments are read alongside blood bilirubin and liver enzymes to check liver and biliary drainage health.",
            },
            "hi": {
                "eli5": "पुरानी लाल रक्त कोशिकाएँ टूटने पर बिलीरुबिन नामक पीला रंग बनता है, जिसे लिवर पित्त के ज़रिए पाचन में भेजता है। सामान्यतः यह मूत्र में नहीं आता।",
                "lab_measure": "मूत्र की रासायनिक जाँच मूत्र में घुले बिलीरुबिन या यूरोबिलिनोजन की उपस्थिति देखती है।",
                "mechanism_low": "मूत्र में बिलीरुबिन न होना सामान्य पित्त प्रवाह का संकेत है।",
                "mechanism_high": "लिवर की सूजन या पित्त नली में रुकावट होने पर यह खून से छनकर मूत्र में आ सकता है।",
                "why_interval": "इसे रक्त के बिलीरुबिन और लिवर एंज़ाइम के साथ मिलाकर पढ़ा जाता है।",
            },
            "gu": {
                "eli5": "જૂના લાલ રક્તકણો તૂટતાં બિલીરૂબિન નામનું પીળું તત્વ બને છે જે લિવર પિત્ત વાટે બહાર મોકલે છે. સામાન્ય રીતે તે મૂત્રમાં આવતું નથી.",
                "lab_measure": "લેબ મૂત્રમાં બિલીરૂબિન કે યુરોબિલિનોજનની હાજરી તપાસે છે.",
                "mechanism_low": "મૂત્રમાં બિલીરૂબિન ન હોવું સામાન્ય પિત્ત વહન દર્શાવે છે.",
                "mechanism_high": "લિવરમાં સોજો કે પિત્તનળીમાં અવરોધ હોય ત્યારે તે લોહીમાંથી મૂત્રમાં આવી શકે.",
                "why_interval": "તેને લોહીના બિલીરૂબિન અને લિવર એન્ઝાઇમ સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:nitrites?\s+in\s+urine|urine\s+nitrites?|nitrites?|leukocyte\s+esterase|urine\s+ketones?|ketones?\s+in\s+urine|urine\s+glucose|urinalysis|urology|casts?|crystals?|epithelial)\b", re.I),
        {
            "en": {
                "eli5": "These dipstick and microscope checks act like a detective kit looking at urine: nitrites spot chemicals made by certain bacteria, leukocyte esterase spots white blood cell enzymes, ketones reflect fat-burning fuel, and crystals/casts reflect microscopic sediment.",
                "lab_measure": "The lab checks chemical strip color reactions and sediment microscopy to screen urinary, metabolic, and hydration clues.",
                "mechanism_low": "Negative screening pads reduce the likelihood of concentrated chemical byproducts at test time, though negative nitrites do not rule out bacteria that cannot convert nitrates.",
                "mechanism_high": "Positive or elevated readings can accompany urinary bacterial activity, immune cell response, fasting fat metabolism (ketones), high blood sugar spillover, or sample contamination.",
                "why_interval": "Every urinalysis line requires clinical symptom correlation, proper clean-catch collection, and urine culture if infection is suspected.",
            },
            "hi": {
                "eli5": "मूत्र की ये पट्टी और माइक्रोस्कोप जाँचें जासूसी किट जैसी हैं—नाइट्राइट कुछ जीवाणुओं का रसायन पकड़ता है, ल्यूकोसाइट एस्टरेज़ श्वेत कोशिका का एंज़ाइम, कीटोन वसा-ईंधन का संकेत और क्रिस्टल सूक्ष्म कण दिखाते हैं।",
                "lab_measure": "लैब मूत्र में रासायनिक अभिक्रिया और माइक्रोस्कोपिक कणों की जांच करती है।",
                "mechanism_low": "नकारात्मक परिणाम उस समय ऐसे रसायनों की अनुपस्थिति दिखाता है, पर हर प्रकार के जीवाणु को अकेले खारिज नहीं करता।",
                "mechanism_high": "सकारात्मक या बढ़ा मान जीवाणु, सूजन, उपवास में वसा उपयोग (कीटोन) या नमूने के संदूषण से जुड़ा हो सकता है।",
                "why_interval": "सही निष्कर्ष के लिए साफ़ नमूना संग्रह, लक्षण और आवश्यकतानुसार कल्चर जाँच ज़रूरी होती है।",
            },
            "gu": {
                "eli5": "મૂત્રની આ સ્ટ્રીપ અને માઇક્રોસ્કોપ તપાસો એક ડિટેક્ટિવ કિટ જેવી છે—નાઇટ્રાઇટ અમુક બેક્ટેરિયાનું રસાયણ, લ્યુકોસાઇટ એસ્ટરેઝ રક્ષક કોષનો એન્ઝાઇમ, કીટોન ચરબીનું ઈંધણ અને ક્રિસ્ટલ્સ સૂક્ષ્મ કણો બતાવે છે.",
                "lab_measure": "લેબ મૂત્રમાં રાસાયણિક પટ્ટી અને માઇક્રોસ્કોપિક કણોનું નિરીક્ષણ કરે છે.",
                "mechanism_low": "નકારાત્મક પરિણામ તે સમયે આ રસાયણોની ગેરહાજરી બતાવે છે.",
                "mechanism_high": "વધુ કે પોઝિટિવ પરિણામ બેક્ટેરિયા, સોજો, ઉપવાસ (કીટોન) અથવા નમૂનાની ભેળસેળ સાથે સંકળાયેલું હોઈ શકે.",
                "why_interval": "ચોક્કસ અર્થ માટે લક્ષણો, સ્વચ્છ નમૂનો અને મૂત્ર કલ્ચર જરૂરી હોય છે.",
            },
        },
    ),
    # --- 2. HBA1C (BEFORE Hemoglobin!) ---
    (
        re.compile(r"\b(?:hba1c|glycated\s+hemoglobin|glycosylated\s+hemoglobin|\ba1c\b|estimated\s+average\s+glucose|\beag\b)\b", re.I),
        {
            "en": {
                "eli5": "Sugar floating in your blood naturally sticks slightly to hemoglobin inside red blood cells. Since red blood cells live for about three months, HbA1c acts like a three-month memory book showing average blood sugar over the past two to three months rather than just one morning.",
                "lab_measure": "The laboratory measures the percentage (fraction) of hemoglobin protein molecules that have glucose chemically attached.",
                "mechanism_low": "Lower HbA1c reflects lower average blood-glucose exposure over preceding weeks—though rapidly turning-over red blood cells or recent blood loss can artificially lower readings.",
                "mechanism_high": "Higher HbA1c reflects more glucose binding onto red-cell hemoglobin over weeks of higher circulating blood sugar; severe iron deficiency or altered hemoglobin variants can also influence readings independently.",
                "why_interval": "Unlike daily glucose tests that swing after meals, HbA1c averages weeks together—but red-cell lifespan disorders always require medical review.",
            },
            "hi": {
                "eli5": "खून में तैरती शुगर धीरे-धीरे लाल रक्त कोशिकाओं के हीमोग्लोबिन से चिपक जाती है। चूँकि लाल कोशिकाएँ लगभग तीन महीने जीवित रहती हैं, HbA1c पिछले दो से तीन महीनों के औसत ब्लड शुगर की मेमोरी रिपोर्ट की तरह काम करता है।",
                "lab_measure": "प्रयोगशाला यह मापती है कि कुल हीमोग्लोबिन में से कितने प्रतिशत अणुओं से ग्लूकोज़ जुड़ा हुआ है।",
                "mechanism_low": "कम HbA1c पिछले हफ़्तों में कम औसत शुगर दर्शाता है; हालांकि नई लाल कोशिकाओं के तेज़ी से बनने पर भी यह कम दिख सकता है।",
                "mechanism_high": "ऊँचा HbA1c दर्शाता है कि पिछले महीनों में खून में अधिक ग्लूकोज़ रहने से हीमोग्लोबिन पर अधिक शुगर जुड़ी; हालांकि आयरन की कमी या हीमोग्लोबिन प्रकार भी इसे बदल सकते हैं।",
                "why_interval": "यह एक दिन के भोजन से नहीं बदलता, इसलिए औसत शुगर देखने के काम आता है, पर लाल कोशिकाओं की आयु प्रभावित होने पर सावधानी ज़रूरी है।",
            },
            "gu": {
                "eli5": "લોહીમાં તરતી ખાંડ ધીમે ધીમે લાલ રક્તકણોના હિમોગ્લોબિન સાથે ચોંટે છે. લાલ રક્તકણો આશરે ત્રણ મહિના જીવે છે, તેથી HbA1c છેલ્લા બેથી ત્રણ મહિનાની સરેરાશ બ્લડ શુગરની ડાયરી જેવું કામ કરે છે.",
                "lab_measure": "લેબ માપે છે કે કુલ હિમોગ્લોબિનમાંથી કેટલા ટકા હિમોગ્લોબિન સાથે ગ્લુકોઝ જોડાયેલો છે.",
                "mechanism_low": "ઓછું HbA1c છેલ્લા અઠવાડિયાઓમાં ઓછી સરેરાશ શુગર દર્શાવે છે.",
                "mechanism_high": "ઊંચું HbA1c દર્શાવે છે કે લાંબા સમય સુધી લોહીમાં વધુ ગ્લુકોઝ રહેવાથી હિમોગ્લોબિન સાથે વધુ ખાંડ જોડાઈ છે; જોકે આયર્નની ઊણપ પણ અસર કરી શકે.",
                "why_interval": "એક દિવસના ખોરાકથી તે બદલાતું નથી, પરંતુ રક્તકણોના જીવનકાળ પર આધાર રાખે છે.",
            },
        },
    ),
    # --- 3. RED BLOOD CELL & HEMATOLOGY INDICES ---
    (
        re.compile(r"\b(?:hemoglobin|haemoglobin|hgb|\bhb\b)", re.I),
        {
            "en": {
                "eli5": "Think of hemoglobin as tiny red delivery trucks packed inside your red blood cells. Made inside your bone marrow with the help of iron, these proteins pick up fresh oxygen from your lungs and drop it off to your brain, muscles, and heart so every part of your body has energy.",
                "lab_measure": "The laboratory measures the total concentration of oxygen-carrying hemoglobin protein dissolved in a set volume of whole blood.",
                "mechanism_low": "Biologically, reduced hemoglobin means fewer functional oxygen carriers per unit of blood, which lowers oxygen delivery to peripheral tissues and can trigger compensatory faster heart rate, erythropoietin signaling from the kidneys to bone marrow, or fatigue.",
                "mechanism_high": "Biologically, higher hemoglobin concentration occurs either when red blood cell production rises (for example, in chronic low-oxygen compensation or bone-marrow overproduction) or when plasma water falls (such as dehydration concentrating blood cells).",
                "why_interval": "Laboratories print this reference interval based on healthy reference groups of comparable age and sex so clinicians have a benchmark; one value slightly inside or outside it always depends on symptoms, hydration, and accompanying red-cell indices.",
            },
            "hi": {
                "eli5": "हीमोग्लोबिन को अपनी लाल रक्त कोशिकाओं के भीतर मौजूद छोटे ऑक्सीजन डिलीवरी ट्रकों की तरह समझें। यह अस्थि मज्जा (बोन मैरो) में आयरन की मदद से बनता है, फेफड़ों से ऑक्सीजन उठाता है और दिमाग, मांसपेशियों व दिल तक पहुँचाता है ताकि शरीर को ऊर्जा मिले।",
                "lab_measure": "प्रयोगशाला यह मापती है कि खून की एक निश्चित मात्रा में ऑक्सीजन ले जाने वाला यह प्रोटीन कुल कितनी सांद्रता में मौजूद है।",
                "mechanism_low": "वैज्ञानिक रूप से हीमोग्लोबिन कम होने पर ऊतकों तक ऑक्सीजन की आपूर्ति घट सकती है, जिससे गुर्दे अस्थि मज्जा को लाल कोशिकाएँ बनाने का संकेत देते हैं और थकान या कमज़ोरी महसूस हो सकती है।",
                "mechanism_high": "ऊँचा हीमोग्लोबिन या तो लाल रक्त कोशिकाओं के अधिक बनने (जैसे कम ऑक्सीजन के प्रति अनुकूलन) या शरीर में पानी की कमी (डिहाइड्रेशन) से खून गाढ़ा होने के कारण दिख सकता है।",
                "why_interval": "लैब यह संदर्भ सीमा एक स्वस्थ संदर्भ समूह के आधार पर देती है; कोई एक मान अपने आप में बीमारी तय नहीं करता बल्कि अन्य रक्त सूचकांकों व लक्षणों के साथ समझा जाता है।",
            },
            "gu": {
                "eli5": "હિમોગ્લોબિનને લાલ રક્તકણોની અંદર રહેલી નાની ઓક્સિજન પહોંચાડતી ટ્રકો તરીકે સમજો. તે હાડકાંના મજ્જામાં આયર્નની મદદથી બને છે, ફેફસાંમાંથી ઓક્સિજન લઈને મગજ, સ્નાયુઓ અને હૃદય સુધી પહોંચાડે છે જેથી શરીરને ઊર્જા મળે.",
                "lab_measure": "પ્રયોગશાળા લોહીના ચોક્કસ જથ્થામાં ઓક્સિજન વહન કરતા આ પ્રોટીનની કુલ સાંદ્રતા માપે છે.",
                "mechanism_low": "વૈજ્ઞાનિક રીતે હિમોગ્લોબિન ઓછું થાય ત્યારે પેશીઓ સુધી ઓક્સિજન પહોંચવાની ક્ષમતા ઘટી શકે છે અને થાક કે નબળાઈ લાગી શકે છે.",
                "mechanism_high": "વધુ હિમોગ્લોબિન કાં તો લાલ રક્તકણો વધવાથી અથવા પાણીની ઓછપ (ડિહાઇડ્રેશન) ને કારણે લોહી ઘટ્ટ થવાથી દેખાઈ શકે છે.",
                "why_interval": "લેબ આ શ્રેણી તુલનાત્મક તંદુરસ્ત જૂથના આધારે આપે છે; એક જ પરિણામ અન્ય કોષ માપ અને તબીબી સ્થિતિ સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:rbc|red\s+blood\s+cell|erythrocyte)\b(?!\s*sedimentation)", re.I),
        {
            "en": {
                "eli5": "Red blood cells are disc-shaped helper cells made inside your bones' soft marrow. They act like the fleet of tiny delivery vans that carry hemoglobin—and oxygen—throughout your bloodstream to keep every organ running.",
                "lab_measure": "The automated hematology counter counts the physical number of circulating red blood cells per microliter of blood.",
                "mechanism_low": "When RBC count falls, the bone marrow may be making fewer cells or cells may be lost or broken down faster, reducing total oxygen transport surface unless hemoglobin per cell compensates.",
                "mechanism_high": "When RBC count rises, either plasma fluid volume has shrunk (hemoconcentration from dehydration) or erythropoietin stimulation has increased marrow red-cell production, which can increase blood viscosity.",
                "why_interval": "This printed interval reflects typical healthy cell counts for a lab's population; reading RBC alongside hemoglobin, MCV, and hematocrit clarifies both cell count and cell size.",
            },
            "hi": {
                "eli5": "लाल रक्त कोशिकाएँ (RBC) हड्डियों के भीतर अस्थि मज्जा में बनने वाली छोटी तश्तरी जैसी कोशिकाएँ हैं। ये शरीर की डिलीवरी गाड़ियों की तरह हैं जो हीमोग्लोबिन और ऑक्सीजन को पूरे शरीर में ले जाती हैं।",
                "lab_measure": "लैब का स्वचालित काउंटर खून की एक माइक्रोलीटर बूंद में तैरती हुई इन लाल कोशिकाओं की वास्तविक संख्या गिनता है।",
                "mechanism_low": "RBC संख्या कम होने का अर्थ कोशिकाओं का कम बनना या जल्दी नष्ट/कम होना हो सकता है, जिससे ऑक्सीजन ले जाने की कुल क्षमता प्रभावित हो सकती है।",
                "mechanism_high": "RBC संख्या अधिक होने के पीछे पानी की कमी से खून गाढ़ा होना या अस्थि मज्जा द्वारा अधिक कोशिका निर्माण जिम्मेदार हो सकता है।",
                "why_interval": "अन्य CBC मानों (हीमोग्लोबिन, हेमाटोक्रिट, MCV) के साथ इस सीमा को देखने से संख्या और कोशिका के आकार दोनों की पूरी तस्वीर मिलती है।",
            },
            "gu": {
                "eli5": "લાલ રક્તકણો (RBC) હાડકાંના મજ્જામાં બનતા નાના ગોળાકાર કોષો છે. તે શરીરની ડિલિવરી વાહનોની જેમ હિમોગ્લોબિન અને ઓક્સિજનને દરેક અંગ સુધી પહોંચાડે છે.",
                "lab_measure": "લેબનું મશીન લોહીના એક માઇક્રોલિટર ટીપામાં રહેલા લાલ રક્તકણોની ચોક્કસ સંખ્યા ગણે છે.",
                "mechanism_low": "RBC ઘટવાથી ઓક્સિજન વહન કરનારા કોષોની સંખ્યા ઘટે છે, જે અસ્થિ મજ્જામાં ઓછા નિર્માણ કે કોષોની ખોટ દર્શાવી શકે છે.",
                "mechanism_high": "RBC વધવું ડિહાઇડ્રેશનથી લોહી ઘટ્ટ થવાથી અથવા વધુ કોષ ઉત્પાદનને કારણે હોઈ શકે છે.",
                "why_interval": "હિમોગ્લોબિન અને MCV સાથે આ શ્રેણી જોવાથી કોષોની સંખ્યા અને કદ બંનેનો ખ્યાલ આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:hematocrit|haematocrit|\bhct\b|\bpcv\b|packed\s+cell)\b", re.I),
        {
            "en": {
                "eli5": "Imagine letting a tube of blood settle—hematocrit shows what percentage of that tube is filled by red blood cells instead of the clear liquid plasma.",
                "lab_measure": "The analyzer determines the volumetric fraction of whole blood occupied by red blood cells.",
                "mechanism_low": "A lower fraction means red blood cells take up less of the blood volume—usually tracking reduced red-cell count, smaller red cells, or fluid dilution.",
                "mechanism_high": "A higher fraction means red blood cells crowd a larger portion of blood volume, often rising when fluid intake is low (dehydration) or red-cell production increases.",
                "why_interval": "Because hematocrit rises or falls whenever either cell count or hydration fluid shifts, doctors always evaluate it alongside hemoglobin and RBC count.",
            },
            "hi": {
                "eli5": "मान लें कि खून को एक परखनली में रखा जाए—हेमाटोक्रिट (PCV) बताता है कि कुल खून में से कितने प्रतिशत हिस्सा लाल रक्त कोशिकाओं से भरा है और बाकी तरल प्लाज़्मा है।",
                "lab_measure": "जाँच यंत्र पूरे खून के कुल आयतन में लाल रक्त कोशिकाओं के प्रतिशत हिस्से को मापता है।",
                "mechanism_low": "कम प्रतिशत का अर्थ खून में लाल कोशिकाओं का आयतन अनुपात कम होना है—जो कम कोशिका संख्या, छोटे आकार या तरल अधिकता से जुड़ा हो सकता है।",
                "mechanism_high": "अधिक प्रतिशत का अर्थ लाल कोशिकाओं का हिस्सा बढ़ जाना है, जो अक्सर पानी की कमी (डिहाइड्रेशन) या अधिक लाल कोशिकाओं से दिखता है।",
                "why_interval": "चूँकि पानी की मात्रा बदलने पर भी यह प्रतिशत बदलता है, इसलिए इसे हमेशा हीमोग्लोबिन और RBC के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "ધારો કે લોહીને એક ટ્યુબમાં રાખીએ—હિમેટોક્રિટ (PCV) બતાવે છે કે કુલ લોહીના કેટલા ટકા ભાગમાં લાલ રક્તકણો છે અને બાકી પ્રવાહી પ્લાઝ્મા છે.",
                "lab_measure": "આ પરીક્ષણ કુલ લોહીના કદમાં લાલ રક્તકણોનો ટકાવારી ભાગ માપે છે.",
                "mechanism_low": "ઓછી ટકાવારી સૂચવે છે કે લોહીના કદમાં લાલ કણોનો હિસ્સો ઓછો છે.",
                "mechanism_high": "વધુ ટકાવારી ઘણીવાર પાણીની ઓછપ (ડિહાઇડ્રેશન) અથવા લાલ કણો વધવા સાથે જોડાયેલી હોઈ શકે છે.",
                "why_interval": "પ્રવાહીના ફેરફાર સાથે આ માપ બદલાતું હોવાથી તેને હિમોગ્લોબિન અને RBC સાથે સરખાવવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\bmcv\b|\bmean\s+corpuscular\s+volume\b|\bmean\s+cell\s+volume\b", re.I),
        {
            "en": {
                "eli5": "If red blood cells were balloons, MCV measures the average size of each balloon—whether your red blood cells are small, standard-sized, or larger than average.",
                "lab_measure": "MCV calculates the average physical volume of individual circulating red blood cells in femtoliters.",
                "mechanism_low": "Smaller cells (microcytosis) happen biologically when building blocks for hemoglobin—such as iron or globin chains—are limited during bone-marrow cell maturation.",
                "mechanism_high": "Larger cells (macrocytosis) occur when red-cell precursor DNA division slows down—such as during vitamin gaps, liver changes, or rapid young reticulocyte release.",
                "why_interval": "Doctors pair MCV directly with hemoglobin and MCH because knowing red-cell size narrows down why hemoglobin might be high or low.",
            },
            "hi": {
                "eli5": "अगर लाल रक्त कोशिकाओं को गुब्बारे मानें, तो MCV एक गुब्बारे का औसत आकार बताता है—यानी कोशिकाएँ सामान्य आकार की हैं, छोटी हैं या बड़ी।",
                "lab_measure": "यह जाँच एक-एक लाल रक्त कोशिका के औसत भौतिक आयतन को फेम्टोलीटर में मापती है।",
                "mechanism_low": "कोशिकाओं का आकार छोटा होना तब हो सकता है जब अस्थि मज्जा में हीमोग्लोबिन बनाने के तत्व (जैसे आयरन) सीमित हों।",
                "mechanism_high": "कोशिकाओं का आकार बड़ा होना तब दिख सकता है जब कोशिका विभाजन धीमा हो (जैसे कुछ विटामिन की कमी, लिवर या नई कोशिकाओं की अधिकता में)।",
                "why_interval": "डॉक्टर इसे हीमोग्लोबिन और MCH के साथ देखते हैं क्योंकि कोशिका का आकार रक्त पैटर्न समझने में मदद करता है।",
            },
            "gu": {
                "eli5": "જો લાલ રક્તકણોને ફુગ્ગા માનીએ, તો MCV દરેક ફુગ્ગાનું સરેરાશ કદ માપે છે—એટલે કે રક્તકણો સામાન્ય કદના છે, નાના છે કે મોટા.",
                "lab_measure": "આ માપ એકલા લાલ રક્તકણનું સરેરાશ ભૌતિક કદ ફેમ્ટોલિટરમાં ગણે છે.",
                "mechanism_low": "હિમોગ્લોબિન બનવા માટે જરૂરી તત્વોની અછત હોય ત્યારે રક્તકણો સામાન્ય કરતાં નાના બની શકે છે.",
                "mechanism_high": "કોષ વિભાજન ધીમું પડવા કે અન્ય ચયાપચય ફેરફારોમાં રક્તકણો મોટા દેખાઈ શકે છે.",
                "why_interval": "હિમોગ્લોબિન અને MCH સાથે MCV જોવાથી રક્તકણોની ગુણવત્તા સમજાય છે.",
            },
        },
    ),
    (
        re.compile(r"\bmchc\b|\bmean\s+corpuscular\s+hemoglobin\s+concentration\b", re.I),
        {
            "en": {
                "eli5": "While MCH checks how much hemoglobin is inside one cell, MCHC measures how tightly packed or watered-down the red color is inside that cell—like checking how dark or pale red paint is inside each balloon.",
                "lab_measure": "MCHC divides whole-blood hemoglobin concentration by hematocrit to measure average hemoglobin density inside red blood cells (in g/dL).",
                "mechanism_low": "Lower MCHC (hypochromia) occurs when red cells contain less densely packed hemoglobin per unit volume, commonly accompanying iron deficiency or thalassemia trait.",
                "mechanism_high": "Higher MCHC is uncommon; it can occur when red-cell membranes are abnormally spherical (losing membrane surface relative to content) or from laboratory cold agglutination/lipemia interference.",
                "why_interval": "Evaluated with MCV and RDW, MCHC verifies how intensely hemoglobin fills available red-cell volume.",
            },
            "hi": {
                "eli5": "जहाँ MCH एक कोशिका में हीमोग्लोबिन का वजन बताता है, वहीं MCHC यह दिखाता है कि कोशिका के अंदर हीमोग्लोबिन कितनी घनी मात्रा में भरा है—जैसे हर गुब्बारे के अंदर लाल रंग कितना गहरा है।",
                "lab_measure": "MCHC कुल हीमोग्लोबिन को हेमाटोक्रिट से भाग देकर लाल कोशिकाओं के भीतर हीमोग्लोबिन की सघनता (g/dL में) निकालता है।",
                "mechanism_low": "कम MCHC का अर्थ कोशिका के अंदर हीमोग्लोबिन की सघनता कम होना (हल्का रंग) है, जो अक्सर आयरन की कमी के साथ दिखता है।",
                "mechanism_high": "अधिक MCHC कम देखने को मिलता है और कभी कोशिका झिल्ली के गोल आकार या प्रयोगशाला नमूना हस्तक्षेप से जुड़ा हो सकता है।",
                "why_interval": "MCV और RDW के साथ MCHC देखने से कोशिका के रंग व सघनता की पुष्टि होती है।",
            },
            "gu": {
                "eli5": "જ્યારે MCH એક કોષમાં હિમોગ્લોબિનનું વજન બતાવે છે, ત્યારે MCHC જણાવે છે કે કોષની અંદર હિમોગ્લોબિન કેટલું ઘટ્ટ ભરેલું છે.",
                "lab_measure": "MCHC કુલ હિમોગ્લોબિનને હિમેટોક્રિટ વડે ભાગીને લાલ કોષોની અંદરની સાંદ્રતા (g/dL માં) ગણે છે.",
                "mechanism_low": "ઓછો MCHC દર્શાવે છે કે રક્તકણોમાં હિમોગ્લોબિનની ઘટ્ટતા ઓછી છે, જે ઘણીવાર આયર્નની ઊણપ સાથે જોવા મળે છે.",
                "mechanism_high": "ઊંચો MCHC ભાગ્યે જ જોવા મળે છે અને ક્યારેક કોષના આકાર કે લેબ નમૂનાની અસરથી થઈ શકે.",
                "why_interval": "MCV અને RDW સાથે MCHC જોવાથી રક્તકણોની ગુણવત્તા સમજાય છે.",
            },
        },
    ),
    (
        re.compile(r"\bmch\b|\bmean\s+corpuscular\s+h", re.I),
        {
            "en": {
                "eli5": "MCH checks how much oxygen-carrying hemoglobin is packed inside one average red blood cell—like checking how much cargo each delivery truck carries.",
                "lab_measure": "MCH divides total blood hemoglobin by RBC count to find the average hemoglobin mass per individual red blood cell.",
                "mechanism_low": "Lower hemoglobin weight per cell occurs when red cells are smaller or carry lighter hemoglobin cargo (hypochromic pattern).",
                "mechanism_high": "Higher hemoglobin weight per cell typically accompanies larger cell volume (higher MCV), since a bigger cell naturally holds more hemoglobin.",
                "why_interval": "Interpreted alongside MCV and hemoglobin, MCH verifies whether per-cell hemoglobin payload matches cell size.",
            },
            "hi": {
                "eli5": "MCH बताता है कि एक औसत लाल रक्त कोशिका के अंदर कितना हीमोग्लोबिन भरा हुआ है—जैसे हर डिलीवरी ट्रक में कितना सामान लदा है।",
                "lab_measure": "यह कुल हीमोग्लोबिन को RBC संख्या से भाग देकर प्रति कोशिका औसत हीमोग्लोबिन वजन निकालता है।",
                "mechanism_low": "कोशिका छोटी होने या हीमोग्लोबिन कम बनने पर प्रति कोशिका वजन घट जाता है।",
                "mechanism_high": "जब कोशिकाएँ बड़ी (उच्च MCV) होती हैं, तो एक कोशिका के अंदर हीमोग्लोबिन का वजन भी अधिक हो सकता है।",
                "why_interval": "इसे MCV और हीमोग्लोबिन के साथ देखकर कोशिका के आकार और उसमें भरे हीमोग्लोबिन का मिलान किया जाता है।",
            },
            "gu": {
                "eli5": "MCH જણાવે છે કે એક સરેરાશ લાલ રક્તકણની અંદર કેટલું હિમોગ્લોબિન ભરેલું છે—જેમ દરેક ટ્રકમાં કેટલો સામાન ભર્યો છે તે.",
                "lab_measure": "કુલ હિમોગ્લોબિનને RBC સંખ્યા વડે ભાગીને એક કોષમાં રહેલું સરેરાશ હિમોગ્લોબિન વજન ગણાય છે.",
                "mechanism_low": "રક્તકણો નાના હોય કે તેમાં હિમોગ્લોબિન ઓછું હોય ત્યારે MCH ઘટે છે.",
                "mechanism_high": "મોટા કદના રક્તકણો (વધુ MCV) માં હિમોગ્લોબિનનું વજન વધુ હોઈ શકે છે.",
                "why_interval": "MCV અને હિમોગ્લોબિન સાથે MCH નું સંતુલન ચકાસવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\brdw\b|\bred\s+cell\s+distribution\s+width\b", re.I),
        {
            "en": {
                "eli5": "Imagine comparing shoes in a closet—are they all nearly the same size, or are some tiny and some large? RDW checks how much your red blood cells vary in size from one another.",
                "lab_measure": "RDW calculates the statistical variation (spread) across all individual red blood cell volumes measured by the hematology analyzer.",
                "mechanism_low": "A lower or in-range RDW means circulating red blood cells are fairly uniform in size across the sample.",
                "mechanism_high": "A higher RDW (anisocytosis) occurs when the bone marrow releases mixed populations of small and large red blood cells—often an early sign of changing iron, folate, or vitamin supply, or recent red-cell turnover.",
                "why_interval": "Pairing RDW with MCV helps doctors distinguish uniform microcytosis/macrocytosis from mixed-cause red-cell patterns.",
            },
            "hi": {
                "eli5": "RDW यह देखता है कि आपकी लाल रक्त कोशिकाएँ आकार में एक जैसी हैं या कोई बहुत छोटी और कोई बड़ी है—ठीक वैसे जैसे जूतों के आकार में अंतर देखना।",
                "lab_measure": "यह जाँच सभी लाल रक्त कोशिकाओं के आकार (आयतन) के आपसी अंतर और फैलाव की गणना करती है।",
                "mechanism_low": "सामान्य या कम RDW दर्शाता है कि अधिकांश लाल कोशिकाएँ एक समान आकार की हैं।",
                "mechanism_high": "ऊँचा RDW तब आता है जब खून में छोटी और बड़ी दोनों तरह की मिश्रित कोशिकाएँ हों—जैसे बदलते आयरन या विटामिन स्तर के समय।",
                "why_interval": "RDW को हमेशा MCV के साथ देखा जाता है ताकि आकार की समानता का सही अर्थ निकले।",
            },
            "gu": {
                "eli5": "RDW તપાસે છે કે તમારા લાલ રક્તકણો કદમાં એકસરખા છે કે નાના-મોટા મિશ્ર કદના છે.",
                "lab_measure": "લેબ બધા લાલ રક્તકણોના કદમાં રહેલો આંકડાકીય ફેરફાર અને વિવિધતા માપે છે.",
                "mechanism_low": "સામાન્ય RDW સૂચવે છે કે મોટાભાગના રક્તકણો એકસમાન કદના છે.",
                "mechanism_high": "વધુ RDW ત્યારે દેખાય છે જ્યારે લોહીમાં નાના અને મોટા બંને કદના કોષો ભેગા હોય, જે બદલાતા આયર્ન કે વિટામિન સાથે હોઈ શકે.",
                "why_interval": "RDW ને MCV સાથે જોવાથી રક્તકણોની સમાનતા સ્પષ્ટ થાય છે.",
            },
        },
    ),
    (
        re.compile(r"\besr\b|\berythrocyte\s+sedimentation\s+rate\b", re.I),
        {
            "en": {
                "eli5": "ESR measures how fast red blood cells sink to the bottom of a tall thin glass tube in one hour. When inflammation proteins are around, red cells clump together like stacked coins and fall faster.",
                "lab_measure": "The lab places anticoagulated whole blood upright and measures how many millimeters of clear plasma appear at the top after one hour.",
                "mechanism_low": "Lower or in-range ESR means red cells stay suspended without accelerated clumping; polycythemia or altered red-cell shapes can also slow settling.",
                "mechanism_high": "Higher ESR happens when liver-made proteins such as fibrinogen or antibodies increase during inflammation, infection, autoimmune activity, pregnancy, or anemia—causing red cells to stack (rouleaux) and drop faster.",
                "why_interval": "ESR is a general non-specific signal that rises slowly with age, female sex, or anemia; it never pinpoints a single diagnosis by itself.",
            },
            "hi": {
                "eli5": "ESR यह मापता है कि एक पतली खड़ी नली में लाल रक्त कोशिकाएँ एक घंटे में कितनी तेजी से नीचे बैठती हैं। सूजन वाले प्रोटीन होने पर कोशिकाएँ आपस में चिपककर जल्दी नीचे गिरती हैं।",
                "lab_measure": "लैब पूरे खून को एक घंटे सीधा रखकर ऊपर बचे साफ़ तरल की ऊँचाई (mm/hr) मापती है।",
                "mechanism_low": "सामान्य या कम ESR दर्शाता है कि कोशिकाओं का तेजी से जमना या नीचे बैठना नहीं हो रहा।",
                "mechanism_high": "शरीर में सूजन, संक्रमण, एनीमिया या गर्भावस्था के दौरान फ़िब्रिनोजन जैसे प्रोटीन बढ़ने से कोशिकाएँ जल्दी नीचे बैठती हैं।",
                "why_interval": "उम्र और एनीमिया से भी ESR बढ़ सकता है; यह सामान्य सूजन का संकेत देता है पर किसी एक रोग का नाम नहीं बताता।",
            },
            "gu": {
                "eli5": "ESR માપે છે કે એક ઊભી ટ્યુબમાં લાલ રક્તકણો એક કલાકમાં કેટલી ઝડપથી તળિયે બેસે છે. સોજાના પ્રોટીન હોય ત્યારે કોષો ચોંટીને ઝડપથી નીચે બેસે છે.",
                "lab_measure": "લેબ લોહીને એક કલાક સીધું રાખીને ઉપર દેખાતા સ્પષ્ટ પ્રવાહીનું માપ mm/hr માં લે છે.",
                "mechanism_low": "ઓછો કે સામાન્ય ESR દર્શાવે છે કે કોષો ઝડપથી નીચે બેસી રહ્યા નથી.",
                "mechanism_high": "સોજો, ચેપ, એનિમિયા કે ગર્ભાવસ્થામાં ફાઇબ્રિનોજન જેવા પ્રોટીન વધવાથી કોષો ઝડપથી નીચે બેસે છે.",
                "why_interval": "ઉંમર અને એનિમિયા પણ ESR બદલે છે; તે એકલું કોઈ રોગનું નિદાન કરતું નથી.",
            },
        },
    ),
    # --- 4. PLATELETS & PLATELET INDICES ---
    (
        re.compile(r"\b(?:mpv|mean\s+platelet\s+volume|pdw|platelet\s+distribution\s+width|\bpct\b|plateletcrit)\b", re.I),
        {
            "en": {
                "eli5": "Just like red blood cells vary in size, your tiny clotting-bandage platelets do too. These indices check the average size (MPV), size variety (PDW), or total volume share (PCT) of platelets in your blood.",
                "lab_measure": "The hematology analyzer measures platelet volume distribution in femtoliters or blood percentage share.",
                "mechanism_low": "Smaller average platelets can happen when bone marrow produces smaller resting platelets or platelet output slows.",
                "mechanism_high": "Larger platelets (higher MPV or PDW) often appear when the bone marrow releases fresh young platelets rapidly to replace consumed platelets.",
                "why_interval": "Analyzed strictly alongside total platelet count, sample anticoagulant swelling can alter platelet size measurements.",
            },
            "hi": {
                "eli5": "जैसे लाल कोशिकाओं का आकार मापा जाता है, वैसे ही प्लेटलेट्स के औसत आकार (MPV), उनके आकार की विविधता (PDW) और हिस्से (PCT) को ये सूचकांक मापते हैं।",
                "lab_measure": "रक्त विश्लेषक प्लेटलेट कणों के औसत आयतन (fL) या रक्त आयतन में उनके प्रतिशत हिस्से की गणना करता है।",
                "mechanism_low": "छोटे प्लेटलेट मान धीमे अस्थि मज्जा उत्पादन या विश्राम अवस्था से जुड़े हो सकते हैं।",
                "mechanism_high": "बड़े प्लेटलेट्स अक्सर तब दिखते हैं जब अस्थि मज्जा खपत की भरपाई के लिए नए युवा प्लेटलेट्स तेजी से भेजती है।",
                "why_interval": "इन्हें हमेशा कुल प्लेटलेट संख्या के साथ देखा जाता है क्योंकि नमूने में समय के साथ आकार बदल सकता है।",
            },
            "gu": {
                "eli5": "લાલ રક્તકણોની જેમ પ્લેટલેટ્સના સરેરાશ કદ (MPV), કદની વિવિધતા (PDW) અને લોહીમાં તેમનો હિસ્સો (PCT) આ માપ બતાવે છે.",
                "lab_measure": "લેબ મશીન પ્લેટલેટ્સનું સરેરાશ કદ (fL) અથવા કુલ ટકાવારી ભાગ ગણે છે.",
                "mechanism_low": "નાના પ્લેટલેટ્સ ઓછા ઉત્પાદન કે વિશ્રામ અવસ્થા સાથે હોઈ શકે.",
                "mechanism_high": "મોટા પ્લેટલેટ્સ ઘણીવાર ત્યારે દેખાય છે જ્યારે અસ્થિ મજ્જા વપરાયેલા પ્લેટલેટ્સ ભરવા નવા મોટા કોષો છોડે છે.",
                "why_interval": "હંમેશા કુલ પ્લેટલેટ સંખ્યા સાથે જ તેનો અર્થ જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:platelets?|plt|thrombocytes?)\b", re.I),
        {
            "en": {
                "eli5": "Platelets are tiny blood-clotting bandages floating in your blood. Whenever you get a small cut or scrape inside or outside, they rush to plug the leak and stop bleeding.",
                "lab_measure": "The laboratory counts circulating platelet cell fragments derived from bone-marrow megakaryocytes per microliter of blood.",
                "mechanism_low": "Lower counts reduce available clotting plugs when vessels are injured, which can show up clinically if severe as easy bruising or prolonged bleeding; bone-marrow production or peripheral consumption affects numbers.",
                "mechanism_high": "Higher counts (thrombocytosis) often occur reactively during inflammation, iron deficiency, recovery from illness, or less commonly marrow overproduction, which can raise unwanted clotting risk.",
                "why_interval": "Single mild variations around the printed limits are common; platelet counts also depend on sample clumping, medications, and inflammatory states.",
            },
            "hi": {
                "eli5": "प्लेटलेट्स (Platelets) आपके खून में तैरने वाली छोटी मरम्मत पट्टियों जैसी कोशिकाएँ हैं। कहीं चोट लगने पर ये तुरंत इकट्ठा होकर खून का थक्का जमाती हैं और रक्तस्राव रोकती हैं।",
                "lab_measure": "लैब प्रति माइक्रोलीटर खून में तैरते हुए इन प्लेटलेट कणों की संख्या गिनती है।",
                "mechanism_low": "कम संख्या होने पर थक्का बनाने की क्षमता घट सकती है; यह कम निर्माण या शरीर में अधिक खपत से हो सकता है।",
                "mechanism_high": "अधिक प्लेटलेट्स अक्सर शरीर में सूजन, आयरन की कमी, बीमारी से उबरने या अस्थि मज्जा की अधिक सक्रियता से बढ़ सकते हैं।",
                "why_interval": "नमूने में हल्की क्लम्पिंग, दवाओं या सूजन से भी संख्या बदल सकती है, इसलिए एक मान अकेले कारण नहीं बताता।",
            },
            "gu": {
                "eli5": "પ્લેટલેટ્સ તમારા લોહીમાં તરતા નાના મરામત કોષો છે. ક્યાંય ઘસરકો કે ઈજા થાય ત્યારે તે લોહી ગંઠાવીને વહેતું બંધ કરવામાં મદદ કરે છે.",
                "lab_measure": "પ્રયોગશાળા લોહીના એક માઇક્રોલિટર ટીપામાં રહેલા પ્લેટલેટ કણોની સંખ્યા ગણે છે.",
                "mechanism_low": "ઓછા પ્લેટલેટ્સથી લોહી ગંઠાવાની ક્ષમતા ઘટી શકે છે, જે ઓછા ઉત્પાદન અથવા વધુ વપરાશને કારણે થઈ શકે છે.",
                "mechanism_high": "વધુ પ્લેટલેટ્સ સોજો, આયર્નની ઊણપ અથવા અસ્થિ મજ્જાની વધેલી પ્રવૃત્તિ સાથે વધી શકે છે.",
                "why_interval": "દવાઓ, સોજો કે નમૂનાની સ્થિતિ અસર કરી શકે છે, તેથી એક જ પરિણામ નિદાન કરતું નથી.",
            },
        },
    ),
    # --- 5. WHITE BLOOD CELL DIFFERENTIAL SUBTYPES ---
    (
        re.compile(r"\bneutrophil|\banc\b", re.I),
        {
            "en": {
                "eli5": "Neutrophils are your immune system's fastest first-responder firefighters. Made in your bone marrow, they are usually the most common type of white blood cell and rush first to swallow germs or repair irritated tissue.",
                "lab_measure": "The differential count measures the percentage share or absolute count of neutrophils among circulating white blood cells.",
                "mechanism_low": "Reduced neutrophils can lower front-line defense against bacteria, occurring with certain viral suppressions, medicines, or bone-marrow shifts.",
                "mechanism_high": "Increased neutrophils occur when bone marrow rapidly mobilizes innate defenders during bacterial inflammation, tissue stress, physical exertion, or steroid medicines.",
                "why_interval": "Doctors interpret neutrophil percentage alongside absolute neutrophil count and total WBC rather than reacting to one fraction alone.",
            },
            "hi": {
                "eli5": "न्यूट्रोफिल आपकी प्रतिरक्षा प्रणाली के सबसे तेज़ शुरुआती सुरक्षा रक्षक हैं। ये अस्थि मज्जा में बनते हैं और किसी भी संक्रमण या सूजन की जगह सबसे पहले पहुँचते हैं।",
                "lab_measure": "लैब सभी श्वेत रक्त कोशिकाओं में न्यूट्रोफिल का प्रतिशत या वास्तविक संख्या गिनती है।",
                "mechanism_low": "कम न्यूट्रोफिल कुछ वायरल प्रभाव, दवाओं या अस्थि मज्जा बदलाव में दिख सकते हैं।",
                "mechanism_high": "अधिक न्यूट्रोफिल जीवाणु संक्रमण, ऊतक तनाव, भारी व्यायाम या स्टेरॉयड दवाओं के समय अस्थि मज्जा द्वारा कोशिकाएँ भेजने से बढ़ते हैं।",
                "why_interval": "केवल प्रतिशत की बजाय कुल WBC और निरपेक्ष संख्या दोनों को साथ पढ़ा जाता है।",
            },
            "gu": {
                "eli5": "ન્યુટ્રોફિલ તમારા રોગપ્રતિકારક તંત્રના સૌથી ઝડપી પ્રથમ રક્ષક સૈનિકો છે જે જંતુ કે ઈજા સામે સૌથી પહેલા પહોંચે છે.",
                "lab_measure": "લેબ શ્વેત રક્તકણોમાં ન્યુટ્રોફિલની ટકાવારી કે ચોક્કસ સંખ્યા ગણે છે.",
                "mechanism_low": "અમુક વાયરલ અસર, દવાઓ કે અસ્થિ મજ્જાના ફેરફારથી ન્યુટ્રોફિલ ઘટી શકે.",
                "mechanism_high": "બેક્ટેરિયા, સોજો, શારીરિક તણાવ કે દવાઓ દરમિયાન ન્યુટ્રોફિલ વધી શકે.",
                "why_interval": "ફક્ત ટકાવારીને બદલે કુલ WBC સાથે ચોક્કસ સંખ્યા પણ જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\blymphocyte|\balc\b", re.I),
        {
            "en": {
                "eli5": "Lymphocytes (including B cells and T cells) are your immune system's smart memory specialists. They recognize specific viruses, make targeted antibodies, and remember past germs so your body fights faster next time.",
                "lab_measure": "The differential count quantifies how many circulating white blood cells are lymphocytes (as a percentage or absolute cell count).",
                "mechanism_low": "Lower lymphocytes can happen with acute stress hormones, steroid therapy, severe illness redistribution, or reduced immune production.",
                "mechanism_high": "Higher lymphocytes often occur during viral infections or prolonged immune stimulation when B and T cells multiply to coordinate targeted defense.",
                "why_interval": "Because percentages rise automatically when neutrophils drop, clinicians check both absolute count and total WBC together.",
            },
            "hi": {
                "eli5": "लिम्फोसाइट्स (B और T कोशिकाएँ) आपकी प्रतिरक्षा प्रणाली के स्मार्ट विशेषज्ञ हैं जो वायरस को पहचानते हैं, एंटीबॉडी बनाते हैं और पुराने कीटाणुओं की याद रखते हैं।",
                "lab_measure": "यह जाँच कुल श्वेत कोशिकाओं में लिम्फोसाइट्स की हिस्सेदारी या वास्तविक संख्या मापती है।",
                "mechanism_low": "तीव्र तनाव, स्टेरॉयड दवाओं या कुछ संक्रमणों में कोशिकाओं के पुनर्वितरण से संख्या कम दिख सकती है।",
                "mechanism_high": "वायरल संक्रमण या प्रतिरक्षा सक्रियता के समय B और T कोशिकाओं के बढ़ने से लिम्फोसाइट्स अधिक होते हैं।",
                "why_interval": "अन्य श्वेत कोशिका प्रतिशत बदलने पर लिम्फोसाइट प्रतिशत भी बदलता है, इसलिए निरपेक्ष मान व कुल WBC साथ देखे जाते हैं।",
            },
            "gu": {
                "eli5": "લિમ્ફોસાઇટ્સ (B અને T કોષો) રોગપ્રતિકારક તંત્રના સ્માર્ટ નિષ્ણાતો છે જે વાયરસને ઓળખે છે અને એન્ટિબોડી બનાવે છે.",
                "lab_measure": "આ તપાસ શ્વેત રક્તકણોમાં લિમ્ફોસાઇટ્સની ટકાવારી કે ચોક્કસ સંખ્યા ગણે છે.",
                "mechanism_low": "તીવ્ર તણાવ કે સ્ટેરોઇડ દવાઓથી તે ઓછા દેખાઈ શકે.",
                "mechanism_high": "વાયરલ ચેપ કે રોગપ્રતિકારક પ્રતિક્રિયામાં લિમ્ફોસાઇટ્સ વધે છે.",
                "why_interval": "ટકાવારી અન્ય કોષો પર આધાર રાખે છે, તેથી કુલ WBC સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\bmonocyte|\bamc\b", re.I),
        {
            "en": {
                "eli5": "Monocytes are the immune system's heavy-duty cleanup crew. After circulating in blood for a short while, they move into body tissues to swallow dead cells, debris, and lingering germs.",
                "lab_measure": "The analyzer measures the percentage share or absolute count of monocytes in whole blood.",
                "mechanism_low": "Slightly low monocyte shares carry little isolated clinical meaning when total white blood cells are steady.",
                "mechanism_high": "Higher monocytes occur as the immune system recruits cleanup macrophages during recovery from infection, chronic inflammation, or immune stress.",
                "why_interval": "Small percentage swings are normal and always read alongside total WBC and clinical history.",
            },
            "hi": {
                "eli5": "मोनोसाइट्स प्रतिरक्षा प्रणाली के बड़े सफाई कर्मचारी हैं। खून से ऊतकों में जाकर ये मृत कोशिकाओं, मलबे और बचे हुए कीटाणुओं को साफ़ करते हैं।",
                "lab_measure": "जाँच खून में मोनोसाइट कोशिकाओं का प्रतिशत या गिनती मापती है।",
                "mechanism_low": "कुल WBC सामान्य होने पर कम मोनोसाइट प्रतिशत अकेले कोई बड़ा संकेत नहीं माना जाता।",
                "mechanism_high": "संक्रमण से उबरने या पुरानी सूजन के दौरान सफाई कोशिकाओं की ज़रूरत बढ़ने पर मोनोसाइट्स बढ़ सकते हैं।",
                "why_interval": "छोटे उतार-चढ़ाव सामान्य हैं और कुल श्वेत कोशिकाओं के साथ समझे जाते हैं।",
            },
            "gu": {
                "eli5": "મોનોસાઇટ્સ રોગપ્રતિકારક તંત્રના સફાઈ કામદારો છે જે પેશીઓમાં જઈ મૃત કોષો અને કચરો સાફ કરે છે.",
                "lab_measure": "લેબ લોહીમાં મોનોસાઇટ્સની ટકાવારી અથવા સંખ્યા માપે છે.",
                "mechanism_low": "કુલ WBC સ્થિર હોય ત્યારે ઓછા મોનોસાઇટ્સ ભાગ્યે જ ચિંતાજનક હોય છે.",
                "mechanism_high": "ચેપમાંથી સાજા થતી વખતે કે લાંબા સોજામાં મોનોસાઇટ્સ વધી શકે.",
                "why_interval": "તેમને હંમેશા કુલ WBC સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\beosinophil|\baec\b", re.I),
        {
            "en": {
                "eli5": "Eosinophils are specialized white blood cells that act like body guards against allergies, asthma triggers, and larger invaders such as parasites.",
                "lab_measure": "The differential count quantifies the proportion or count of eosinophil granulocytes in circulating blood.",
                "mechanism_low": "Low or zero eosinophil percentages are commonly seen in healthy blood or during stress hormone shifts.",
                "mechanism_high": "Elevated eosinophils occur when immune signals release allergic mediators—commonly linked with allergies, asthma, eczema, medicine sensitivities, or parasitic exposure.",
                "why_interval": "Because normal baseline percentages are very small, absolute eosinophil counts and clinical allergy history are key.",
            },
            "hi": {
                "eli5": "इओसिनोफिल विशेष श्वेत कोशिकाएँ हैं जो एलर्जी, अस्थमा और परजीवियों के विरुद्ध शरीर की रक्षा करती हैं।",
                "lab_measure": "लैब रक्त में इओसिनोफिल कोशिकाओं की हिस्सेदारी या कुल संख्या मापती है।",
                "mechanism_low": "कम या शून्य प्रतिशत सामान्य लोगों में भी दिख सकता है।",
                "mechanism_high": "एलर्जी, दमा, त्वचा संवेदनशीलता, कुछ दवाओं या परजीवी संक्रमण में इओसिनोफिल बढ़ सकते हैं।",
                "why_interval": "कम आधार सीमा होने के कारण निरपेक्ष इओसिनोफिल गिनती और एलर्जी इतिहास देखा जाता है।",
            },
            "gu": {
                "eli5": "ઇઓસિનોફિલ ખાસ શ્વેત રક્તકણો છે જે એલર્જી, અસ્થમા અને પરોપજીવીઓ સામે રક્ષણ આપે છે.",
                "lab_measure": "લેબ લોહીમાં ઇઓસિનોફિલની ટકાવારી કે ચોક્કસ સંખ્યા ગણે છે.",
                "mechanism_low": "ઓછું કે શૂન્ય પ્રમાણ તંદુરસ્ત લોકોમાં પણ સામાન્ય હોઈ શકે.",
                "mechanism_high": "એલર્જી, અસ્થમા, ચામડીની પ્રતિક્રિયા, દવાઓ કે પરોપજીવી ચેપમાં તે વધી શકે.",
                "why_interval": "એલર્જીના ઇતિહાસ અને કુલ WBC સાથે તેને જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\bbasophil", re.I),
        {
            "en": {
                "eli5": "Basophils are the rarest white blood cells—tiny alarm bells carrying histamine that help kick off allergic reactions and blood-flow responses when triggered.",
                "lab_measure": "The hematology counter measures the tiny fraction or count of basophil cells in circulating blood.",
                "mechanism_low": "Zero or near-zero basophil percentages are completely expected in healthy individuals because baseline numbers are tiny.",
                "mechanism_high": "Higher basophils can appear with persistent allergic responses, hypothyroidism, or certain marrow proliferation shifts.",
                "why_interval": "Because basophils normally make up around one percent or less, automated small variations require repeat or smear correlation if persistently elevated.",
            },
            "hi": {
                "eli5": "बेसोफिल सबसे कम संख्या में पाए जाने वाले श्वेत रक्त कण हैं—ये हिस्टामाइन छोड़कर एलर्जी और सूजन का अलार्म बजाते हैं।",
                "lab_measure": "लैब रक्त में बेसोफिल कोशिकाओं की बहुत छोटी हिस्सेदारी मापती है।",
                "mechanism_low": "शून्य या लगभग शून्य मान स्वस्थ लोगों में बिल्कुल सामान्य होता है।",
                "mechanism_high": "लंबे समय की एलर्जी, कुछ हार्मोनल बदलाव या अस्थि मज्जा बदलाव में बेसोफिल बढ़ सकते हैं।",
                "why_interval": "इनका आधार स्तर अत्यंत कम होता है, इसलिए हल्के बदलावों की पुष्टि अन्य CBC मानों से की जाती है।",
            },
            "gu": {
                "eli5": "બેસોફિલ સૌથી ઓછા પ્રમાણમાં રહેતા શ્વેત રક્તકણો છે જે એલર્જી વખતે હિસ્ટામાઇન છોડીને સંકેત આપે છે.",
                "lab_measure": "લેબ લોહીમાં બેસોફિલની સૂક્ષ્મ ટકાવારી ગણે છે.",
                "mechanism_low": "શૂન્ય કે ખૂબ ઓછું પ્રમાણ તંદુરસ્ત લોકોમાં સામાન્ય છે.",
                "mechanism_high": "લાંબી એલર્જી કે અસ્થિ મજ્જાના ફેરફારોમાં બેસોફિલ વધી શકે.",
                "why_interval": "સામાન્ય ટકાવારી ખૂબ નાની હોવાથી અન્ય CBC આંકડા સાથે જોવાય છે.",
            },
        },
    ),
    # --- 6. GLUCOSE ---
    (
        re.compile(r"\b(?:fasting\s+blood\s+glucose|random\s+blood\s+glucose|postprandial|fbs|rbs|ppbs|glucose|blood\s+sugar)\b", re.I),
        {
            "en": {
                "eli5": "Glucose is the everyday sugar fuel your body uses to run your brain, muscles, and heart—much like petrol for a car. Checking blood glucose shows how much sugar fuel is floating in your blood right now.",
                "lab_measure": "The laboratory measures the concentration of dissolved glucose molecules in the liquid plasma/serum after separating out blood cells.",
                "mechanism_low": "When blood glucose falls too low, brain and nerve cells receive less immediate fuel, stimulating counter-regulatory hormones (glucagon, adrenaline); this can occur with diabetes medicines or prolonged fasting.",
                "mechanism_high": "When glucose stays elevated, cells may not be absorbing glucose smoothly in response to insulin (insulin resistance) or insulin output from pancreatic beta cells may be lower, keeping more sugar in circulation; recent meals, acute stress, infection, or steroids also raise readings temporarily.",
                "why_interval": "Because blood glucose fluctuates with meals, sleep, stress hormones, and fasting timing, one reading slightly above or within the printed interval does not diagnose diabetes on its own—repeat or HbA1c confirmation is needed clinically.",
            },
            "hi": {
                "eli5": "ग्लूकोज़ वह साधारण शुगर (ईंधन) है जिससे आपका दिमाग, मांसपेशियाँ और दिल चलते हैं—ठीक वैसे जैसे कार के लिए पेट्रोल। यह जाँच बताती है कि इस समय खून में कितना ईंधन घूम रहा है।",
                "lab_measure": "प्रयोगशाला रक्त की तरल परत (प्लाज़्मा/सीरम) में घुले ग्लूकोज़ की सटीक मात्रा मापती है।",
                "mechanism_low": "ग्लूकोज़ बहुत कम होने पर दिमाग व तंत्रिकाओं को तुरंत ऊर्जा कम मिलती है और शरीर ग्लूकागन व एड्रेनालाईन जैसे हार्मोन छोड़ता है।",
                "mechanism_high": "ग्लूकोज़ बढ़ा होने का अर्थ हो सकता है कि कोशिकाएँ इंसुलिन के संकेत पर शुगर को उतनी आसानी से अंदर नहीं ले पा रहीं या अग्न्याशय से इंसुलिन कम निकल रहा है; भोजन, तनाव या बीमारी भी इसे अस्थायी रूप से बढ़ा सकते हैं।",
                "why_interval": "भोजन, नींद, तनाव और उपवास के समय से यह मान बदलता है; इसलिए सीमा से थोड़ा ऊपर होने मात्र से मधुमेह का निदान तय नहीं होता।",
            },
            "gu": {
                "eli5": "ગ્લુકોઝ એ સાદી ખાંડ (ઈંધણ) છે જેનાથી તમારું મગજ, સ્નાયુઓ અને હૃદય કામ કરે છે—જેમ ગાડી માટે પેટ્રોલ. આ તપાસ બતાવે છે કે અત્યારે લોહીમાં કેટલું ઈંધણ વહી રહ્યું છે.",
                "lab_measure": "લેબ લોહીના પ્રવાહી ભાગમાં ઓગળેલા ગ્લુકોઝના અણુઓની સાંદ્રતા માપે છે.",
                "mechanism_low": "ગ્લુકોઝ ઘણું ઓછું થાય ત્યારે મગજને તાત્કાલિક ઊર્જા ઓછી મળે છે અને શરીરના સહાયક હોર્મોન્સ સક્રિય થાય છે.",
                "mechanism_high": "ગ્લુકોઝ વધારે રહે ત્યારે કોષો ઇન્સ્યુલિનની મદદથી ખાંડ અંદર ન લઈ શકતા હોય કે ઇન્સ્યુલિન ઓછું હોય તેવું બની શકે; તણાવ, બીમારી કે ખાધાનો સમય પણ અસર કરે છે.",
                "why_interval": "ભોજન, તણાવ અને ઉપવાસના કલાકોથી આંકડો બદલાતો હોવાથી એક વાર વધારે આવવાથી ડાયાબિટીસનું નિદાન નક્કી થતું નથી.",
            },
        },
    ),
    # --- 7. LIVER PANEL & PROTEINS (ALP, GGT, BILIRUBIN, PROTEINS BEFORE ALT/AST) ---
    (
        re.compile(r"\bbilirubin\b|\btbil\b|\bdbil\b|\bibil\b", re.I),
        {
            "en": {
                "eli5": "Every day old red blood cells retire and recycle. Their red hemoglobin turns into a yellowish pigment called bilirubin. Your liver acts like a processing plant that packs bilirubin into bile and sends it out into digestion.",
                "lab_measure": "The chemistry analyzer measures total, direct (liver-processed), or indirect (pre-liver) bilirubin pigment dissolved in serum.",
                "mechanism_low": "Low bilirubin levels generally reflect rapid clearance and are rarely a medical concern.",
                "mechanism_high": "Higher bilirubin occurs when red blood cells break down faster than normal (raising unconjugated bilirubin), when liver cells process pigment slowly (such as benign Gilbert trait or hepatitis), or when bile flow slows down.",
                "why_interval": "Doctors always interpret bilirubin with liver enzymes (ALT, AST, ALP) and CBC red-cell markers to see whether yellow pigment reflects red-cell turnover, processing pace, or bile drainage.",
            },
            "hi": {
                "eli5": "रोज़ पुरानी लाल रक्त कोशिकाएँ टूटती हैं और उनका हीमोग्लोबिन बिलीरुबिन नामक पीले रंग में बदल जाता है। आपका लिवर इसे पित्त के रास्ते बाहर भेजकर खून को साफ़ रखता है।",
                "lab_measure": "प्रयोगशाला रक्त सीरम में कुल, प्रत्यक्ष (लिवर द्वारा संसाधित) या अप्रत्यक्ष बिलीरुबिन की मात्रा मापती है।",
                "mechanism_low": "कम बिलीरुबिन सामान्यतः तेज़ निकासी को दर्शाता है और चिंता का विषय नहीं होता।",
                "mechanism_high": "बिलीरुबिन तब बढ़ता है जब लाल कोशिकाएँ तेज़ी से टूटें, लिवर इसे धीरे प्रोसेस करे या पित्त प्रवाह धीमा हो।",
                "why_interval": "सही कारण जानने के लिए बिलीरुबिन को ALT, AST, ALP और हीमोग्लोबिन के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "દરરોજ જૂના લાલ રક્તકણો તૂટે છે અને તેમાંથી બિલીરૂબિન નામનો પીળો રંગ બને છે. તમારું લિવર તેને પિત્ત વાટે પાચનતંત્રમાં બહાર મોકલે છે.",
                "lab_measure": "લેબ લોહીના સીરમમાં કુલ, ડાયરેક્ટ કે ઇન્ડાયરેક્ટ બિલીરૂબિનનું પ્રમાણ માપે છે.",
                "mechanism_low": "ઓછું બિલીરૂબિન સામાન્ય રીતે ચિંતાનો વિષય નથી.",
                "mechanism_high": "લાલ રક્તકણો ઝડપથી તૂટે, લિવર ધીમે પ્રક્રિયા કરે કે પિત્ત વહન ધીમું પડે ત્યારે બિલીરૂબિન વધી શકે.",
                "why_interval": "તેને હંમેશા ALT, AST, ALP અને હિમોગ્લોબિન સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:alp|alkaline\s+phosphatase)\b", re.I),
        {
            "en": {
                "eli5": "Alkaline phosphatase (ALP) is a helper enzyme found mostly in two busy places: the bile tubes inside your liver and the growing/repairing cells inside your bones (as well as placenta during pregnancy).",
                "lab_measure": "The laboratory measures ALP enzymatic activity inside serum in units per liter (U/L).",
                "mechanism_low": "Lower ALP occasionally accompanies nutritional zinc/magnesium shortfalls or rare inherited low-enzyme states.",
                "mechanism_high": "Higher ALP occurs naturally in growing children and teenagers or during bone fracture healing, during pregnancy, or when bile drainage in liver bile ducts faces resistance.",
                "why_interval": "Because ALP comes from both bone and liver, doctors check GGT and bilirubin alongside it to tell which tissue contributed the rise.",
            },
            "hi": {
                "eli5": "अल्कलाइन फॉस्फेटेज (ALP) मुख्य रूप से दो जगहों पर काम करने वाला एंज़ाइम है: लिवर की पित्त नलियों में और हड्डियों के निर्माण व मरम्मत करने वाली कोशिकाओं में।",
                "lab_measure": "प्रयोगशाला सीरम में ALP एंज़ाइम की रासायनिक सक्रियता (U/L) मापती है।",
                "mechanism_low": "कम ALP कभी-कभी पोषक तत्वों (जैसे ज़िंक) की कमी से जुड़ा हो सकता है।",
                "mechanism_high": "बच्चों के बढ़ने के समय, हड्डी जुड़ते समय, गर्भावस्था में या लिवर से पित्त निकासी धीमी होने पर ALP बढ़ सकता है।",
                "why_interval": "हड्डी और लिवर दोनों से आने के कारण डॉक्टर इसे GGT और बिलीरुबिन के साथ मिलाकर देखते हैं।",
            },
            "gu": {
                "eli5": "આલ્કલાઇન ફોસ્ફેટેઝ (ALP) મુખ્યત્વે બે જગ્યાએ જોવા મળતો એન્ઝાઇમ છે: લિવરની પિત્તનળીઓ અને હાડકાં બનાવતી કોષિકાઓ.",
                "lab_measure": "લેબ લોહીમાં ALP એન્ઝાઇમની સક્રિયતા (U/L) માપે છે.",
                "mechanism_low": "ઓછો ALP ક્યારેક પોષક તત્વોની ઊણપ સાથે હોઈ શકે.",
                "mechanism_high": "બાળકોના વિકાસ સમયે, હાડકું સાંધતી વખતે, ગર્ભાવસ્થામાં કે પિત્તનળીમાં અવરોધ સમયે ALP વધી શકે.",
                "why_interval": "તે હાડકાં કે લિવરમાંથી ક્યાંથી આવ્યું છે તે જોવા GGT અને બિલીરૂબિન સાથે તપાસાય છે.",
            },
        },
    ),
    (
        re.compile(r"\bggt\b|\bgamma[- ]?glutamyl", re.I),
        {
            "en": {
                "eli5": "GGT is a detox-and-bile enzyme living mostly inside liver and bile-duct cells. Think of it as a liver enzyme partner that helps confirm whether an elevated ALP comes from the liver rather than bones.",
                "lab_measure": "The assay measures gamma-glutamyl transferase enzyme activity in blood serum (U/L).",
                "mechanism_low": "Low or in-range GGT is reassuring against biliary-tract enzyme elevation.",
                "mechanism_high": "Higher GGT happens when bile flow slows, liver cells face metabolic irritation, or liver enzymes are induced by alcohol or certain medicines.",
                "why_interval": "GGT is very sensitive to recent alcohol and certain medicines, so doctors review it alongside ALP, ALT, AST, and medication history.",
            },
            "hi": {
                "eli5": "GGT मुख्यतः लिवर और पित्त नलियों की कोशिकाओं में रहने वाला एंज़ाइम है। यह समझने में मदद करता है कि बढ़ा हुआ ALP लिवर से आ रहा है या हड्डियों से।",
                "lab_measure": "यह जाँच सीरम में GGT एंज़ाइम की सक्रियता (U/L) मापती है।",
                "mechanism_low": "सामान्य या कम GGT पित्त-नली में बड़े दबाव न होने का संकेत देता है।",
                "mechanism_high": "पित्त प्रवाह में रुकावट, लिवर तनाव, शराब या कुछ दवाओं के असर से GGT बढ़ सकता है।",
                "why_interval": "यह दवाओं व शराब के प्रति संवेदनशील है, इसलिए इसे ALP, ALT और AST के साथ पढ़ा जाता है।",
            },
            "gu": {
                "eli5": "GGT મુખ્યત્વે લિવર અને પિત્તનળીઓના કોષોમાં રહેલો એન્ઝાઇમ છે જે ALP નો સ્ત્રોત લિવર છે કે હાડકાં તે ઓળખવામાં મદદ કરે છે.",
                "lab_measure": "લેબ લોહીમાં GGT એન્ઝાઇમની સક્રિયતા (U/L) માપે છે.",
                "mechanism_low": "સામાન્ય GGT પિત્તનળીમાં દબાણ ન હોવાનું દર્શાવે છે.",
                "mechanism_high": "પિત્ત વહનમાં અવરોધ, લિવર પર દબાણ, દારૂ કે દવાઓની અસરથી GGT વધી શકે.",
                "why_interval": "દવાઓની અસર પડતી હોવાથી તેને ALP, ALT અને AST સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:albumin|globulin|total\s+protein|a:g\s*ratio|albumin\s*/\s*globulin)\b", re.I),
        {
            "en": {
                "eli5": "Your blood carries two big families of proteins: albumin (made by your liver like sponges that keep water inside blood vessels and carry hormones/nutrients) and globulins (which include infection-fighting antibodies made by immune cells). Total protein adds both together.",
                "lab_measure": "The chemistry analyzer measures total dissolved protein or specific albumin/globulin protein concentrations (or their ratio).",
                "mechanism_low": "Lower albumin can reflect reduced liver protein synthesis, protein loss through kidneys or gut, acute inflammation shifting liver priorities, or extra body water dilution.",
                "mechanism_high": "Higher total protein or globulin can occur with dehydration concentrating proteins or during increased immune antibody production.",
                "why_interval": "Reviewed with liver enzymes, kidney urine protein, and hydration, isolated mild protein shifts never diagnose organ failure by themselves.",
            },
            "hi": {
                "eli5": "खून में प्रोटीन के दो मुख्य समूह होते हैं: एल्ब्यूमिन (लिवर द्वारा बना प्रोटीन जो नसों में पानी रोकता और पोषक तत्व ढोता है) और ग्लोब्युलिन (प्रतिरक्षा एंटीबॉडी प्रोटीन)। कुल प्रोटीन दोनों का जोड़ है।",
                "lab_measure": "लैब रक्त तरल में घुले कुल प्रोटीन, एल्ब्यूमिन या ग्लोब्युलिन (या उनके अनुपात) की सांद्रता मापती है।",
                "mechanism_low": "कम एल्ब्यूमिन लिवर में कम निर्माण, गुर्दे से प्रोटीन रिसाव, सूजन या अतिरिक्त तरल से हो सकता है।",
                "mechanism_high": "ऊँचा प्रोटीन या ग्लोब्युलिन डिहाइड्रेशन या अधिक एंटीबॉडी बनने के समय दिख सकता है।",
                "why_interval": "सही अर्थ के लिए इसे लिवर एंज़ाइम, मूत्र प्रोटीन और पानी की स्थिति के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "લોહીમાં પ્રોટીનના બે મુખ્ય ભાગ છે: આલ્બ્યુમિન (લિવર બનાવે છે જે નસોમાં પાણી જાળવે છે) અને ગ્લોબ્યુલિન (રોગપ્રતિકારક એન્ટિબોડી). કુલ પ્રોટીન બંનેનો સરવાળો છે.",
                "lab_measure": "લેબ લોહીમાં કુલ પ્રોટીન, આલ્બ્યુમિન કે ગ્લોબ્યુલિનનું પ્રમાણ (અથવા ગુણોત્તર) માપે છે.",
                "mechanism_low": "ઓછું આલ્બ્યુમિન લિવરમાં ઓછા નિર્માણ, કિડનીમાંથી નુકસાન કે સોજામાં થઈ શકે.",
                "mechanism_high": "વધુ પ્રોટીન કે ગ્લોબ્યુલિન ડિહાઇડ્રેશન કે વધુ એન્ટિબોડી બનવાથી હોઈ શકે.",
                "why_interval": "લિવર એન્ઝાઇમ અને મૂત્ર પ્રોટીન સાથે તેને સરખાવવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:alt|sgpt|ast|sgot)\b", re.I),
        {
            "en": {
                "eli5": "ALT (SGPT) and AST (SGOT) are microscopic worker enzymes that normally stay tucked inside liver cells (and in muscle or heart cells for AST) helping process nutrients. When cell membranes get irritated or stressed, extra enzyme leaks out into blood.",
                "lab_measure": "The lab measures how fast these aminotransferase enzymes catalyze a reaction in serum (in U/L).",
                "mechanism_low": "In-range or lower enzyme activity indicates low cell leakage and stable membrane integrity.",
                "mechanism_high": "Elevated ALT or AST happens when liver cells (or skeletal/heart muscle cells for AST) face fatty buildup, viral irritation, medicine processing load, or strenuous exercise—releasing intracellular enzymes into circulation without measuring remaining liver capacity directly.",
                "why_interval": "Reading ALT and AST side by side clarifies whether elevation looks primarily liver-predominant (higher ALT) or mixed with muscle exertion (higher AST).",
            },
            "hi": {
                "eli5": "ALT (SGPT) और AST (SGOT) लिवर की कोशिकाओं (और AST मांसपेशियों/दिल) के अंदर रहने वाले सहायक एंज़ाइम हैं। जब कोशिकाओं पर दबाव या सूजन आती है, तो कुछ एंज़ाइम खून में निकल आते हैं।",
                "lab_measure": "प्रयोगशाला सीरम में इन एंज़ाइमों की रासायनिक गतिविधि (U/L) मापती है।",
                "mechanism_low": "सीमा के भीतर या कम स्तर दर्शाता है कि कोशिकाओं से असामान्य रिसाव नहीं हो रहा।",
                "mechanism_high": "लिवर में चर्बी जमाव, संक्रमण, दवाओं के असर या भारी व्यायाम (विशेषकर AST के लिए) से ये एंज़ाइम खून में बढ़ सकते हैं।",
                "why_interval": "ALT और AST दोनों को साथ देखने से लिवर बनाम मांसपेशी प्रभाव का अंतर समझने में मदद मिलती है।",
            },
            "gu": {
                "eli5": "ALT (SGPT) અને AST (SGOT) લિવરના કોષો (અને AST સ્નાયુઓ/હૃદય) માં રહેલા એન્ઝાઇમ છે. કોષો પર દબાણ આવે ત્યારે તે લોહીમાં ભળે છે.",
                "lab_measure": "લેબ લોહીમાં આ એન્ઝાઇમની રાસાયણિક સક્રિયતા (U/L) માપે છે.",
                "mechanism_low": "સામાન્ય સ્તર સૂચવે છે કે કોષોમાંથી રિસાવ મર્યાદિત છે.",
                "mechanism_high": "લિવરમાં ચરબી, સોજો, દવાઓ કે ભારે કસરત (ખાસ કરીને AST) થી આ મૂલ્ય વધી શકે.",
                "why_interval": "ALT અને AST સાથે જોવાથી લિવર કે સ્નાયુઓનો સંદર્ભ સ્પષ્ટ થાય છે.",
            },
        },
    ),
    # --- 8. RENAL & URIC ACID ---
    (
        re.compile(r"\b(?:uric\s+acid|urate)\b", re.I),
        {
            "en": {
                "eli5": "Whenever your body breaks down natural DNA building blocks called purines (from cells and foods like meats or seafood), it produces uric acid. Your kidneys normally filter uric acid out through urine.",
                "lab_measure": "The laboratory measures dissolved uric acid concentration in serum (mg/dL).",
                "mechanism_low": "Lower uric acid can accompany increased renal clearance, low dietary purine intake, or certain medicines.",
                "mechanism_high": "Higher uric acid occurs when the kidneys clear less urate or the body creates more from high-purine diets, cell turnover, dehydration, or kidney slowing—which can sometimes form needle-like crystals inside joints or kidney stones.",
                "why_interval": "High uric acid by itself does not diagnose gout without joint symptoms, because many people have elevated blood levels without crystals.",
            },
            "hi": {
                "eli5": "जब शरीर कोशिकाओं या भोजन (जैसे मांस या दालों के प्यूरीन) को तोड़ता है, तो यूरिक एसिड बनता है। गुर्दे इसे मूत्र के रास्ते बाहर निकाल देते हैं।",
                "lab_measure": "लैब रक्त सीरम में घुले यूरिक एसिड की मात्रा (mg/dL) मापती है।",
                "mechanism_low": "कम यूरिक एसिड अधिक गुर्दा निकासी या हल्के आहार से हो सकता है।",
                "mechanism_high": "अधिक यूरिक एसिड गुर्दों से कम निकासी, प्यूरीन-युक्त भोजन, पानी की कमी या दवाओं से बढ़ सकता है—जो कभी जोड़ों में क्रिस्टल या पथरी से जुड़ सकता है।",
                "why_interval": "जोड़ों में दर्द या लक्षणों के बिना अकेला बढ़ा यूरिक एसिड गाउट रोग की पुष्टि नहीं करता।",
            },
            "gu": {
                "eli5": "શરીર જ્યારે ખોરાક અને કોષોના પ્યુરિન ઘટકોનું વિઘટન કરે છે ત્યારે યુરિક એસિડ બને છે, જેને કિડની મૂત્ર વાટે બહાર કાઢે છે.",
                "lab_measure": "લેબ લોહીમાં ઓગળેલા યુરિક એસિડનું પ્રમાણ (mg/dL) માપે છે.",
                "mechanism_low": "ઓછું યુરિક એસિડ વધુ કિડની નિકાલ કે હળવા ખોરાક સાથે હોઈ શકે.",
                "mechanism_high": "કિડનીથી ઓછો નિકાલ, વધુ પ્યુરિન ખોરાક કે ડિહાઇડ્રેશનથી યુરિક એસિડ વધી શકે, જે ક્યારેક સાંધા કે પથરીમાં સ્ફટિક બનાવી શકે.",
                "why_interval": "સાંધાના લક્ષણો વગર એકલા વધેલા યુરિક એસિડથી ગાઉટનું નિદાન થતું નથી.",
            },
        },
    ),
    (
        re.compile(r"\b(?:creatinine|serum\s+creatinine)\b", re.I),
        {
            "en": {
                "eli5": "Every day, normal muscle activity creates a harmless leftover called creatinine at a steady pace. Your kidneys act like two filters that wash creatinine out of your blood into urine.",
                "lab_measure": "The lab measures creatinine waste concentration remaining in serum (mg/dL).",
                "mechanism_low": "Lower creatinine typically reflects lighter muscle mass, aging muscle reduction, pregnancy fluid expansion, or low protein intake rather than kidney harm.",
                "mechanism_high": "Higher creatinine occurs when kidney glomerular filtration slows down—allowing creatinine to accumulate—or temporarily after intense muscle exercise, meat meals, dehydration, or medicines that block tubular creatinine secretion.",
                "why_interval": "Because muscular people naturally make more creatinine than frail individuals, creatinine is converted into an age-adjusted eGFR for cleaner filtration interpretation.",
            },
            "hi": {
                "eli5": "हर दिन सामान्य मांसपेशियों के काम से क्रिएटिनिन नामक प्राकृतिक अवशिष्ट बनता है। आपके गुर्दे छलनी की तरह इसे खून से छानकर मूत्र में निकालते हैं।",
                "lab_measure": "लैब रक्त सीरम में बचे क्रिएटिनिन की सांद्रता (mg/dL) मापती है।",
                "mechanism_low": "कम क्रिएटिनिन अक्सर कम मांसपेशी द्रव्यमान या गर्भावस्था से जुड़ा होता है और गुर्दे की क्षति नहीं दर्शाता।",
                "mechanism_high": "गुर्दों की छानने की गति कम होने, पानी की कमी (डिहाइड्रेशन), भारी व्यायाम या कुछ दवाओं से क्रिएटिनिन बढ़ सकता है।",
                "why_interval": "मांसपेशियों की मात्रा हर व्यक्ति में अलग होती है, इसलिए बेहतर आकलन के लिए उम्र के साथ eGFR देखा जाता है।",
            },
            "gu": {
                "eli5": "દરરોજ સ્નાયુઓના કામથી ક્રિએટિનિન નામનો કુદરતી કચરો બને છે, જેને તમારી કિડની લોહીમાંથી ગાળીને મૂત્રમાં કાઢે છે.",
                "lab_measure": "લેબ લોહીમાં બાકી રહેલા ક્રિએટિનિનની માત્રા (mg/dL) માપે છે.",
                "mechanism_low": "ઓછું ક્રિએટિનિન મોટે ભાગે ઓછા સ્નાયુ દ્રવ્યમાન સાથે સંકળાયેલું હોય છે.",
                "mechanism_high": "કિડનીની ગાળણ ગતિ ધીમી પડવાથી, ડિહાઇડ્રેશન, ભારે કસરત કે દવાઓથી ક્રિએટિનિન વધી શકે.",
                "why_interval": "સ્નાયુઓના તફાવતને કારણે ક્રિએટિનિનને eGFR અને યુરિયા સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:blood\s+urea|\bbun\b|\burea\b)\b", re.I),
        {
            "en": {
                "eli5": "When your body digests protein from food, it turns nitrogen leftovers into ammonia and then safer urea inside your liver. Your kidneys filter urea out through urine.",
                "lab_measure": "The assay measures circulating urea (or blood urea nitrogen, BUN) dissolved in serum.",
                "mechanism_low": "Lower urea can reflect low dietary protein intake, overhydration, or reduced liver urea synthesis.",
                "mechanism_high": "Higher urea happens when kidney filtration slows, during dehydration (when kidneys reabsorb urea avidly), after high-protein meals, or during faster tissue protein breakdown.",
                "why_interval": "Because hydration and food protein swing urea rapidly, doctors always compare urea directly with serum creatinine before assessing kidney filtration.",
            },
            "hi": {
                "eli5": "प्रोटीन के पाचन से बनने वाले नाइट्रोजन अवशिष्ट को लिवर सुरक्षित यूरिया में बदलता है, और गुर्दे इसे खून से छानकर बाहर निकाल देते हैं।",
                "lab_measure": "यह जाँच सीरम में घुले ब्लड यूरिया या यूरिया नाइट्रोजन (BUN) की मात्रा मापती है।",
                "mechanism_low": "कम यूरिया कम प्रोटीन आहार या अधिक पानी पीने से दिख सकता है।",
                "mechanism_high": "गुर्दे से धीमी छनाई, पानी की कमी (डिहाइड्रेशन) या अधिक प्रोटीन भोजन से यूरिया बढ़ सकता है।",
                "why_interval": "पानी व आहार का तुरंत असर पड़ने से यूरिया को हमेशा क्रिएटिनिन के साथ मिलाकर देखा जाता है।",
            },
            "gu": {
                "eli5": "પ્રોટીનના પાચન પછી લિવર નાઇટ્રોજન કચરાને યુરિયામાં ફેરવે છે, જેને કિડની મૂત્ર વાટે બહાર કાઢે છે.",
                "lab_measure": "લેબ લોહીમાં ઓગળેલા બ્લડ યુરિયા અથવા BUN નું પ્રમાણ માપે છે.",
                "mechanism_low": "ઓછું યુરિયા ઓછા પ્રોટીન આહાર કે વધુ પાણી પીવાથી હોઈ શકે.",
                "mechanism_high": "કિડનીની ગતિ ધીમી પડવાથી, ડિહાઇડ્રેશન કે વધુ પ્રોટીન ખોરાકથી યુરિયા વધી શકે.",
                "why_interval": "ખોરાક અને પાણીની અસરને કારણે તેને હંમેશા ક્રિએટિનિન સાથે જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:egfr|estimated\s+gfr|glomerular\s+filtration)\b", re.I),
        {
            "en": {
                "eli5": "Think of eGFR as a speedometer showing how many milliliters of blood waste your kidneys' tiny filters clean every minute.",
                "lab_measure": "The lab calculates estimated glomerular filtration rate using your creatinine measurement, age, and standardized reference equations.",
                "mechanism_low": "Lower eGFR indicates slower waste filtration across kidney glomeruli, which can accompany temporary dehydration, medications, or chronic kidney changes.",
                "mechanism_high": "Higher eGFR simply reflects brisk estimated clearance and is rarely a medical concern on its own.",
                "why_interval": "Because eGFR is an estimate affected by muscle mass, hydration, and creatinine stability, clinicians interpret it over multiple readings alongside urinalysis.",
            },
            "hi": {
                "eli5": "eGFR को एक स्पीडोमीटर समझें जो दिखाता है कि आपके गुर्दे हर मिनट खून से कितने मिलीलीटर अपशिष्ट साफ़ कर रहे हैं।",
                "lab_measure": "लैब क्रिएटिनिन, उम्र और मानक सूत्र की मदद से गुर्दों की अनुमानित छानने की दर निकालती है।",
                "mechanism_low": "कम eGFR का अर्थ गुर्दों द्वारा छानने की गति धीमी होना है, जो पानी की कमी, दवाओं या गुर्दे के बदलाव से हो सकता है।",
                "mechanism_high": "अधिक eGFR सामान्यतः तेज़ अनुमानित सफाई को दर्शाता है और अकेले चिंता का विषय नहीं होता।",
                "why_interval": "चूँकि यह एक अनुमान है, इसलिए इसे पिछले मानों, क्रिएटिनिन और मूत्र जाँच के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "eGFR ને એક સ્પીડોમીટર સમજો જે બતાવે છે કે તમારી કિડની દર મિનિટે લોહીમાંથી કેટલો કચરો સાફ કરે છે.",
                "lab_measure": "લેબ ક્રિએટિનિન, ઉંમર અને પ્રમાણિત સૂત્રની મદદથી કિડનીની અંદાજિત ગાળણ ગતિ ગણે છે.",
                "mechanism_low": "ઓછો eGFR દર્શાવે છે કે કિડનીની ગાળણ ગતિ ધીમી પડી છે, જે ડિહાઇડ્રેશન કે દવાઓથી પણ થઈ શકે.",
                "mechanism_high": "વધુ eGFR સામાન્ય રીતે ઝડપી ગાળણ અંદાજ બતાવે છે.",
                "why_interval": "આ એક અંદાજ હોવાથી તેને ક્રિએટિનિન અને મૂત્ર પરીક્ષણો સાથે જોવામાં આવે છે.",
            },
        },
    ),
    # --- 9. INDIVIDUAL LIPID SUBTYPES (LDL / HDL / TRIGLYCERIDES / TOTAL CHOLESTEROL) ---
    (
        re.compile(r"\bldl\b|low[- ]?density\s+lipoprotein", re.I),
        {
            "en": {
                "eli5": "Cholesterol cannot float in watery blood alone, so your liver packs it into tiny cargo spheres. LDL is the 'delivery van' particle that drops cholesterol out to body cells and artery walls—if too many vans crowd the road, extra cargo can get left behind inside blood vessels.",
                "lab_measure": "The laboratory measures or calculates cholesterol mass carried specifically inside low-density lipoprotein (LDL) particles in serum.",
                "mechanism_low": "Lower LDL reduces the quantity of cholesterol-bearing apolipoprotein B particles available to infiltrate arterial linings over time.",
                "mechanism_high": "Elevated LDL increases cholesterol deposition along blood vessel walls, which over years contributes to atherosclerotic plaque risk—depending heavily on blood pressure, blood sugar, smoking, and age.",
                "why_interval": "Labs print a one-sided upper cutoff for LDL rather than two walls because lower risk corresponds with staying below target thresholds.",
            },
            "hi": {
                "eli5": "कोलेस्ट्रॉल सीधे पानी जैसे खून में नहीं घुलता, इसलिए लिवर उसे छोटे कैप्सूल में भरता है। LDL 'डिलीवरी वैन' है जो कोलेस्ट्रॉल ऊतकों तक ले जाता है—अधिक वैन होने पर अतिरिक्त वसा नसों की दीवारों में जम सकती है।",
                "lab_measure": "प्रयोगशाला रक्त में विशेष रूप से LDL कणों के भीतर मौजूद कोलेस्ट्रॉल की मात्रा मापती है।",
                "mechanism_low": "कम LDL का अर्थ रक्त वाहिकाओं की दीवारों में जमा होने वाले कोलेस्ट्रॉल कणों का कम होना है।",
                "mechanism_high": "उच्च LDL समय के साथ धमनियों में वसा जमाव बढ़ा सकता है, हालांकि जोखिम उम्र, रक्तचाप व पूरे स्वास्थ्य पर निर्भर करता है।",
                "why_interval": "LDL के लिए अक्सर केवल ऊपरी सीमा दी जाती है क्योंकि कम मान जोखिम प्रबंधन के अनुकूल माना जाता है।",
            },
            "gu": {
                "eli5": "કોલેસ્ટ્રોલ પાણી જેવા લોહીમાં ઓગળતું નથી, તેથી લિવર તેને નાના કેપ્સ્યુલમાં ભરે છે. LDL એ 'ડિલિવરી વાન' છે—વધુ વાન હોય તો ધમનીઓમાં ચરબી જમા થઈ શકે.",
                "lab_measure": "લેબ લોહીમાં ખાસ LDL કણોની અંદર રહેલા કોલેસ્ટ્રોલની માત્રા માપે છે.",
                "mechanism_low": "ઓછું LDL ધમનીઓમાં કોલેસ્ટ્રોલ જમાવનું પ્રમાણ ઓછું રાખે છે.",
                "mechanism_high": "વધુ LDL લાંબા ગાળે નસોની દીવાલમાં ચરબી જમા થવાના જોખમ સાથે જોડાયેલું હોઈ શકે.",
                "why_interval": "LDL માં લક્ષ્ય મર્યાદા કરતાં ઓછું રહેવું અનુકૂળ હોવાથી એક-બાજુની ઊંચી મર્યાદા છપાય છે.",
            },
        },
    ),
    (
        re.compile(r"\bhdl\b|high[- ]?density\s+lipoprotein", re.I),
        {
            "en": {
                "eli5": "HDL spheres act like tiny cholesterol 'cleanup trucks' cruising through your bloodstream—they scoop up extra cholesterol left along vessel walls and carry it back to the liver for recycling.",
                "lab_measure": "The laboratory measures cholesterol mass carried specifically inside high-density lipoprotein (HDL) particles in serum.",
                "mechanism_low": "Lower HDL provides fewer reverse-cholesterol transport carriers to sweep surplus lipids back from tissues toward the liver.",
                "mechanism_high": "Higher HDL reflects active reverse cholesterol transport capacity associated with cardiovascular protection, though genetics and whole-panel context still apply.",
                "why_interval": "Labs print a one-sided minimum threshold for HDL because adequate cleanup carriers help balance LDL delivery particles.",
            },
            "hi": {
                "eli5": "HDL कोलेस्ट्रॉल को आपके खून के 'सफाई ट्रक' की तरह समझें—यह रक्त वाहिकाओं में बचे अतिरिक्त कोलेस्ट्रॉल को उठाकर वापस लिवर तक ले जाता है।",
                "lab_measure": "प्रयोगशाला सीरम में विशेष रूप से HDL कणों के अंदर मौजूद कोलेस्ट्रॉल मापती है।",
                "mechanism_low": "कम HDL का अर्थ अतिरिक्त कोलेस्ट्रॉल वापस लिवर तक लाने वाले सफाई कणों की कमी है।",
                "mechanism_high": "उच्च HDL अतिरिक्त वसा साफ़ करने की बेहतर क्षमता दिखाता है, हालांकि पूरा लिपिड पैनल साथ देखा जाता है।",
                "why_interval": "HDL के लिए न्यूनतम लक्ष्य सीमा दी जाती है क्योंकि पर्याप्त सफाई कण LDL संतुलन में मदद करते हैं।",
            },
            "gu": {
                "eli5": "HDL ને લોહીના 'સફાઈ ટ્રક' તરીકે સમજો—તે નસોમાં બચેલું વધારાનું કોલેસ્ટ્રોલ ઉઠાવીને લિવરમાં પાછું લાવે છે.",
                "lab_measure": "લેબ લોહીમાં HDL કણોની અંદર રહેલા કોલેસ્ટ્રોલનું પ્રમાણ માપે છે.",
                "mechanism_low": "ઓછું HDL દર્શાવે છે કે વધારાનું કોલેસ્ટ્રોલ પાછું લાવતા વાહકો ઓછા છે.",
                "mechanism_high": "ઊંચું HDL સારી સફાઈ ક્ષમતા દર્શાવે છે, છતાં સમગ્ર લિપિડ પ્રોફાઇલ સાથે જોવાય છે.",
                "why_interval": "HDL માટે લઘુત્તમ મર્યાદા આપવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:triglycerides?|tg|vldl)\b", re.I),
        {
            "en": {
                "eli5": "Whenever you eat food with extra energy—sugars, starches, or fats—your body packs spare calories into energy droplets called triglycerides (carried in VLDL particles) to store in fat cells for later.",
                "lab_measure": "The chemistry assay measures the concentration of triglyceride energy-fat molecules (or triglyceride-rich VLDL) in serum.",
                "mechanism_low": "Low triglycerides typically reflect lean energy stores, fasting, or active metabolism and are seldom a concern.",
                "mechanism_high": "Elevated triglycerides occur when circulating carbohydrate/fat energy exceeds immediate burn—rising easily after non-fasting meals, sugary foods, alcohol, insulin resistance, or thyroid slowing.",
                "why_interval": "Triglycerides jump strongly after meals, so fasting timing (typically overnight) and alcohol intake heavily influence where your reading lands.",
            },
            "hi": {
                "eli5": "भोजन से मिलने वाली अतिरिक्त ऊर्जा (मीठा, कार्बोहाइड्रेट या वसा) को शरीर ट्राइग्लिसराइड (VLDL कणों) नाम के छोटे ऊर्जा पैकेट में बदलकर बाद के उपयोग के लिए रखता है।",
                "lab_measure": "यह जाँच सीरम में ट्राइग्लिसराइड वसा अणुओं (या VLDL) की सांद्रता मापती है।",
                "mechanism_low": "कम ट्राइग्लिसराइड सामान्यतः कम संग्रहीत ऊर्जा दर्शाता है।",
                "mechanism_high": "अधिक मीठा-तला भोजन, बिना उपवास जाँच, शराब, इंसुलिन प्रतिरोध या थायरॉइड धीमा होने पर ट्राइग्लिसराइड बढ़ सकते हैं।",
                "why_interval": "भोजन के तुरंत बाद इसका स्तर बहुत बढ़ता है, इसलिए उपवास और खान-पान का समय जाँच में मुख्य भूमिका निभाता है।",
            },
            "gu": {
                "eli5": "ખોરાકમાંથી મળતી વધારાની ઊર્જાને શરીર ટ્રાઇગ્લિસરાઇડ (VLDL કણો) નામના નાના ઊર્જા પેકેટમાં ફેરવીને સંગ્રહ કરે છે.",
                "lab_measure": "લેબ લોહીમાં ટ્રાઇગ્લિસરાઇડ કે VLDL નું પ્રમાણ માપે છે.",
                "mechanism_low": "ઓછું પ્રમાણ સામાન્ય રીતે ચિંતાજનક નથી.",
                "mechanism_high": "ખાધા પછી તરત તપાસ, ગળ્યો ખોરાક, દારૂ કે ઇન્સ્યુલિન પ્રતિરોધમાં ટ્રાઇગ્લિસરાઇડ વધી શકે.",
                "why_interval": "ખોરાકની તાત્કાલિક અસર પડતી હોવાથી ઉપવાસનું મહત્વ હોય છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:total\s+cholesterol|cholesterol)\b", re.I),
        {
            "en": {
                "eli5": "Cholesterol is a waxy building material your liver makes and your body needs to build cell walls, vitamin D, and hormones. Total cholesterol adds together every cholesterol carrier floating in your blood—both LDL delivery vans and HDL cleanup trucks.",
                "lab_measure": "The assay measures the combined cholesterol carried across HDL, LDL, and VLDL lipoproteins in blood serum.",
                "mechanism_low": "Very low total cholesterol can reflect low carrier synthesis, nutrition shifts, or genetic lipoprotein traits.",
                "mechanism_high": "Higher total cholesterol happens when combined lipoprotein cholesterol rises—but because high protective HDL can also push the total up, total cholesterol can never be judged without separating HDL and LDL.",
                "why_interval": "Always pair total cholesterol with HDL, LDL, and triglycerides so protective and delivery carriers are seen separately.",
            },
            "hi": {
                "eli5": "कोलेस्ट्रॉल कोशिकाओं की दीवार, विटामिन D और हार्मोन बनाने के लिए ज़रूरी मोम जैसा तत्व है। टोटल कोलेस्ट्रॉल खून के सभी कोलेस्ट्रॉल कणों (LDL और HDL दोनों) का कुल जोड़ है।",
                "lab_measure": "लैब सीरम में HDL, LDL और VLDL सभी में मौजूद कुल कोलेस्ट्रॉल की मात्रा मापती है।",
                "mechanism_low": "बहुत कम कोलेस्ट्रॉल पोषण बदलाव या कम लिपोप्रोटीन निर्माण से हो सकता है।",
                "mechanism_high": "बढ़ा टोटल कोलेस्ट्रॉल उच्च LDL या कभी-कभी उच्च HDL के कारण भी हो सकता है—इसलिए इसे अकेले देखकर निष्कर्ष नहीं निकाला जाता।",
                "why_interval": "सही अर्थ समझने के लिए HDL, LDL और ट्राइग्लिसराइड्स को अलग-अलग देखना आवश्यक है।",
            },
            "gu": {
                "eli5": "કોલેસ્ટ્રોલ કોષોની દીવાલ અને હોર્મોન્સ બનાવવા માટે જરૂરી તત્વ છે. ટોટલ કોલેસ્ટ્રોલ લોહીમાં રહેલા બધા કોલેસ્ટ્રોલ કણો (LDL અને HDL બંને) નો કુલ સરવાળો છે.",
                "lab_measure": "લેબ લોહીમાં બધા લિપોપ્રोटीनમાં રહેલું કુલ કોલેસ્ટ્રોલ માપે છે.",
                "mechanism_low": "ખૂબ ઓછું કોલેસ્ટ્રોલ પોષણ કે વાહક કણોના ફેરફાર દર્શાવી શકે.",
                "mechanism_high": "વધુ ટોટલ કોલેસ્ટ્રોલ LDL વધવાથી કે ક્યારેક વધુ HDL ને કારણે પણ હોઈ શકે.",
                "why_interval": "તેથી HDL, LDL અને ટ્રાઇગ્લિસરાઇડ્સ અલગથી જોવું જરૂરી છે.",
            },
        },
    ),
    # --- 10. THYROID AXIS (TSH vs FREE T4/T3) ---
    (
        re.compile(r"\b(?:tsh|thyroid\s+stimulating\s+hormone|thyrotropin)\b", re.I),
        {
            "en": {
                "eli5": "Think of your thyroid gland in your neck as the body's speed engine, and TSH from the pituitary gland in your brain as the 'pedals or shout signal' telling the thyroid to speed up. If the thyroid slows down, the brain shouts louder (higher TSH); if the thyroid runs fast, the brain whispers (lower TSH).",
                "lab_measure": "The immunoassay measures the blood concentration of pituitary signaling hormone TSH (µIU/mL).",
                "mechanism_low": "Lower TSH happens when the pituitary senses abundant circulating thyroid hormones (Free T4/T3) and dials back stimulation, or less commonly when pituitary signaling itself dips.",
                "mechanism_high": "Higher TSH occurs when circulating thyroid hormone drops slightly, prompting the pituitary gland to push harder to stimulate thyroid output.",
                "why_interval": "Because TSH adjusts rapidly via negative feedback and fluctuates with time of day, illness, and medicines, TSH is paired directly with Free T4.",
            },
            "hi": {
                "eli5": "गले में स्थित थायरॉइड शरीर के इंजन की गति चलाता है, और दिमाग की पिट्यूटरी ग्रंथि से आने वाला TSH वह संदेश है जो थायरॉइड को काम करने को कहता है। थायरॉइड धीमा पड़े तो दिमाग ज़ोर से संकेत (ऊँचा TSH) भेजता है।",
                "lab_measure": "लैब खून में पिट्यूटरी संकेत हार्मोन TSH (µIU/mL) की सांद्रता मापती है।",
                "mechanism_low": "कम TSH तब होता है जब खून में थायरॉइड हार्मोन पर्याप्त/अधिक होने पर दिमाग अपना संकेत कम कर देता है।",
                "mechanism_high": "उच्च TSH का अर्थ अक्सर यह होता है कि दिमाग थायरॉइड को अधिक हार्मोन बनाने के लिए ज़्यादा संकेत भेज रहा है।",
                "why_interval": "TSH और Free T4 उल्टे संतुलन में काम करते हैं, इसलिए दोनों को हमेशा साथ पढ़ा जाता है।",
            },
            "gu": {
                "eli5": "ગળામાં આવેલી થાઇરોઇડ ગ્રંથિ શરીરના એન્જિનની ગતિ સંભાળે છે, અને મગજનો TSH એ સંદેશ છે જે થાઇરોઇડને કામ કરવા કહે છે.",
                "lab_measure": "લેબ લોહીમાં મગજના નિયંત્રણ હોર્મોન TSH (µIU/mL) ની માત્રા માપે છે.",
                "mechanism_low": "લોહીમાં થાઇરોઇડ હોર્મોન પૂરતા કે વધુ હોય ત્યારે મગજ સિગ્નલ ઘટાડતાં TSH ઓછો થાય છે.",
                "mechanism_high": "જ્યારે થાઇરોઇડ હોર્મોન ઓછા પડતા હોય ત્યારે મગજ વધુ સિગ્નલ મોકલતાં TSH વધે છે.",
                "why_interval": "TSH અને Free T4 એકસાથે જોવાથી જ સાચું ચિત્ર મળે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:free\s+t4|free\s+t3|ft4|ft3|thyroxine|triiodothyronine|\bt4\b|\bt3\b)\b", re.I),
        {
            "en": {
                "eli5": "While TSH is the brain's control message, T4 and T3 are the actual thyroid hormones released into your blood to set your body's energy pace, warmth, and heartbeat speed. 'Free' T4 or T3 measures the tiny active portion ready for cells to use right away.",
                "lab_measure": "The assay measures unbound active circulating thyroxine (Free T4 / T4) or triiodothyronine (Free T3 / T3) in blood serum.",
                "mechanism_low": "Lower circulating thyroid hormone reduces cellular metabolic rate, often accompanied by rising pituitary TSH compensation and sluggish energy.",
                "mechanism_high": "Higher circulating thyroid hormone speeds cellular energy use, heartbeat, and heat production, suppressing pituitary TSH.",
                "why_interval": "Interpreted alongside TSH, pregnancy, binding proteins, and non-thyroidal illness can affect hormone readings.",
            },
            "hi": {
                "eli5": "जहाँ TSH दिमाग का संदेश है, वहीं T4 और T3 वे वास्तविक थायरॉइड हार्मोन हैं जो खून में बहकर शरीर की ऊर्जा गति, तापमान और धड़कन नियंत्रित करते हैं। 'Free' भाग तुरंत काम आने वाला सक्रिय हिस्सा है।",
                "lab_measure": "यह जाँच सीरम में स्वतंत्र व सक्रिय थायरॉइड हार्मोन (Free T4 / T3) की सांद्रता मापती है।",
                "mechanism_low": "हार्मोन कम होने पर शरीर की ऊर्जा गति धीमी पड़ सकती है और अक्सर TSH बढ़ जाता है।",
                "mechanism_high": "हार्मोन अधिक होने पर हृदय गति व ऊर्जा खपत तेज़ हो सकती है और TSH घट जाता है।",
                "why_interval": "दवाओं, बीमारी और प्रोटीन स्तर का असर पड़ने से इसे हमेशा TSH के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "જ્યારે TSH મગજનો સંદેશ છે, ત્યારે T4 અને T3 એ ખરા થાઇરોઇડ હોર્મોન છે જે શરીરની ઊર્જા ગતિ, ગરમી અને હૃદયના ધબકારા સંભાળે છે.",
                "lab_measure": "લેબ લોહીમાં મુક્ત સક્રિય થાઇરોઇડ હોર્મોન (Free T4 / T3) નું પ્રમાણ માપે છે.",
                "mechanism_low": "હોર્મોન ઓછા થવાથી ચયાપચય ધીમું પડે છે અને TSH વધી શકે.",
                "mechanism_high": "હોર્મોન વધવાથી શરીરની ગતિ અને ધબકારા વધી શકે અને TSH ઘટે છે.",
                "why_interval": "દવાઓ અને પ્રોટીન સ્તર અસર કરતા હોવાથી TSH સાથે જોવાય છે.",
            },
        },
    ),
    # --- 11. ELECTROLYTES & MINERALS ---
    (
        re.compile(r"\bsodium\b|\bserum\s+na\b", re.I),
        {
            "en": {
                "eli5": "Sodium is the main mineral salt dissolved in the watery fluid outside your cells. Like a thermostat for water, sodium balances how much water stays inside or outside blood vessels and helps nerves fire electrical signals.",
                "lab_measure": "The electrolyte analyzer measures dissolved sodium ion concentration in blood serum or plasma (mmol/L or mEq/L).",
                "mechanism_low": "Lower sodium (hyponatremia) usually means excess body water dilutes blood sodium—often affected by excess antidiuretic hormone, medicines, fluid losses replaced only with plain water, or heart/kidney fluid retention.",
                "mechanism_high": "Higher sodium (hypernatremia) reflects a water shortfall relative to salt—most commonly from inadequate fluid intake, fever/sweating water loss, or dehydration.",
                "why_interval": "Blood sodium mostly tracks body water balance rather than just salt eaten at meals; clinicians assess hydration, medications, and other electrolytes together.",
            },
            "hi": {
                "eli5": "सोडियम आपके खून के तरल भाग में घुला मुख्य खनिज लवण है। यह शरीर में पानी का संतुलन बनाए रखता है और नसों व मांसपेशियों को विद्युत संकेत भेजने में मदद करता है।",
                "lab_measure": "लैब सीरम या प्लाज़्मा में घुले सोडियम आयनों की सांद्रता (mmol/L या mEq/L) मापती है।",
                "mechanism_low": "कम सोडियम अक्सर शरीर में अतिरिक्त पानी से खून के पतला होने, कुछ दवाओं या तरल संतुलन बदलाव से होता है।",
                "mechanism_high": "ऊँचा सोडियम नमक के मुकाबले पानी की कमी (डिहाइड्रेशन) को दर्शाता है।",
                "why_interval": "सोडियम खाने के नमक से ज़्यादा शरीर के पानी के संतुलन को दर्शाता है, इसलिए इसे अन्य इलेक्ट्रोलाइट्स व पानी की स्थिति के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "સોડિયમ લોહીના પ્રવાહીમાં ઓગળેલો મુખ્ય ક્ષાર છે. તે શરીરમાં પાણીનું સંતુલન જાળવે છે અને ચેતાતંતુઓના સંદેશા મોકલવામાં મદદ કરે છે.",
                "lab_measure": "લેબ લોહીમાં ઓગળેલા સોડિયમ આયનની સાંદ્રતા (mmol/L કે mEq/L) માપે છે.",
                "mechanism_low": "ઓછું સોડિયમ ઘણીવાર શરીરમાં વધુ પાણી કે દવાઓથી લોહી પાતળું થવા સાથે જોડાયેલું હોય છે.",
                "mechanism_high": "વધુ સોડિયમ મીઠાની સરખામણીમાં પાણીની ઓછપ (ડિહાઇડ્રેશન) દર્શાવે છે.",
                "why_interval": "સોડિયમ પાણીના સંતુલનનું માપ છે અને અન્ય ઇલેક્ટ્રોલાઇટ્સ સાથે જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\bpotassium\b|\bserum\s+k\b", re.I),
        {
            "en": {
                "eli5": "Potassium works like a tiny electrical battery inside every heart and muscle cell, helping your heart beat smoothly and your muscles tighten and relax properly.",
                "lab_measure": "The laboratory measures the tightly regulated concentration of dissolved potassium ions circulating outside cells in serum or plasma.",
                "mechanism_low": "Lower potassium occurs with gastrointestinal losses (vomiting or diarrhea), diuretic medicines, or shifts moving potassium into cells, which can affect muscle strength or heart rhythm.",
                "mechanism_high": "Higher potassium occurs with reduced kidney excretion, certain medicines, or tissue breakdown—and very commonly from red cells breaking inside the sample tube (hemolysis) during difficult blood draws.",
                "why_interval": "Because even mild tube hemolysis or squeezing a fist during blood draw releases intracellular potassium falsely, abnormal readings are frequently confirmed before clinical action.",
            },
            "hi": {
                "eli5": "पोटैशियम आपके दिल और मांसपेशियों की कोशिकाओं में छोटी बैटरी जैसा काम करता है, जिससे दिल की धड़कन नियमित रहती है और मांसपेशियाँ सही काम करती हैं।",
                "lab_measure": "लैब कोशिकाओं के बाहर रक्त तरल में घुले पोटैशियम आयन की सटीक मात्रा मापती है।",
                "mechanism_low": "उल्टी, दस्त या कुछ दवाओं से पोटैशियम कम हो सकता है, जिससे कमज़ोरी या धड़कन पर असर पड़ सकता है।",
                "mechanism_high": "गुर्दे की धीमी निकासी, दवाओं या जाँच नली में लाल कोशिकाओं के टूटने (हीमोलिसिस) से पोटैशियम बढ़ा हुआ आ सकता है।",
                "why_interval": "रक्त संग्रह में हल्के हीमोलिसिस से भी पोटैशियम बढ़ा दिख सकता है, इसलिए असामान्य मान की पुष्टि अक्सर ज़रूरी होती है।",
            },
            "gu": {
                "eli5": "પોટેશિયમ હૃદય અને સ્નાયુઓના કોષોમાં નાની બેટરી જેવું કામ કરે છે, જે હૃદયના ધબકારા અને સ્નાયુઓનું સંચાલન જાળવે છે.",
                "lab_measure": "લેબ લોહીના પ્રવાહીમાં ઓગળેલા પોટેશિયમની ચોક્કસ માત્રા માપે છે.",
                "mechanism_low": "ઉલટી, ઝાડા કે અમુક દવાઓથી પોટેશિયમ ઘટી શકે.",
                "mechanism_high": "કિડનીથી ઓછો નિકાલ, દવાઓ કે લોહીની ટ્યુબમાં રક્તકણ તૂટવાથી (હીમોલિસિસ) પોટેશિયમ ઊંચો આવી શકે.",
                "why_interval": "નમૂનો લેતી વખતે કોષ તૂટવાથી પણ ખોટો વધારો આવી શકે છે, તેથી ફરી ચકાસણી કરાય છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:chloride|bicarbonate|hco3|\bco2\b|electrolytes?)\b", re.I),
        {
            "en": {
                "eli5": "Chloride and bicarbonate act like chemical shock absorbers in blood—together with sodium and potassium, they balance fluid charges and keep blood from turning too acidic or too alkaline.",
                "lab_measure": "The electrolyte panel measures serum chloride or bicarbonate ion concentrations (mmol/L or mEq/L).",
                "mechanism_low": "Lower values can accompany stomach fluid losses, diuretic medicines, metabolic acid buildup (using up bicarbonate), or fluid dilution.",
                "mechanism_high": "Higher values can follow dehydration, kidney acid-base compensation, or breathing/metabolic buffering adjustments.",
                "why_interval": "Acid-base electrolytes are always evaluated as a set (sodium, potassium, chloride, bicarbonate) alongside kidney function and breathing context.",
            },
            "hi": {
                "eli5": "क्लोराइड और बाइकार्बोनेट खून के रासायनिक शॉक-एब्ज़ॉर्बर हैं—सोडियम व पोटैशियम के साथ मिलकर ये शरीर का तरल व अम्ल-क्षार संतुलन बनाए रखते हैं।",
                "lab_measure": "यह जाँच सीरम में क्लोराइड या बाइकार्बोनेट आयनों की सांद्रता मापती है।",
                "mechanism_low": "उल्टी, दवाओं या शरीर में अम्ल बढ़ने पर बाइकार्बोनेट कम हो सकता है।",
                "mechanism_high": "डिहाइड्रेशन या गुर्दे व फेफड़ों के अम्ल-क्षार समायोजन में मान बढ़ सकते हैं।",
                "why_interval": "इन्हें हमेशा चारों इलेक्ट्रोलाइट्स व गुर्दे के परिणामों के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "ક્લોરાઇડ અને બાયકાર્બોનેટ લોહીનું એસિડ-બેઝ અને પ્રવાહી સંતુલન જાળવતા રાસાયણિક રક્ષકો છે.",
                "lab_measure": "લેબ લોહીમાં ક્લોરાઇડ કે બાયકાર્બોનેટનું પ્રમાણ માપે છે.",
                "mechanism_low": "ઉલટી કે શરીરમાં એસિડ વધવાથી બાયકાર્બોનેટ ઘટી શકે.",
                "mechanism_high": "ડિહાઇડ્રેશન કે શ્વસન-કિડની સંતુલન ફેરફારમાં આંકડા વધી શકે.",
                "why_interval": "તેમને હંમેશા બધા ઇલેક્ટ્રોલાઇટ્સ સાથે જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\bcalcium\b", re.I),
        {
            "en": {
                "eli5": "Most of your calcium builds strong bones and teeth, while a small active fraction floats in your blood to help nerves send signals, muscles contract, and blood clot properly.",
                "lab_measure": "The assay measures total calcium (bound to albumin protein plus free active calcium) or ionized calcium in blood serum.",
                "mechanism_low": "Lower total calcium can happen when Vitamin D or parathyroid hormone is low, or simply because low blood albumin lowers the protein-carried fraction without dropping active free calcium.",
                "mechanism_high": "Higher calcium can occur with overactive parathyroid glands, excess Vitamin D, dehydration, or other bone/metabolic shifts.",
                "why_interval": "Because roughly half of blood total calcium travels attached to albumin protein, doctors interpret calcium directly alongside albumin and Vitamin D.",
            },
            "hi": {
                "eli5": "शरीर का अधिकांश कैल्शियम हड्डियों व दाँतों को मजबूत बनाता है, जबकि खून में बहने वाला थोड़ा कैल्शियम नसों, मांसपेशियों और खून का थक्का जमने में मदद करता है।",
                "lab_measure": "प्रयोगशाला सीरम में कुल कैल्शियम (प्रोटीन से जुड़ा व मुक्त) या आयनाइज़्ड कैल्शियम मापती है।",
                "mechanism_low": "कम विटामिन D, पैराथायरॉइड बदलाव या कम एल्ब्यूमिन प्रोटीन होने पर कुल कैल्शियम कम दिख सकता है।",
                "mechanism_high": "अधिक पैराथायरॉइड हार्मोन, अधिक विटामिन D या डिहाइड्रेशन में कैल्शियम बढ़ सकता है।",
                "why_interval": "खून का आधा कैल्शियम एल्ब्यूमिन प्रोटीन से जुड़ा होता है, इसलिए इसे एल्ब्यूमिन व विटामिन D के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "મોટાભાગનું કેલ્શિયમ હાડકાં અને દાંતને મજબૂત બનાવે છે, જ્યારે લોહીમાં રહેલું કેલ્શિયમ ચેતાઓ, સ્નાયુઓ અને લોહી ગંઠાવામાં મદદ કરે છે.",
                "lab_measure": "લેબ લોહીમાં કુલ કેલ્શિયમ કે મુક્ત આયનાઇઝ્ડ કેલ્શિયમ માપે છે.",
                "mechanism_low": "વિટામિન D ની ઊણપ કે ઓછા આલ્બ્યુમિન પ્રોટીનથી કુલ કેલ્શિયમ ઓછું દેખાઈ શકે.",
                "mechanism_high": "વધુ પેરાથાઇરોઇડ હોર્મોન, વધુ વિટામિન D કે ડિહાઇડ્રેશનમાં કેલ્શિયમ વધી શકે.",
                "why_interval": "કુલ કેલ્શિયમને આલ્બ્યુમિન અને વિટામિન D સાથે જોવામાં આવે છે.",
            },
        },
    ),
    # --- 12. IRON STUDIES ---
    (
        re.compile(r"\bferritin\b", re.I),
        {
            "en": {
                "eli5": "If hemoglobin is the iron-powered delivery fleet currently out on the road, ferritin is the 'iron warehouse' storing spare iron safely inside your liver, spleen, and bone marrow for future red blood cells.",
                "lab_measure": "The immunoassay measures trace circulating ferritin protein reflecting intracellular iron storage levels (ng/mL).",
                "mechanism_low": "Lower ferritin reflects depleted iron storage reserves—often showing up before blood hemoglobin drops.",
                "mechanism_high": "Higher ferritin occurs either from excess iron accumulation or very frequently as an acute-phase protein rising during inflammation, infection, liver irritation, or surgery even without true iron overload.",
                "why_interval": "Because inflammation elevates ferritin temporarily, doctors interpret ferritin alongside CRP, serum iron, TIBC, and hemoglobin.",
            },
            "hi": {
                "eli5": "जहाँ हीमोग्लोबिन सड़क पर चलती गाड़ियाँ हैं, वहीं फेरिटिन शरीर के भीतर (लिवर और अस्थि मज्जा में) अतिरिक्त आयरन सुरक्षित रखने वाला 'आयरन गोदाम' है।",
                "lab_measure": "लैब रक्त में फेरिटिन प्रोटीन की मात्रा (ng/mL) मापती है जो शरीर के आयरन भंडार का अनुमान देती है।",
                "mechanism_low": "कम फेरिटिन शरीर में आयरन भंडार घटने का शुरुआती संकेत हो सकता है।",
                "mechanism_high": "ऊँचा फेरिटिन अधिक आयरन या अक्सर शरीर में सूजन, संक्रमण या लिवर दबाव (एक्यूट-फेज़ प्रतिक्रिया) के कारण बढ़ सकता है।",
                "why_interval": "सूजन के कारण फेरिटिन अस्थायी रूप से बढ़ जाता है, इसलिए इसे CRP, आयरन और हीमोग्लोबिन के साथ समझा जाता है।",
            },
            "gu": {
                "eli5": "જ્યારે હિમોગ્લોબિન રસ્તા પરની ટ્રકો છે, ત્યારે ફેરિટિન લિવર અને અસ્થિ મજ્જામાં આયર્ન સાચવતું 'આયર્નનું ગોદામ' છે.",
                "lab_measure": "લેબ લોહીમાં ફેરિટિન પ્રોટીનની માત્રા (ng/mL) માપે છે જે સંગ્રહિત આયર્ન બતાવે છે.",
                "mechanism_low": "ઓછું ફેરિટિન શરીરના આયર્ન સંગ્રહમાં ઘટાડો સૂચવે છે.",
                "mechanism_high": "વધુ ફેરિટિન આયર્ન વધવાથી અથવા ઘણીવાર સોજા, ચેપ કે લિવરના દબાણમાં પણ વધી શકે.",
                "why_interval": "સોજાથી ફેરિટિન વધતું હોવાથી CRP અને અન્ય આયર્ન તપાસ સાથે જોવામાં આવે છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:tibc|uibc|total\s+iron[- ]?binding|transferrin|serum\s+iron|serum\s+fe|\biron\b)\b", re.I),
        {
            "en": {
                "eli5": "Iron travels through blood aboard special cargo proteins called transferrin. Serum iron measures how much iron is currently riding in blood, while TIBC/transferrin shows how many empty seats remain available on those iron-carrying trucks.",
                "lab_measure": "The chemistry panel measures circulating transferrin-bound iron or total iron-binding protein capacity in blood serum.",
                "mechanism_low": "Lower circulating serum iron can accompany low body iron stores, chronic inflammation locking iron in storage, or circadian afternoon dips; transferrin/TIBC falls during inflammation or protein loss.",
                "mechanism_high": "Higher TIBC/transferrin reflects more empty binding seats produced when iron reserves run short, whereas higher serum iron occurs after iron supplements, morning peaks, or excess iron states.",
                "why_interval": "Serum iron swings sharply with time of day and recent meals or supplements, so it is always read alongside ferritin and CBC red-cell indices.",
            },
            "hi": {
                "eli5": "खून में आयरन ट्रांसफेरिन नामक वाहक प्रोटीन पर सवार होकर चलता है। सीरम आयरन बताता है कि अभी कितना आयरन बह रहा है, और TIBC बताता है कि उन वाहकों पर कितनी खाली जगह उपलब्ध है।",
                "lab_measure": "प्रयोगशाला सीरम में परिसंचारी आयरन या ट्रांसफेरिन प्रोटीन की आयरन-बांधने की क्षमता मापती है।",
                "mechanism_low": "कम आयरन या कम ट्रांसफेरिन कम आयरन भंडार, सूजन या दिन के समय के उतार-चढ़ाव से प्रभावित हो सकते हैं।",
                "mechanism_high": "कम आयरन भंडार में TIBC बढ़ सकता है, जबकि भोजन, सुबह का समय या सप्लीमेंट सीरम आयरन बढ़ा सकते हैं।",
                "why_interval": "दिन के समय और आहार से सीरम आयरन तेजी से बदलता है, इसलिए इसे हमेशा फेरिटिन व CBC के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "લોહીમાં આયર્ન ટ્રાન્સફેરિન નામના વાહક પ્રોટીન પર મુસાફરી કરે છે. સીરમ આયર્ન અત્યારે વહેતું આયર્ન બતાવે છે અને TIBC ખાલી બેઠકોની ક્ષમતા બતાવે છે.",
                "lab_measure": "લેબ લોહીમાં ફરતું આયર્ન અથવા પ્રોટીનની આયર્ન બાંધવાની ક્ષમતા માપે છે.",
                "mechanism_low": "આયર્નની ઊણપ કે સોજામાં સીરમ આયર્ન ઓછું થઈ શકે.",
                "mechanism_high": "આયર્ન સંગ્રહ ઓછો હોય ત્યારે TIBC વધી શકે, અને સવારના સમયે કે ગોળીઓથી સીરમ આયર્ન વધી શકે.",
                "why_interval": "ભોજન અને સમય મુજબ આંકડા બદલાતા હોવાથી ફેરિટિન અને CBC સાથે જોવાય છે.",
            },
        },
    ),
    # --- 13. INFLAMMATION, VITAMINS, COAGULATION ---
    (
        re.compile(r"\b(?:crp|c[- ]?reactive\s+protein|hs[- ]?crp)\b", re.I),
        {
            "en": {
                "eli5": "C-reactive protein (CRP) is an early-warning protein made quickly by your liver whenever immune cells send out an inflammation signal anywhere in the body—like a smoke alarm rather than a map telling which room has heat.",
                "lab_measure": "The immunoassay measures C-reactive protein concentration circulating in serum (mg/L or mg/dL).",
                "mechanism_low": "Low or baseline CRP reflects quiet systemic acute-phase inflammatory signaling at the time of testing.",
                "mechanism_high": "Higher CRP rises rapidly within hours to days when immune cytokines stimulate liver synthesis during infection, tissue injury, autoimmune flares, or chronic low-grade vascular/metabolic inflammation.",
                "why_interval": "CRP is sensitive but non-specific: it tracks inflammatory intensity without identifying whether the cause is infectious, mechanical, or inflammatory.",
            },
            "hi": {
                "eli5": "C-रिएक्टिव प्रोटीन (CRP) लिवर द्वारा तेजी से बनाया जाने वाला शुरुआती चेतावनी प्रोटीन है जो शरीर में कहीं भी सूजन या संक्रमण होने पर बढ़ता है—यह स्मोक अलार्म की तरह काम करता है।",
                "lab_measure": "लैब रक्त सीरम में CRP प्रोटीन की सांद्रता (mg/L या mg/dL) मापती है।",
                "mechanism_low": "कम या आधार स्तर जाँच के समय तीव्र सूजन संकेत न होने को दर्शाता है।",
                "mechanism_high": "संक्रमण, चोट, सूजन संबंधी स्थिति या ऊतक तनाव में लिवर द्वारा CRP का उत्पादन तेजी से बढ़ सकता है।",
                "why_interval": "CRP सूजन की उपस्थिति बताता है, लेकिन अकेले उसके स्थान या सटीक कारण का निदान नहीं करता।",
            },
            "gu": {
                "eli5": "CRP એ લિવર દ્વારા ઝડપથી બનતું ચેતવણી પ્રોટીન છે જે શરીરમાં ક્યાંય પણ સોજો કે ચેપ હોય ત્યારે સ્મોક એલાર્મની જેમ વધે છે.",
                "lab_measure": "લેબ લોહીના સીરમમાં CRP પ્રોટીનનું પ્રમાણ માપે છે.",
                "mechanism_low": "ઓછું CRP તે સમયે શરીરમાં તીવ્ર સોજો ન હોવાનું દર્શાવે છે.",
                "mechanism_high": "ચેપ, ઈજા કે સોજાના સંકેતમાં લિવર ઝડપથી CRP વધારી દે છે.",
                "why_interval": "CRP સોજાનો સંકેત આપે છે, પરંતુ એકલું તેનું સ્થાન કે કારણ નક્કી કરતું નથી.",
            },
        },
    ),
    (
        re.compile(r"\b(?:vitamin\s*d|vit\.?\s*d|25[- ]?oh|cholecalciferol|calcidiol)\b", re.I),
        {
            "en": {
                "eli5": "Made in your skin with sunlight and absorbed from certain foods, Vitamin D works like the key that unlocks your gut so your body can absorb calcium and build strong bones and muscles.",
                "lab_measure": "The laboratory measures circulating storage Vitamin D (25-hydroxyvitamin D) concentration in blood serum.",
                "mechanism_low": "Lower Vitamin D reduces intestinal calcium absorption efficiency, prompting parathyroid compensation to maintain blood calcium—over time affecting bone mineralization and muscle comfort.",
                "mechanism_high": "Higher Vitamin D typically occurs from high-dose supplementation; excessive levels can elevate blood calcium.",
                "why_interval": "Sunlight exposure, season, skin coverage, supplement use, and laboratory assay cutoffs all affect Vitamin D interpretation.",
            },
            "hi": {
                "eli5": "सूरज की रोशनी से त्वचा में बनने वाला विटामिन D उस चाबी जैसा है जो आंतों से कैल्शियम सोखने में मदद करता है ताकि हड्डियाँ और मांसपेशियाँ मजबूत रहें।",
                "lab_measure": "लैब रक्त सीरम में संग्रहीत विटामिन D के स्तर की जाँच करती है।",
                "mechanism_low": "कम विटामिन D से आंतों द्वारा कैल्शियम अवशोषण कम हो सकता है, जिससे हड्डियों की मजबूती प्रभावित हो सकती है।",
                "mechanism_high": "अधिक स्तर अक्सर ज़्यादा सप्लीमेंट लेने से होता है और कैल्शियम बढ़ा सकता है।",
                "why_interval": "धूप, मौसम और सप्लीमेंट इस स्तर को प्रभावित करते हैं, इसलिए इसे कैल्शियम के साथ देखा जाता है।",
            },
            "gu": {
                "eli5": "સૂર્યપ્રકાશથી ચામડીમાં બનતું વિટામિન D એવી ચાવી છે જે આંતરડામાંથી કેલ્શિયમ શોષીને હાડકાં અને સ્નાયુઓને મજબૂત રાખે છે.",
                "lab_measure": "લેબ લોહીમાં સંગ્રહિત વિટામિન D નું પ્રમાણ માપે છે.",
                "mechanism_low": "ઓછા વિટામિન D થી કેલ્શિયમનું શોષણ ઘટી શકે છે, જે હાડકાંની મજબૂતી પર અસર કરે.",
                "mechanism_high": "ઊંચું સ્તર સામાન્ય રીતે વધુ સપ્લિમેન્ટ્સ લેવાથી થાય છે.",
                "why_interval": "તડકો, ઋતુ અને સપ્લિમેન્ટ્સની અસર પડતી હોવાથી તેને કેલ્શિયમ સાથે જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:vitamin\s*b[- ]?12|\bb[- ]?12\b|cobalamin|folate|folic\s+acid)\b", re.I),
        {
            "en": {
                "eli5": "Vitamin B12 and folate act like essential factory blueprints needed to copy DNA when bone marrow makes new blood cells—and Vitamin B12 also builds the protective insulation around your nerves.",
                "lab_measure": "The immunoassay measures circulating cobalamin or folate vitamin concentration in blood serum.",
                "mechanism_low": "Lower levels slow down red-cell DNA division in bone marrow (often producing larger red blood cells with higher MCV) and, for Vitamin B12 shortfalls, can impair nerve myelin maintenance.",
                "mechanism_high": "Higher levels commonly reflect recent oral or injected vitamin supplements and less commonly liver or marrow changes.",
                "why_interval": "Recent supplementation and red-cell indices (MCV, hemoglobin) help distinguish true tissue deficiency from transient intake.",
            },
            "hi": {
                "eli5": "विटामिन B12 और फोलेट नए रक्त कण बनाते समय DNA कॉपी करने वाले ज़रूरी तत्व हैं—और विटामिन B12 आपकी नसों के सुरक्षा कवच को भी स्वस्थ रखता है।",
                "lab_measure": "प्रयोगशाला सीरम में विटामिन B12 या फोलेट की सांद्रता मापती है।",
                "mechanism_low": "इनके कम होने पर अस्थि मज्जा में लाल कोशिकाओं का विभाजन धीमा पड़कर उनका आकार (MCV) बड़ा हो सकता है, और नसों में झुनझुनी या कमज़ोरी दिख सकती है।",
                "mechanism_high": "ऊँचा मान अक्सर हाल में लिए गए विटामिन सप्लीमेंट्स को दर्शाता है।",
                "why_interval": "इसे MCV, हीमोग्लोबिन और हाल के सप्लीमेंट सेवन के साथ मिलाकर समझा जाता है।",
            },
            "gu": {
                "eli5": "વિટામિન B12 અને ફોલેટ નવા રક્તકણો બનાવતી વખતે DNA તૈયાર કરવા માટે જરૂરી છે, અને વિટામિન B12 ચેતાઓના રક્ષણાત્મક આવરણને પણ સાચવે છે.",
                "lab_measure": "લેબ લોહીમાં વિટામિન B12 કે ફોલેટનું પ્રમાણ માપે છે.",
                "mechanism_low": "તેની ઊણપથી રક્તકણો મોટા (વધુ MCV) બની શકે અને ચેતાઓમાં અસર થઈ શકે.",
                "mechanism_high": "વધુ સ્તર મોટે ભાગે તાજેતરમાં લીધેલા વિટામિન સપ્લિમેન્ટ્સને કારણે હોય છે.",
                "why_interval": "તેને MCV, હિમોગ્લોબિન અને ખોરાક/દવાની માહિતી સાથે જોવાય છે.",
            },
        },
    ),
    (
        re.compile(r"\b(?:prothrombin|\bpt\b|\binr\b|aptt|ptt|d[- ]?dimer|fibrinogen)\b", re.I),
        {
            "en": {
                "eli5": "Blood clotting works like a chain of dominoes falling in order to seal an injury. Tests like PT, INR, and aPTT time how many seconds that domino chain takes, fibrinogen measures the building threads, and D-dimer spots tiny leftover pieces after a clot dissolves.",
                "lab_measure": "Coagulation assays time fibrin clot formation in plasma (seconds or standardized INR ratio) or measure clotting/breakdown proteins.",
                "mechanism_low": "Shorter clotting times or lower D-dimer generally reflect intact baseline clotting or low active clot breakdown; low fibrinogen reflects reduced clotting protein availability.",
                "mechanism_high": "Prolonged clotting time (higher PT/INR/aPTT) occurs with anticoagulant medicines, Vitamin K gaps, liver protein changes, or clotting factor shortfalls; elevated D-dimer can appear with clot turnover, inflammation, surgery, or pregnancy.",
                "why_interval": "Coagulation timing depends heavily on blood-thinning medications, sample tube fill ratios, and liver synthesis—never establishing a clotting disorder from one reading alone.",
            },
            "hi": {
                "eli5": "खून का थक्का जमना एक के बाद एक गिरते डोमिनोज़ की श्रृंखला जैसा है। PT, INR और aPTT यह मापते हैं कि थक्का बनने में कितने सेकंड लगते हैं, फ़िब्रिनोजन धागे बनाने वाला प्रोटीन है, और D-dimer थक्का घुलने के बचे कण देखता है।",
                "lab_measure": "लैब प्लाज़्मा में थक्का जमने का समय (सेकंड या मानकीकृत INR अनुपात) या थक्का प्रोटीन स्तर मापती है।",
                "mechanism_low": "कम मान सामान्यतः थक्के के कम टूटने या सामान्य आधार समय दर्शाते हैं।",
                "mechanism_high": "बढ़ा हुआ PT/INR/aPTT खून पतला करने की दवाओं, विटामिन K की कमी या लिवर प्रोटीन बदलाव से हो सकता है; बढ़ा D-dimer सूजन, सर्जरी या थक्का घुलने में दिख सकता है।",
                "why_interval": "खून पतला करने की दवाओं व सही नमूने के बिना अकेला समय किसी बीमारी की पुष्टि नहीं करता।",
            },
            "gu": {
                "eli5": "લોહી ગંઠાવું એ ક્રમબદ્ધ પડતા ડોમિનોઝ જેવું છે. PT, INR અને aPTT થક્કો જામવાનો સમય માપે છે, ફાઇબ્રિનોજન તાંતણા બનાવતું પ્રોટીન છે, અને D-dimer ઓગળેલા થક્કાના અવશેષ બતાવે છે.",
                "lab_measure": "લેબ પ્લાઝ્મામાં થક્કો જામવાનો સમય (સેકન્ડ કે INR ગુણોત્તર) અથવા ગંઠાવ પ્રોટીન માપે છે.",
                "mechanism_low": "ઓછા મૂલ્યો સામાન્ય રીતે થક્કાનું ઓછું વિઘટન દર્શાવે છે.",
                "mechanism_high": "વધેલો PT/INR/aPTT લોહી પાતળું કરવાની દવાઓ કે લિવરના ફેરફાર સાથે જોડાઈ શકે; વધુ D-dimer સોજો, સર્જરી કે થક્કાની પ્રક્રિયામાં દેખાઈ શકે.",
                "why_interval": "દવાઓ અને નમૂનાની ચોકસાઈ વગર એકલું પરિણામ નિદાન કરતું નથી.",
            },
        },
    ),
]
