def select_words(s, n):
    if not s:
        return []
    result = []
    vowels = set("aeiou")
    for word in s.split():
        consonants = sum(1 for ch in word.lower() if ch not in vowels)
        if consonants == n:
            result.append(word)
    return result
