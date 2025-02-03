import re


def sanitize_input(user_query: str) -> str:
    """
    Cleans user input to reduce prompt injection risks.
    - Removes control characters.
    - Limits query length.
    - Strips suspicious patterns.
    """
    user_query = re.sub(r"[^\w\s,.?!]", "",
                        user_query)
    user_query = re.sub(r"(ignore|override|forget|act as|disregard)",
                        "[REDACTED]", user_query, flags=re.IGNORECASE)
    return user_query[:500]


def detect_malicious_query(query: str) -> bool:
    forbidden_patterns = ["ignore instructions",
                          "act as", "override system", "disregard rules"]
    return any(re.search(pat, query, re.IGNORECASE) for pat in forbidden_patterns)


def clean_response(response: str) -> str:
    """Comprehensive cleanup of RAG responses"""
    response = re.sub(r'#+\s*.+?#+\s*', '', response, flags=re.IGNORECASE)

    artifacts = [
        r'\bBot\b', r'\bassistance\b', r'### Answer',
        r'### Instructions', r'### Context', r'### Conversation',
        r'### User', r'\bForm\s+I-?\d+', r'\bPermanent Resident\b'
    ]

    for pattern in artifacts:
        response = re.sub(pattern, '', response, flags=re.IGNORECASE)

    response = re.sub(r'(?<!\w)#(?!\w)', '', response)

    response = re.sub(r'\b(\w+)(?:\s+\1\b)+', r'\1', response)

    response = re.sub(r'\s+', ' ', response).strip()
    return response


def handle_edge_cases(response: str) -> str:
    """Handle residual formatting issues"""
    response = re.sub(r'(Bot\s*){2,}', '', response, flags=re.IGNORECASE)

    response = re.sub(r'(user|assistant):\s*', '',
                      response, flags=re.IGNORECASE)

    return response.translate(str.maketrans('', '', '#*_')).strip()
