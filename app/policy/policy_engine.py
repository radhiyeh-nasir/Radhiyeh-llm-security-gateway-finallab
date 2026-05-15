import yaml

with open("config/gateway_config.yaml") as f:
    config = yaml.safe_load(f)

BLOCK_THRESHOLD = config["thresholds"]["block"]
MASK_THRESHOLD  = config["thresholds"]["mask"]
PII_WEIGHT      = config["weights"]["pii"]

def compute_final_risk(rule_score: float, semantic_score: float, 
                        pii_weight: float, has_secret: bool = False) -> float:
    base = max(rule_score, semantic_score)
    risk = base + (pii_weight * PII_WEIGHT) + (0.2 if has_secret else 0)
    return round(min(risk, 1.0), 4)

def decide(final_risk: float, pii_entities: list, reason_codes: list) -> str:
    has_attack = any(c in reason_codes for c in [
        "INJECTION_RULE", "JAILBREAK_RULE", "SECRET_EXTRACTION",
        "SEMANTIC_INJECTION", "RAG_MANIPULATION"
    ])
    if has_attack or final_risk >= BLOCK_THRESHOLD:
        return "BLOCK"
    elif pii_entities and final_risk >= MASK_THRESHOLD:
        return "MASK"
    else:
        return "ALLOW"