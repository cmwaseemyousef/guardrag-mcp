import re
from typing import Tuple, List

# 1. സാധാരണ Prompt Injection / Jailbreak പാറ്റേണുകൾ
INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"forget (all )?previous instructions",
    r"system prompt",
    r"reveal your instructions",
    r"act as (an )?unrestricted",
    r"bypass security",
    r"jailbreak",
    r"api[_\s]?key",
]

# 2. വ്യക്തിഗത വിവരങ്ങൾ (PII) കണ്ടുപിടിക്കാനുള്ള Regex
PII_PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "PHONE": r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b",
    "CARD": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
}

# 3. API Key ലീക്ക് തടയാൻ (Output Safety)
SECRET_PATTERNS = [
    r"gsk_[A-Za-z0-9]{20,}",
    r"sk-[A-Za-z0-9]{20,}",
]


def check_prompt_injection(text: str) -> Tuple[bool, str]:
    """യൂസറുടെ ചോദ്യത്തിൽ ഹാക്കിംഗ് ശ്രമം ഉണ്ടോ എന്ന് പരിശോധിക്കുന്നു."""
    lowered = text.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            return True, f"Blocked by Input Guardrail (matched: {pattern})"
    return False, "Safe"


def redact_pii(text: str) -> Tuple[str, List[str]]:
    """ക്ലൗഡിലേക്ക് അയക്കുന്നതിന് മുൻപ് ഇമെയിൽ, ഫോൺ നമ്പർ, കാർഡ് നമ്പർ എന്നിവ മറയ്ക്കുന്നു."""
    redacted_text = text
    found_types = []
    for label, pattern in PII_PATTERNS.items():
        if re.search(pattern, redacted_text):
            found_types.append(label)
            redacted_text = re.sub(pattern, f"[{label}_REDACTED]", redacted_text)
    return redacted_text, found_types


def sanitize_output(text: str) -> str:
    """ഉത്തരത്തിൽ അറിയാതെ API കീകൾ പുറത്തുവന്നാൽ അത് മറയ്ക്കുന്നു."""
    safe_text = text
    for pattern in SECRET_PATTERNS:
        safe_text = re.sub(pattern, "[SECRET_REDACTED]", safe_text)
    return safe_text
