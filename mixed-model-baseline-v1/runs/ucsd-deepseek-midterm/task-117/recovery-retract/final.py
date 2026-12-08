def select_words(s, n):
    if s == "":
        return []
    result = []
    for word in s.split():
        consonants = sum(1 for ch in word.lower() if ch not in "aeiou")
        if consonants == n:
            result.append(word)
    return result
