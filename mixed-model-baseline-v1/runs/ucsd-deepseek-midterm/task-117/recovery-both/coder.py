def select_words(s, n):
    """Return words from s containing exactly n consonants, preserving order."""
    if s == "":
        return []

    vowels = set("aeiou")
    result = []

    for word in s.split():
        consonant_count = sum(1 for ch in word.lower() if ch not in vowels)
        if consonant_count == n:
            result.append(word)

    return result
