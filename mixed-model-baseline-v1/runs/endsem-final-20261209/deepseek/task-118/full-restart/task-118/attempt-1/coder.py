def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    if len(word) < 3:
        return ""
    for i in range(len(word) - 2, 0, -1):
        ch = word[i]
        if ch in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return ch
    return ""
