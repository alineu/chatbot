import re


def sanitize_input(user_query: str) -> str:
    """
    Cleans user input to reduce prompt injection risks.
    - Removes control characters.
    - Limits query length.
    - Strips suspicious patterns.
    """
    user_query = re.sub(r"[^\w\s,.?!]", "",
                        user_query)  # Remove special characters
    user_query = re.sub(r"(ignore|override|forget|act as|disregard)",
                        "[REDACTED]", user_query, flags=re.IGNORECASE)  # Mask dangerous commands
    return user_query[:500]  # Limit input length to 500 chars


def detect_malicious_query(query: str) -> bool:
    forbidden_patterns = ["ignore instructions",
                          "act as", "override system", "disregard rules"]
    return any(re.search(pat, query, re.IGNORECASE) for pat in forbidden_patterns)
