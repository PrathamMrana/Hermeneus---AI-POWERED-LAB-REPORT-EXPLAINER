"""Progressive 3-level educational engine: zero-knowledge explanations, unit decoders, exact report math, physiology, and same-report panel synthesis."""

from __future__ import annotations

from decimal import Decimal
import re

from app.schemas.explanation import (
    DeterministicParameterXAI,
    ParameterMedicalEducation,
)
from app.schemas.report import ParameterRecord
from app.services.explanation_profiles import (
    BIOLOGY_PROFILES as _BIOLOGY_PROFILES,
    PANEL_RELATIONSHIP_NOTES as _PANEL_RELATIONSHIP_NOTES,
    UNIT_EXPLANATIONS as _UNIT_EXPLANATIONS,
)
from app.services.xai_engine import (
    _fmt_num,
    _to_decimal,
    evaluate_parameter_xai,
    parse_reference_interval,
)

def explain_unit(unit: str | None, language: str = "en") -> str:
    """Explain the exact laboratory measurement unit in everyday, accessible terms."""
    clean = " ".join(str(unit or "").strip().split())
    if not clean or clean in {"—", "-"}:
        return {
            "en": "No separate measurement unit was printed beside this item; it is reported either as a ratio, pH scale value, or qualitative finding.",
            "hi": "रिपोर्ट में इसके साथ कोई अलग माप इकाई छपी नहीं है; यह अनुपात, pH पैमाना या गुणात्मक निष्कर्ष हो सकता है।",
            "gu": "અહેવાલમાં આની બાજુમાં કોઈ અલગ માપન એકમ છપાયેલ નથી; તે ગુણોત્તર, pH માપ અથવા ગુણાત્મક પરિણામ હોઈ શકે છે.",
        }.get(language, "")
    for pat, localized in _UNIT_EXPLANATIONS:
        if pat.match(clean):
            return localized.get(language, localized["en"])
    return {
        "en": f"Printed unit '{clean}': specifies the laboratory scale used to quantify this sample measurement.",
        "hi": f"रिपोर्ट की इकाई '{clean}': यह प्रयोगशाला द्वारा इस जाँच को मापने का पैमाना दर्शाती है।",
        "gu": f"અહેવાલનો એકમ '{clean}': આ પ્રયોગશાળા દ્વારા આ પરીક્ષણ માપવાનું પ્રમાણ દર્શાવે છે.",
    }.get(language, f"Printed unit '{clean}'.")


def _match_biology_profile(
    parameter: str, specimen_context: str
) -> dict[str, dict[str, str]] | None:
    name = parameter.casefold()
    # Respect WBC/leukocyte compartment rules strictly
    if re.search(r"\b(?:wbc|white\s+blood\s+cell|leukocyte|tlc|pus\s+cells?)\b", name):
        if specimen_context == "unknown":
            return None
        if specimen_context == "urine":
            return {
                "en": {
                    "eli5": "In a urine sample, white blood cells (sometimes called pus cells) are your body's cleanup and defense guards arriving in urine when the urinary tract notices irritation or germs.",
                    "lab_measure": "Under a microscope or dipstick screen, the lab checks how many white blood cells are present per zoomed urine view.",
                    "mechanism_low": "Seeing very few or none in urine usually indicates quiet urinary mucosa without concentrated immune cell recruitment.",
                    "mechanism_high": "Higher white cells in urine happen when immune cells migrate into urinary linings due to infection, irritation, stones, or sample contamination.",
                    "why_interval": "Because clean-catch collection and culture results strongly affect urine microscopy, an elevated count alone cannot confirm infection.",
                },
                "hi": {
                    "eli5": "मूत्र के नमूने में श्वेत रक्त कोशिकाएँ (जिन्हें पस सेल भी कहते हैं) शरीर के रक्षक सिपाही हैं जो मूत्र मार्ग में जलन या रोगाणु होने पर वहाँ पहुँचती हैं।",
                    "lab_measure": "लैब माइक्रोस्कोप से देखती है कि मूत्र के हर दृश्य क्षेत्र में कितनी कोशिकाएँ हैं।",
                    "mechanism_low": "मूत्र में इनका बहुत कम होना सामान्यतः शांत स्थिति दर्शाता है।",
                    "mechanism_high": "अधिक संख्या संक्रमण, पथरी, जलन या नमूना संग्रह की अशुद्धि से हो सकती है; केवल संख्या संक्रमण साबित नहीं करती।",
                    "why_interval": "कल्चर जाँच और लक्षणों के बिना केवल कोशिकाओं की संख्या से निदान तय नहीं होता।",
                },
                "gu": {
                    "eli5": "મૂત્રના નમૂનામાં શ્વેત રક્તકણો (પસ સેલ) એ શરીરના રક્ષક કોષો છે જે મૂત્રમાર્ગમાં બળતરા કે જંતુ જણાય ત્યારે ત્યાં આવે છે.",
                    "lab_measure": "માઇક્રોસ્કોપ હેઠળ મૂત્રના એક દૃશ્યમાં આ કોષોની સંખ્યા ગણવામાં આવે છે.",
                    "mechanism_low": "મૂત્રમાં બહુ ઓછા કોષો હોવા સામાન્ય શાંત સ્થિતિ સૂચવે છે.",
                    "mechanism_high": "વધુ સંખ્યા ચેપ, પથરી, બળતરા અથવા નમૂનાના સંગ્રહને કારણે હોઈ શકે; એકલી સંખ્યા ચેપ સાબિત કરતી નથી.",
                    "why_interval": "મૂત્ર કલ્ચર અને લક્ષણો સાથે જ સાચો અર્થ નીકળે છે.",
                },
            }
        return {
            "en": {
                "eli5": "White blood cells are your immune system's security guards patrolling through your bloodstream. They spot invading germs, clear away debris, and coordinate your body's defense.",
                "lab_measure": "The blood analyzer counts total circulating white blood cells (combining neutrophils, lymphocytes, monocytes, eosinophils, and basophils) per microliter of blood.",
                "mechanism_low": "Lower counts can arise when bone-marrow production slows down, during certain viral recoveries, autoimmune shifts, or specific medications.",
                "mechanism_high": "Higher counts happen when immune signaling activates marrow mobilization—often during infections, physical stress, inflammation, allergic reactions, or smoking.",
                "why_interval": "Because temporary physical stress or minor illness shifts total WBC quickly, counts are always interpreted alongside white-cell differential percentages and symptoms.",
            },
            "hi": {
                "eli5": "श्वेत रक्त कोशिकाएँ (WBC) खून में गश्त लगाने वाले आपके शरीर के सुरक्षा गार्ड हैं। ये कीटाणुओं को पहचानकर शरीर की रक्षा करती हैं।",
                "lab_measure": "लैब प्रति माइक्रोलीटर खून में सभी प्रकार की श्वेत कोशिकाओं की कुल संख्या गिनती है।",
                "mechanism_low": "कम संख्या तब आ सकती है जब अस्थि मज्जा में निर्माण कम हो, कुछ दवाओं का असर हो या प्रतिरक्षा बदलाव हो।",
                "mechanism_high": "संक्रमण, सूजन, शारीरिक तनाव या एलर्जी के समय प्रतिरक्षा प्रणाली अधिक कोशिकाएँ खून में भेजती है।",
                "why_interval": "तनाव या हल्के संक्रमण से भी यह संख्या तेजी से बदलती है, इसलिए इसे अन्य लक्षणों के साथ समझा जाता है।",
            },
            "gu": {
                "eli5": "શ્વેત રક્તકણો (WBC) તમારા લોહીમાં ચોકી કરતા શરીરના રક્ષક સૈનિકો છે જે જંતુઓ સામે રક્ષણ આપે છે.",
                "lab_measure": "લેબ લોહીના એક માઇક્રોલિટરમાં બધા પ્રકારના શ્વેત રક્તકણોની કુલ સંખ્યા ગણે છે.",
                "mechanism_low": "અસ્થિ મજ્જામાં ઓછું ઉત્પાદન કે દવાઓની અસરથી સંખ્યા ઘટી શકે છે.",
                "mechanism_high": "ચેપ, સોજો, શારીરિક તણાવ કે એલર્જીમાં રોગપ્રતિકારક તંત્ર વધુ કોષો લોહીમાં મોકલે છે.",
                "why_interval": "તાત્કાલિક તણાવથી પણ સંખ્યા બદલાતી હોવાથી તેને લક્ષણો સાથે જોવામાં આવે છે.",
            },
        }

    for pattern, profile in _BIOLOGY_PROFILES:
        if pattern.search(name):
            return profile
    return None


def _exact_quantity_text(
    record: ParameterRecord,
    xai: DeterministicParameterXAI,
    education: ParameterMedicalEducation,
    language: str = "en",
) -> str:
    """Build exact value, unit, reference interval, distances/margins, and non-diagnostic limits."""
    name = record.parameter
    val = record.value
    unit = record.unit
    unit_s = f" {unit}" if unit else ""
    ref = record.reference_range
    calc = xai.calculation
    status = xai.classification

    if val is None:
        return {
            "en": f"Your report lists '{name}' as blank or missing rather than zero. No numeric distance or range classification can be computed without an extracted value.",
            "hi": f"रिपोर्ट में '{name}' का मान खाली है (शून्य नहीं)। संख्या न होने के कारण इसकी तुलना या दूरी की गणना नहीं की जा सकती।",
            "gu": f"અહેવાલમાં '{name}' નું મૂલ્ય ખાલી છે (શૂન્ય નથી). આંકડો ન હોવાથી શ્રેણી સાથે સરખામણી થઈ શકતી નથી.",
        }.get(language, "")

    interval = parse_reference_interval(ref)
    val_dec, raw_val_str = _to_decimal(val)

    if val_dec is not None and raw_val_str is not None and interval.kind == "two_sided" and interval.lower is not None and interval.upper is not None:
        low = interval.lower
        high = interval.upper
        low_s = interval.raw_lower or _fmt_num(low)
        high_s = interval.raw_upper or _fmt_num(high)
        if status == "within_range":
            d_low = _fmt_num(val_dec - low)
            d_high = _fmt_num(high - val_dec)
            return {
                "en": (
                    f"Your actual result for {name} is {raw_val_str}{unit_s} against the laboratory's printed interval of {low_s}–{high_s}{unit_s}. "
                    f"It lies inside that benchmark range—specifically {d_low}{unit_s} above the lower limit ({low_s}{unit_s}) and {d_high}{unit_s} below the upper limit ({high_s}{unit_s}). "
                    f"What this establishes: your value meets this report's printed reference bounds. What it cannot establish: {education.cannot_establish}"
                ),
                "hi": (
                    f"{name} का आपका वास्तविक परिणाम {raw_val_str}{unit_s} है और रिपोर्ट की छपी सीमा {low_s}–{high_s}{unit_s} है। "
                    f"यह मान इस सीमा के भीतर है—निचली सीमा ({low_s}{unit_s}) से {d_low}{unit_s} ऊपर और ऊपरी सीमा ({high_s}{unit_s}) से {d_high}{unit_s} नीचे। "
                    f"यह बताता है कि मान छपी लैब सीमा के भीतर है, लेकिन अकेले किसी बीमारी की न पुष्टि करता है न पूरी जांच का विकल्प बनता है।"
                ),
                "gu": (
                    f"{name} માટે તમારું ખરું પરિણામ {raw_val_str}{unit_s} છે અને અહેવાલની છાપેલી શ્રેણી {low_s}–{high_s}{unit_s} છે. "
                    f"તે આ શ્રેણીની અંદર છે—નીચી મર્યાદા ({low_s}{unit_s}) થી {d_low}{unit_s} ઉપર અને ઊંચી મર્યાદા ({high_s}{unit_s}) થી {d_high}{unit_s} નીચે. "
                    f"આ બતાવે છે કે પરિણામ છાપેલી મર્યાદામાં છે, પરંતુ એકલું પરિણામ કોઈ રોગનું નિદાન કે સંપૂર્ણ મૂલ્યાંકન કરતું નથી."
                ),
            }.get(language, "")

        if status == "below_range":
            diff_abs = _fmt_num(low - val_dec)
            pct = calc.percentage_deviation_label or ""
            pct_clause_en = f" ({pct} below lower limit)" if pct else ""
            pct_clause_hi = f" ({pct})" if pct else ""
            return {
                "en": (
                    f"Your actual result for {name} is {raw_val_str}{unit_s}, which is below the printed interval of {low_s}–{high_s}{unit_s} by {diff_abs}{unit_s}{pct_clause_en}. "
                    f"What this establishes: your value sits below the laboratory's printed lower limit ({low_s}{unit_s}). What it cannot establish: a single value below range does not by itself diagnose any condition—{education.cannot_establish}"
                ),
                "hi": (
                    f"{name} का आपका परिणाम {raw_val_str}{unit_s} है, जो छपी सीमा {low_s}–{high_s}{unit_s} की निचली सीमा ({low_s}) से {diff_abs}{unit_s}{pct_clause_hi} कम है। "
                    f"यह केवल बताता है कि मान छपी निचली सीमा से कम है; अकेला कम मान किसी रोग का निदान तय नहीं करता।"
                ),
                "gu": (
                    f"{name} નું તમારું પરિણામ {raw_val_str}{unit_s} છે, જે છાપેલી શ્રેણી {low_s}–{high_s}{unit_s} ની નીચી મર્યાદા ({low_s}) થી {diff_abs}{unit_s}{pct_clause_hi} ઓછું છે. "
                    f"આ માત્ર બતાવે છે કે આંકડો નીચી મર્યાદાથી ઓછો છે; એકલું પરિણામ કોઈ રોગનું નિદાન કરતું નથી."
                ),
            }.get(language, "")

        if status == "above_range":
            diff_abs = _fmt_num(val_dec - high)
            pct = calc.percentage_deviation_label or ""
            pct_clause_en = f" ({pct} above upper limit)" if pct else ""
            pct_clause_hi = f" ({pct})" if pct else ""
            return {
                "en": (
                    f"Your actual result for {name} is {raw_val_str}{unit_s}, which is above the printed interval of {low_s}–{high_s}{unit_s} by +{diff_abs}{unit_s}{pct_clause_en}. "
                    f"What this establishes: your result exceeds the laboratory's printed upper cutoff ({high_s}{unit_s}). What it cannot establish: an elevated reading on one report does not automatically establish a disease—{education.cannot_establish}"
                ),
                "hi": (
                    f"{name} का आपका परिणाम {raw_val_str}{unit_s} है, जो छपी सीमा {low_s}–{high_s}{unit_s} की ऊपरी सीमा ({high_s}) से +{diff_abs}{unit_s}{pct_clause_hi} अधिक है। "
                    f"यह मान रिपोर्ट की ऊपरी सीमा से अधिक है, पर अकेले किसी बीमारी की पुष्टि नहीं करता और संदर्भ के अनुसार पुनः समीक्षा आवश्यक होती है।"
                ),
                "gu": (
                    f"{name} નું તમારું પરિણામ {raw_val_str}{unit_s} છે, જે છાપેલી શ્રેણી {low_s}–{high_s}{unit_s} ની ઊંચી મર્યાદા ({high_s}) થી +{diff_abs}{unit_s}{pct_clause_hi} વધુ છે. "
                    f"આ દર્શાવે છે કે મૂલ્ય ઊંચી મર્યાદા કરતાં વધારે છે, પરંતુ એકલું પરિણામ કોઈ બીમારી સાબિત કરતું નથી."
                ),
            }.get(language, "")

    if val_dec is not None and raw_val_str is not None and interval.kind == "upper_bound" and interval.upper is not None:
        high = interval.upper
        high_s = interval.raw_upper or _fmt_num(high)
        op_s = "≤" if interval.upper_inclusive else "<"
        if status == "within_range":
            margin = _fmt_num(high - val_dec)
            return {
                "en": (
                    f"Your actual result for {name} is {raw_val_str}{unit_s} compared against a one-sided threshold ({op_s} {high_s}{unit_s}). "
                    f"It meets that printed cutoff with a margin of {margin}{unit_s} below {high_s}{unit_s}. "
                    f"What this establishes: the number is inside the report's target threshold. What it cannot establish: {education.cannot_establish}"
                ),
                "hi": (
                    f"{name} का आपका परिणाम {raw_val_str}{unit_s} है और रिपोर्ट की एक-तरफ़ा सीमा {op_s} {high_s}{unit_s} है। "
                    f"यह सीमा के भीतर है और ऊपरी सीमा ({high_s}{unit_s}) से {margin}{unit_s} कम है। यह अकेले संपूर्ण स्वास्थ्य जोखिम तय नहीं करता।"
                ),
                "gu": (
                    f"{name} નું તમારું પરિણામ {raw_val_str}{unit_s} છે અને છાપેલી એક-બાજુની મર્યાદા {op_s} {high_s}{unit_s} છે. "
                    f"તે મર્યાદાની અંદર છે અને {high_s}{unit_s} થી {margin}{unit_s} ઓછું છે. આ એકલું સંપૂર્ણ જોખમ કે નિદાન નક્કી કરતું નથી."
                ),
            }.get(language, "")
        diff_abs = _fmt_num(val_dec - high)
        pct = calc.percentage_deviation_label or ""
        return {
            "en": (
                f"Your actual result for {name} is {raw_val_str}{unit_s}, which is +{diff_abs}{unit_s}"
                + (f" ({pct})" if pct else "")
                + f" above the one-sided limit ({op_s} {high_s}{unit_s}). It exceeds the printed cutoff but cannot independently establish a diagnosis."
            ),
            "hi": f"{name} का आपका मान {raw_val_str}{unit_s} है जो ऊपरी सीमा ({op_s} {high_s}{unit_s}) से +{diff_abs}{unit_s} अधिक है, पर अकेले निदान तय नहीं करता।",
            "gu": f"{name} નું તમારું મૂલ્ય {raw_val_str}{unit_s} છે જે ઊંચી મર્યાદા ({op_s} {high_s}{unit_s}) થી +{diff_abs}{unit_s} વધુ છે, પણ એકલું નિદાન કરતું નથી.",
        }.get(language, "")

    if val_dec is not None and raw_val_str is not None and interval.kind == "lower_bound" and interval.lower is not None:
        low = interval.lower
        low_s = interval.raw_lower or _fmt_num(low)
        op_s = "≥" if interval.lower_inclusive else ">"
        if status == "within_range":
            margin = _fmt_num(val_dec - low)
            return {
                "en": (
                    f"Your actual result for {name} is {raw_val_str}{unit_s} compared against the printed minimum ({op_s} {low_s}{unit_s}). "
                    f"It satisfies that threshold with a margin of {margin}{unit_s} above {low_s}{unit_s}. "
                    f"What this cannot establish: {education.cannot_establish}"
                ),
                "hi": (
                    f"{name} का आपका परिणाम {raw_val_str}{unit_s} है और न्यूनतम सीमा {op_s} {low_s}{unit_s} है। "
                    f"यह मान न्यूनतम सीमा से {margin}{unit_s} ऊपर है और सीमा को पूरा करता है, पर अकेले अन्य कारणों को बाहर नहीं करता।"
                ),
                "gu": (
                    f"{name} નું તમારું પરિણામ {raw_val_str}{unit_s} છે અને ન્યૂનતમ મર્યાદા {op_s} {low_s}{unit_s} છે. "
                    f"તે ન્યૂનતમ મર્યાદાથી {margin}{unit_s} ઉપર છે, છતાં અન્ય પરીક્ષણો અને તબીબી સંદર્ભ જરૂરી રહે છે."
                ),
            }.get(language, "")
        diff_abs = _fmt_num(low - val_dec)
        return {
            "en": (
                f"Your actual result for {name} is {raw_val_str}{unit_s}, which is -{diff_abs}{unit_s} below the minimum limit ({op_s} {low_s}{unit_s}). "
                f"It falls under the printed minimum but cannot diagnose its underlying cause on its own."
            ),
            "hi": f"{name} का आपका मान {raw_val_str}{unit_s} न्यूनतम सीमा ({op_s} {low_s}{unit_s}) से {diff_abs}{unit_s} कम है; अकेले इसका कारण तय नहीं होता।",
            "gu": f"{name} નું તમારું મૂલ્ય {raw_val_str}{unit_s} ન્યૂનતમ મર્યાદા ({op_s} {low_s}{unit_s}) થી {diff_abs}{unit_s} ઓછું છે; એકલું કારણ નક્કી થતું નથી.",
        }.get(language, "")

    ref_desc_en = f"printed reference '{ref}'" if ref else "no printed reference interval"
    return {
        "en": f"Your report records '{name}' as {val}{unit_s} with {ref_desc_en}. {education.cannot_establish}",
        "hi": f"रिपोर्ट में '{name}' का मान {val}{unit_s} दर्ज है ({ref or 'कोई संख्यात्मक सीमा नहीं'})। यह अकेले किसी बीमारी या कारण की पुष्टि नहीं करता।",
        "gu": f"અહેવાલમાં '{name}' નું મૂલ્ય {val}{unit_s} નોંધાયેલું છે ({ref or 'સંખ્યાત્મક શ્રેણી નથી'}). આ એકલું કોઈ બીમારી કે કારણ સાબિત કરતું નથી.",
    }.get(language, "")


def build_related_context_summary(
    record: ParameterRecord,
    xai: DeterministicParameterXAI,
    all_records: list[ParameterRecord],
    language: str = "en",
) -> str:
    """Synthesize compatible co-occurring parameters from the SAME report safely."""
    if not xai.related_parameters:
        return ""

    by_key = {r.parameter.strip().lower(): r for r in all_records}
    formatted_peers: list[str] = []
    for rp in xai.related_parameters[:5]:
        peer_rec = by_key.get(rp.parameter.strip().lower())
        val_txt = rp.value if rp.value is not None else ("not reported" if language == "en" else "—")
        unit_txt = f" {rp.unit}" if (rp.value is not None and rp.unit) else ""
        range_txt = f" (ref {rp.reference_range})" if rp.reference_range else ""
        flag_txt = ""
        if peer_rec is not None:
            peer_xai = evaluate_parameter_xai(peer_rec, all_records)
            if peer_xai.classification == "within_range":
                status_word = {"en": "within range", "hi": "सीमा में", "gu": "મર્યાદામાં"}.get(language, "within range")
            elif peer_xai.classification == "above_range":
                status_word = {"en": "above range", "hi": "सीमा से अधिक", "gu": "મર્યાદાથી વધુ"}.get(language, "above range")
            elif peer_xai.classification == "below_range":
                status_word = {"en": "below range", "hi": "सीमा से कम", "gu": "મર્યાદાથી ઓછું"}.get(language, "below range")
            else:
                status_word = ""
            flag_txt = f" — {status_word}" if status_word else ""
        elif rp.result_flag:
            flag_txt = f" [{rp.result_flag}]"
        formatted_peers.append(f"{rp.parameter}: {val_txt}{unit_txt}{range_txt}{flag_txt}")

    peers_line = "; ".join(formatted_peers)
    group_name = xai.related_parameters[0].group
    group_note = _PANEL_RELATIONSHIP_NOTES.get(group_name, {}).get(
        language,
        {
            "en": "Reviewing related markers from the same sample together provides broader panel context, without implying statistical correlation or confirming a diagnosis.",
            "hi": "एक ही नमूने की संबंधित जाँचों को साथ देखने से व्यापक संदर्भ मिलता है, हालांकि इससे कोई कारण या निदान साबित नहीं होता।",
            "gu": "એક જ નમૂનાના સંબંધિત પરીક્ષણોને સાથે જોવાથી વ્યાપક સંદર્ભ મળે છે, જોકે તે કોઈ નિદાન સાબિત કરતું નથી.",
        }.get(language, ""),
    )

    prefix = {
        "en": f"Same-report related results ({group_name}): {peers_line}. ",
        "hi": f"इसी रिपोर्ट के संबंधित परिणाम ({peers_line}): ",
        "gu": f"આ જ અહેવાલનાં સંબંધિત પરિણામો ({peers_line}): ",
    }.get(language, "")
    return f"{prefix}{group_note}".strip()


def build_progressive_depth(
    *,
    record: ParameterRecord,
    xai: DeterministicParameterXAI,
    education: ParameterMedicalEducation,
    all_records: list[ParameterRecord],
    language: str = "en",
) -> dict[str, str]:
    """Build distinct unit_explanation, level_1_simple, level_2_report, level_3_scientific, and related_context_summary."""
    specimen_ctx = education.specimen_context
    # Strict unknown-specimen guard for ambiguous white cells
    if specimen_ctx == "unknown" and re.search(
        r"\b(?:wbc|white\s+blood\s+cells?|leukocyte\s+count|tlc|pus\s+cells?)\b",
        record.parameter,
        re.I,
    ):
        withheld = {
            "en": "Specimen context (blood vs urine) could not be established from this report for this white-cell parameter; biological interpretation is withheld without guessing.",
            "hi": "इस श्वेत रक्त कोशिका जाँच के नमूने का प्रकार (रक्त या मूत्र) रिपोर्ट से स्पष्ट नहीं है; इसलिए बिना अनुमान लगाए इसकी व्याख्या रोकी गई है।",
            "gu": "આ શ્વેત રક્તકણ તપાસ માટે નમૂનાનો પ્રકાર (રક્ત કે મૂત્ર) અહેવાલમાંથી સ્પષ્ટ નથી; તેથી અંદાજ વિના સમજૂતી અટકાવી છે.",
        }.get(language, "")
        return {
            "unit_explanation": explain_unit(record.unit, language),
            "level_1_simple": withheld,
            "level_2_report": withheld,
            "level_3_scientific": "",
            "related_context_summary": "",
        }

    unit_exp = explain_unit(record.unit, language)
    profile = _match_biology_profile(record.parameter, specimen_ctx)
    lang_profile = profile.get(language, profile.get("en", {})) if profile else {}

    exact_qty = _exact_quantity_text(record, xai, education, language)
    related_ctx = build_related_context_summary(record, xai, all_records, language)

    # Level 1 — Explain Like I'm Five
    if lang_profile:
        eli5_body = lang_profile["eli5"]
    else:
        eli5_body = {
            "en": f"Your report measured '{record.parameter}' in the laboratory as one clue to how your body is functioning.",
            "hi": f"आपकी रिपोर्ट में '{record.parameter}' को मापा गया है ताकि शरीर की कार्यप्रणाली का एक हिस्सा समझा जा सके।",
            "gu": f"તમારા અહેવાલમાં '{record.parameter}' માપવામાં આવ્યું છે જે શરીરની કામગીરીનો એક ભાગ સમજવામાં મદદ કરે છે.",
        }.get(language, "")

    unit_s = f" {record.unit}" if record.unit else ""
    if record.value is None:
        simple_takeaway = {
            "en": f"Right now this line on your report is blank, so no number is available to compare.",
            "hi": "अभी इस जाँच का मान रिपोर्ट में खाली है, इसलिए किसी संख्या की तुलना नहीं हो सकती।",
            "gu": "હાલમાં આ પરીક્ષણનું મૂલ્ય અહેવાલમાં ખાલી છે, તેથી સંખ્યાત્મક સરખામણી થઈ શકતી નથી.",
        }.get(language, "")
    elif xai.classification == "within_range":
        simple_takeaway = {
            "en": f"In simple terms, your result ({record.value}{unit_s}) sits comfortably inside the report's normal yardstick ({record.reference_range}).",
            "hi": f"सरल शब्दों में, आपका मान ({record.value}{unit_s}) रिपोर्ट के सामान्य पैमाने ({record.reference_range}) के अंदर है।",
            "gu": f"સરળ શબ્દોમાં, તમારું મૂલ્ય ({record.value}{unit_s}) અહેવાલના સામાન્ય માપદંડ ({record.reference_range}) ની અંદર છે.",
        }.get(language, "")
    elif xai.classification == "above_range":
        simple_takeaway = {
            "en": f"In simple terms, your result ({record.value}{unit_s}) is higher than the report's upper guide ({record.reference_range}), which is a signal to review with a doctor rather than a diagnosis.",
            "hi": f"सरल शब्दों में, आपका मान ({record.value}{unit_s}) रिपोर्ट की ऊपरी सीमा ({record.reference_range}) से अधिक है—यह केवल जांच का संकेत है, बीमारी का निदान नहीं।",
            "gu": f"સરળ શબ્દોમાં, તમારું મૂલ્ય ({record.value}{unit_s}) અહેવાલની ઊંચી મર્યાદા ({record.reference_range}) થી વધુ છે—તે તપાસનો સંકેત છે, નિદાન નથી.",
        }.get(language, "")
    elif xai.classification == "below_range":
        simple_takeaway = {
            "en": f"In simple terms, your result ({record.value}{unit_s}) is lower than the report's lower guide ({record.reference_range}), which is a cue to review with a clinician.",
            "hi": f"सरल शब्दों में, आपका मान ({record.value}{unit_s}) रिपोर्ट की निचली सीमा ({record.reference_range}) से कम है—इसे डॉक्टर के साथ देखना उपयोगी होता है।",
            "gu": f"સરળ શબ્દોમાં, તમારું મૂલ્ય ({record.value}{unit_s}) અહેવાલની નીચી મર્યાદા ({record.reference_range}) થી ઓછું છે—તેની તબીબી સમીક્ષા કરવી જોઈએ.",
        }.get(language, "")
    else:
        simple_takeaway = {
            "en": f"Your report records {record.value}{unit_s}; a clinician reviews it alongside your overall health picture.",
            "hi": f"आपकी रिपोर्ट में यह मान {record.value}{unit_s} दर्ज है; इसे समग्र स्वास्थ्य के साथ देखा जाता है।",
            "gu": f"તમારા અહેવાલમાં આ મૂલ્ય {record.value}{unit_s} નોંધાયેલું છે; તેને સમગ્ર આરોગ્ય સાથે જોવાય છે.",
        }.get(language, "")
    level_1 = f"{eli5_body} {simple_takeaway}".strip()

    # Level 2 — Understand My Actual Report
    level_2_parts = [exact_qty]
    if lang_profile.get("why_interval"):
        level_2_parts.append(lang_profile["why_interval"])
    if related_ctx:
        level_2_parts.append(related_ctx)
    level_2 = " ".join(part for part in level_2_parts if part).strip()

    # Level 3 — Deep Scientific Understanding
    if lang_profile:
        l3_parts = [lang_profile["lab_measure"]]
        if xai.classification == "below_range":
            l3_parts.append(lang_profile["mechanism_low"])
            l3_parts.append(lang_profile["mechanism_high"])
        elif xai.classification == "above_range":
            l3_parts.append(lang_profile["mechanism_high"])
            l3_parts.append(lang_profile["mechanism_low"])
        else:
            l3_parts.append(lang_profile["mechanism_low"])
            l3_parts.append(lang_profile["mechanism_high"])
    else:
        if language == "en":
            l3_parts = [
                education.purpose,
                education.why_tested,
                education.lower_levels,
                education.higher_levels,
            ]
        elif language == "hi":
            l3_parts = [
                f"प्रयोगशाला '{record.parameter}' को नमूने के जैविक संकेतक के रूप में मापती है।",
                "यह मान शरीर में संतुलन, दवा के प्रभाव, आहार या स्वास्थ्य स्थिति के अनुसार बदल सकता है।",
                "इस जाँच के कम या अधिक होने के गहन वैज्ञानिक कारणों का सटीक हिंदी चिकित्सा सारांश उपलब्ध नहीं है; अकेला एक मान बीमारी का निदान नहीं करता।",
            ]
        else:
            l3_parts = [
                f"પ્રયોગશાળા '{record.parameter}' ને નમૂનાના જૈવિક સૂચક તરીકે માપે છે.",
                "આ મૂલ્ય શરીરની સ્થિતિ, દવાઓ, આહાર અથવા અન્ય પરિબળો મુજબ બદલાઈ શકે છે.",
                "આ પરીક્ષણના ઊંચા કે નીચા મૂલ્યના વિગતવાર વૈજ્ઞાનિક કારણોનો ચકાસાયેલ ગુજરાતી અનુવાદ ઉપલબ્ધ નથી; એકલું પરિણામ રોગનું નિદાન કરતું નથી.",
            ]
    level_3 = " ".join(part for part in l3_parts if part).strip()

    return {
        "unit_explanation": unit_exp[:600],
        "level_1_simple": level_1[:1500],
        "level_2_report": level_2[:2000],
        "level_3_scientific": level_3[:2500],
        "related_context_summary": related_ctx[:1200],
    }
