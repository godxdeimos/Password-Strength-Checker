from pathlib import Path
from unicodedata import category
from .pattern_detector import detect_patterns
from .suggestions import improvement_suggestions

BLOCKLIST = frozenset((Path(__file__).resolve().parents[1] / "data" / "common_passwords.txt").read_text(encoding="utf-8").lower().splitlines())


def analyze_password(password):
    if not isinstance(password, str) or not 1 <= len(password) <= 128:
        raise ValueError("Enter 1–128 characters.")
    length = len(password)
    common = password.lower() in BLOCKLIST
    types = {
        "uppercase": any(category(c) == "Lu" for c in password),
        "lowercase": any(category(c) == "Ll" for c in password),
        "numbers": any(category(c) == "Nd" for c in password),
        "special": any(category(c)[0] not in "LN" and not c.isspace() for c in password),
    }
    patterns = detect_patterns(password)
    score = min(100, length * 5 + min(12, sum(types.values()) * 3) - len(patterns) * 18)
    if length < 8 or common:
        score = min(score, 25)
    elif length < 15 or patterns:
        score = min(score, 69)
    if len(patterns) >= 2 or len(set(password)) <= 2:
        score = min(score, 35)
    score = max(0, score)
    strength = "Weak" if score < 40 else "Medium" if score < 75 else "Strong"
    return dict(length=length, types=types, common=common, patterns=patterns, score=score,
                strength=strength, suggestions=improvement_suggestions(length, common, patterns, strength))
