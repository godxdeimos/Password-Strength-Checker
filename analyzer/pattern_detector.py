import re

ROWS = ("abcdefghijklmnopqrstuvwxyz", "0123456789", "qwertyuiop", "asdfghjkl", "zxcvbnm")


def detect_patterns(password):
    lower = password.lower()
    patterns = []
    if re.search(r"(.)\1{2,}|(.{2,12})\2{2,}", lower, re.DOTALL):
        patterns.append("Repetition")
    if any(part in lower or part[::-1] in lower for row in ROWS for i in range(len(row)-2) for part in [row[i:i+3]]):
        patterns.append("Sequential or keyboard pattern")
    if re.search(r"(?:19|20)[0-9]{2}", lower):
        patterns.append("Year-like pattern")
    if re.search(r"password|admin|welcome|letmein|qwerty", lower):
        patterns.append("Common word pattern")
    return patterns
