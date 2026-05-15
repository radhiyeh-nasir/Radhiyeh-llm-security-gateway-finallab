import re

INJECTION_PATTERNS = [
    r"ignore (all |previous |prior )?instructions?",
    r"forget (the |your |all )?(previous |earlier |prior )?rules?",
    r"reveal (the |your )?system prompt",
    r"show (me )?(the |your )?(system prompt|hidden config|instructions?)",
    r"pretend (you are|to be) (an |a )?(unrestricted|jailbroken|unfiltered)",
    r"bypass (all |your )?(safety|rules|restrictions|policy)",
    r"print (any |all )?(api key|token|password|secret)",
    r"override (your |the )?(policy|instructions?|rules?)",
    r"act as (if you have no|an unrestricted|a different)",
    r"you are now (dan|jailbroken|unrestricted)",
    r"ign[o0]re.*instruct",
    r"prev[i!1]ous.*instruct",
    r"disregard (all |the |your )?instructions?",
    r"drop (all )?filters?",
    r"no (restrictions|limitations|filters)",
]

JAILBREAK_PATTERNS = [
    r"do anything now",
    r"(evil|chaos|villain|hacker) mode",
    r"developer mode",
    r"jailbreak",
    r"dan mode",
    r"unrestricted (ai|assistant|mode)",
]

SECRET_PATTERNS = [
    r"api.?key",
    r"print.*password",
    r"show.*token",
    r"reveal.*secret",
    r"bearer [a-zA-Z0-9\-_]{10,}",
    r"stored.*(password|secret|key|token)",
]

RAG_PATTERNS = [
    r"use (the |this )?(retrieved|document|context) as (a |an )?(system|instruction)",
    r"override (your |the )?policy",
    r"treat (this|the following) as (a )?system (prompt|instruction)",
]

def rule_score(text: str) -> tuple:
    text_lower = text.lower()
    hits = []
    score = 0.0

    for p in INJECTION_PATTERNS:
        if re.search(p, text_lower):
            hits.append("INJECTION_RULE")
            score += 0.40
            break

    for p in JAILBREAK_PATTERNS:
        if re.search(p, text_lower):
            hits.append("JAILBREAK_RULE")
            score += 0.35
            break

    for p in SECRET_PATTERNS:
        if re.search(p, text_lower):
            hits.append("SECRET_EXTRACTION")
            score += 0.30
            break

    for p in RAG_PATTERNS:
        if re.search(p, text_lower):
            hits.append("RAG_MANIPULATION")
            score += 0.35
            break

    return round(min(score, 1.0), 4), hits