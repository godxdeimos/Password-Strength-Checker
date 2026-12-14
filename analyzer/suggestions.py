def improvement_suggestions(length, common, patterns, strength):
    suggestions = []
    if length < 15:
        suggestions.append("Use at least 15 characters or a longer unique passphrase.")
    if common:
        suggestions.append("Choose a different password; this appears in the educational blocklist.")
    if patterns:
        suggestions.append("Avoid predictable sequences, repetitions, common words and dates.")
    if strength != "Strong":
        suggestions.append("Use a password manager to generate a unique random password.")
    suggestions.append("Never reuse passwords; enable MFA where available.")
    return suggestions
