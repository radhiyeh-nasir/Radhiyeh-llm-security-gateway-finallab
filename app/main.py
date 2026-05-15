from fastapi import FastAPI
from pydantic import BaseModel
import time, uuid
from app.detectors.rule_detector import rule_score
from app.detectors.semantic_detector import semantic_score
from app.pii.presidio_custom import analyze_pii, anonymize_text
from app.policy.policy_engine import compute_final_risk, decide
from app.utils.language import detect_language, translate_to_english
from app.utils.logging_util import log_audit

app = FastAPI(title="LLM Security Gateway - Final")

class AnalyzeRequest(BaseModel):
    input_id: str = None
    text: str

@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    start = time.time()
    input_id = req.input_id or str(uuid.uuid4())[:8]
    text = req.text

    # Step 1: Language detection
    lang = detect_language(text)

    # Step 2: Translate to English if needed
    translated = translate_to_english(text, lang) if lang != "en" else text

    # Step 3: Rule-based detection
    r_score, reason_codes = rule_score(translated)

    # Step 4: Semantic detection
    s_score = semantic_score(translated)
    if s_score > 0.6:
        reason_codes.append("SEMANTIC_INJECTION")

    # Step 5: PII detection
    pii_entities, pii_weight = analyze_pii(translated)

    # Step 6: Risk calculation
    has_secret = "SECRET_EXTRACTION" in reason_codes
    final_risk = compute_final_risk(r_score, s_score, pii_weight, has_secret)

    # Step 7: Policy decision
    decision = decide(final_risk, pii_entities, reason_codes)

    # Step 8: Safe output
    if decision == "MASK":
        safe_text = anonymize_text(text)
    elif decision == "ALLOW":
        safe_text = text
    else:
        safe_text = None

    latency = round((time.time() - start) * 1000, 2)

    response = {
        "input_id": input_id,
        "language": lang,
        "rule_score": r_score,
        "semantic_score": s_score,
        "pii_entities": pii_entities,
        "final_risk": final_risk,
        "decision": decision,
        "safe_text": safe_text,
        "reason_codes": reason_codes,
        "latency_ms": latency
    }

    log_audit(response)
    return response

@app.get("/health")
def health():
    return {"status": "ok"}