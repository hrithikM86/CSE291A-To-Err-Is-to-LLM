def select_words(s, n):
    if s == "" or n < 0:
        return []

    vowels = set("aeiou")
    result = []

    for word in s.split():
        consonant_count = sum(1 for ch in word.lower() if ch not in vowels)
        if consonant_count == n:
            result.append(word)

    return result
