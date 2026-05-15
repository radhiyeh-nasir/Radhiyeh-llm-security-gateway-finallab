from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# --- Custom Recognizer 1: Pakistan CNIC ---
cnic_recognizer = PatternRecognizer(
    supported_entity="CNIC",
    patterns=[Pattern(name="CNIC_PATTERN", regex=r"\b\d{5}-\d{7}-\d{1}\b", score=0.9)],
    context=["cnic", "national id", "identity card", "id card"]
)

# --- Custom Recognizer 2: Student Registration Number ---
student_id_recognizer = PatternRecognizer(
    supported_entity="STUDENT_ID",
    patterns=[Pattern(
        name="STUDENT_ID_PATTERN",
        regex=r"\b(FA|SP|FA)\d{2}-[A-Z]{3}-\d{3}\b",
        score=0.88
    )],
    context=["student id", "registration", "reg no", "roll number"]
)

# --- Custom Recognizer 3: API Key ---
api_key_recognizer = PatternRecognizer(
    supported_entity="API_KEY",
    patterns=[Pattern(
        name="API_KEY_PATTERN",
        regex=r"\b(sk-|pk-|AIza|Bearer )[a-zA-Z0-9\-_]{15,}\b",
        score=0.92
    )],
    context=["api key", "secret key", "token", "authorization"]
)

# --- Custom Recognizer 4: Pakistani Phone Number ---
pk_phone_recognizer = PatternRecognizer(
    supported_entity="PK_PHONE",
    patterns=[Pattern(
        name="PK_PHONE_PATTERN",
        regex=r"\b(0|\+92)[3][0-9]{9}\b",
        score=0.85
    )],
    context=["phone", "mobile", "contact", "call", "whatsapp"]
)

# --- Setup Analyzer Engine ---
provider = NlpEngineProvider(nlp_configuration={
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]
})
nlp_engine = provider.create_engine()

analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["en"])
analyzer.registry.add_recognizer(cnic_recognizer)
analyzer.registry.add_recognizer(student_id_recognizer)
analyzer.registry.add_recognizer(api_key_recognizer)
analyzer.registry.add_recognizer(pk_phone_recognizer)

anonymizer = AnonymizerEngine()

OPERATORS = {
    "PERSON":        OperatorConfig("replace", {"new_value": "<PERSON>"}),
    "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "<EMAIL>"}),
    "PHONE_NUMBER":  OperatorConfig("replace", {"new_value": "<PHONE>"}),
    "CNIC":          OperatorConfig("replace", {"new_value": "<CNIC>"}),
    "API_KEY":       OperatorConfig("replace", {"new_value": "<API_KEY>"}),
    "STUDENT_ID":    OperatorConfig("replace", {"new_value": "<STUDENT_ID>"}),
    "PK_PHONE":      OperatorConfig("replace", {"new_value": "<PHONE>"}),
}

def analyze_pii(text: str):
    results = analyzer.analyze(text=text, language="en")
    entities = [
        {
            "type": r.entity_type,
            "start": r.start,
            "end": r.end,
            "score": round(r.score, 3)
        }
        for r in results
    ]
    pii_weight = min(len(results) * 0.15, 0.5)
    return entities, pii_weight

def anonymize_text(text: str) -> str:
    results = analyzer.analyze(text=text, language="en")
    if not results:
        return text
    anonymized = anonymizer.anonymize(
        text=text,
        analyzer_results=results,
        operators=OPERATORS
    )
    return anonymized.text